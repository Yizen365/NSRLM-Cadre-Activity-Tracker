"""Staff creation against the real schema with a fake Supabase Auth client.

The database tests need TEST_DATABASE_URL; the validation tests always run.
"""

import asyncio
from types import SimpleNamespace
from uuid import uuid4

import psycopg
import pytest
from pydantic import TypeAdapter, ValidationError

from app.core.auth_admin import AuthAdminUnavailableError, PhoneAlreadyRegisteredError
from app.repositories import blocks, thematics
from app.schemas.staff import StaffCreateRequest, StaffRole
from app.services.staff import (
    RoleNotManagedError,
    StaffConflictError,
    create_staff,
    list_managed_staff,
)

PHONE = "+919800000001"
OTHER_PHONE = "+919800000002"
ID = str(uuid4())


def request(role, phone=PHONE, **fields):
    return TypeAdapter(StaffCreateRequest).validate_python(
        {"role": role, "phone": phone, **fields}
    )


@pytest.mark.parametrize(
    "payload",
    [
        {"role": "block_admin"},
        {"role": "block_admin", "thematic_id": ID},
        {"role": "block_admin", "block_id": ID, "thematic_id": ID},
        {"role": "state_project_manager"},
        {"role": "state_project_manager", "thematic_id": ID, "block_id": ID},
        {"role": "state_admin"},
        {"role": "clf_manager", "block_id": ID, "clf_id": ID},
        {"role": "block_admin", "block_id": ID, "phone": "9800000001"},
        {"role": "block_admin", "block_id": ID, "full_name": "  "},
        {"role": "block_admin", "block_id": ID, "created_by_staff_id": ID},
    ],
)
def test_invalid_requests_are_rejected(payload):
    with pytest.raises(ValidationError):
        request(**payload)


class FakeAuthAdmin:
    def __init__(self, error=None):
        self.error = error
        self.created = {}
        self.discarded = []

    async def create_phone_user(self, user_id, phone):
        if self.error:
            raise self.error
        self.created[user_id] = phone

    async def discard_user(self, user_id):
        self.discarded.append(user_id)


@pytest.fixture
def data(database_url):
    """A state admin, plus active and inactive blocks and thematics."""
    with psycopg.connect(database_url) as conn:
        conn.execute(
            "TRUNCATE nsrlm.staff_users, nsrlm.thematics, nsrlm.districts CASCADE"
        )

        def insert(query, *params):
            return conn.execute(query, params).fetchone()[0]

        district = insert(
            "INSERT INTO nsrlm.districts (name) VALUES ('D') RETURNING id"
        )

        def block(name, active=True):
            return insert(
                "INSERT INTO nsrlm.blocks (district_id, name, is_active)"
                " VALUES (%s, %s, %s) RETURNING id",
                district,
                name,
                active,
            )

        def thematic(name, active=True):
            return insert(
                "INSERT INTO nsrlm.thematics (name, code, is_active)"
                " VALUES (%s, %s, %s) RETURNING id",
                name,
                name,
                active,
            )

        admin = insert(
            "INSERT INTO nsrlm.staff_users (auth_user_id, phone, role, account_status)"
            " VALUES (%s, '+919800000000', 'state_admin', 'active') RETURNING id",
            uuid4(),
        )
        return SimpleNamespace(
            url=database_url,
            admin=SimpleNamespace(id=admin, role=StaffRole.STATE_ADMIN),
            block=block("B1"),
            other_block=block("B2"),
            closed_block=block("B3", False),
            thematic=thematic("T1"),
            closed_thematic=thematic("T2", False),
        )


def run(data, func, *args):
    async def call():
        # Closing without committing discards anything the service left open.
        conn = await psycopg.AsyncConnection.connect(data.url)
        try:
            return await func(conn, *args)
        finally:
            await conn.close()

    return asyncio.run(call(), loop_factory=asyncio.SelectorEventLoop)


def create(data, new, auth=None, creator=None):
    return run(
        data, create_staff, auth or FakeAuthAdmin(), creator or data.admin, new
    )


def staff_count(data):
    with psycopg.connect(data.url) as conn:
        return conn.execute("SELECT count(*) FROM nsrlm.staff_users").fetchone()[0]


def test_creates_block_admin(data):
    auth = FakeAuthAdmin()
    new = request("block_admin", block_id=data.block, full_name=" A B ")

    profile = create(data, new, auth)

    assert (profile.full_name, profile.block_name) == ("A B", "B1")
    with psycopg.connect(data.url) as conn:
        row = conn.execute(
            "SELECT auth_user_id, created_by_staff_id, account_status::text,"
            " thematic_id FROM nsrlm.staff_users WHERE id = %s",
            (profile.id,),
        ).fetchone()
    assert row == (next(iter(auth.created)), data.admin.id, "active", None)
    assert list(auth.created.values()) == [PHONE]


def test_creates_state_project_manager_and_lists_managed_staff(data):
    profile = create(data, request("state_project_manager", thematic_id=data.thematic))
    assert (profile.thematic_name, profile.block_id) == ("T1", None)

    # The state admin's own account is not one they manage.
    listed = run(data, list_managed_staff, data.admin)
    assert [(s.id, s.account_status) for s in listed] == [(profile.id, "active")]


def test_conflicts_never_reach_supabase_auth(data):
    create(data, request("block_admin", block_id=data.block))
    cases = {
        "phone number": request("block_admin", block_id=data.other_block),
        "active Block Admin": request("block_admin", OTHER_PHONE, block_id=data.block),
        "block is not available": request(
            "block_admin", OTHER_PHONE, block_id=data.closed_block
        ),
        "thematic is not available": request(
            "state_project_manager", OTHER_PHONE, thematic_id=data.closed_thematic
        ),
    }
    for message, new in cases.items():
        auth = FakeAuthAdmin()
        with pytest.raises(StaffConflictError, match=message):
            create(data, new, auth)
        assert auth.created == {}
    assert staff_count(data) == 2


def test_second_manager_for_thematic_is_a_conflict(data):
    create(data, request("state_project_manager", thematic_id=data.thematic))
    second = request("state_project_manager", OTHER_PHONE, thematic_id=data.thematic)
    with pytest.raises(StaffConflictError, match="State Project Manager"):
        create(data, second)


@pytest.mark.parametrize(
    ("error", "expected", "discards"),
    [
        (PhoneAlreadyRegisteredError(), StaffConflictError, 0),
        (AuthAdminUnavailableError(), AuthAdminUnavailableError, 1),
    ],
)
def test_no_staff_row_when_supabase_auth_fails(data, error, expected, discards):
    auth = FakeAuthAdmin(error)
    with pytest.raises(expected):
        create(data, request("block_admin", block_id=data.block), auth)
    assert staff_count(data) == 1
    assert len(auth.discarded) == discards


@pytest.mark.parametrize("role", [r for r in StaffRole if r != StaffRole.STATE_ADMIN])
def test_other_roles_cannot_create(data, role):
    creator = SimpleNamespace(id=data.admin.id, role=role)
    with pytest.raises(RoleNotManagedError):
        create(data, request("block_admin", block_id=data.block), creator=creator)


def test_options_only_include_active(data):
    assert [b.name for b in run(data, blocks.list_active_blocks)] == ["B1", "B2"]
    assert [t.name for t in run(data, thematics.list_active_thematics)] == ["T1"]
