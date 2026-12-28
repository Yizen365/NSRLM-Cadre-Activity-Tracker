"""Runs the staff lookup against the real schema. Needs TEST_DATABASE_URL."""

import asyncio
from uuid import uuid4

import psycopg
import pytest

from app.repositories.staff_users import get_staff_by_auth_user_id, get_staff_profile
from app.schemas.staff import StaffAccountStatus, StaffRole
from app.services.staff_auth import StaffAccessDeniedError, resolve_active_staff


@pytest.fixture(scope="module")
def staff(database_url):
    """One active account per role plus an inactive one: key -> expected values."""
    with psycopg.connect(database_url) as conn:

        def insert(query, *params):
            return conn.execute(query, params).fetchone()[0]

        district = insert(
            "INSERT INTO nsrlm.districts (name) VALUES ('D') RETURNING id"
        )
        block = insert(
            "INSERT INTO nsrlm.blocks (district_id, name) VALUES (%s, 'B') RETURNING id",
            district,
        )
        clf = insert(
            "INSERT INTO nsrlm.clfs (block_id, name) VALUES (%s, 'C') RETURNING id",
            block,
        )
        thematic = insert(
            "INSERT INTO nsrlm.thematics (name, code) VALUES ('T', 'T') RETURNING id"
        )

        accounts = {}

        def add(key, role, block_id, clf_id, thematic_id, creator, active=True):
            auth_user_id = uuid4()
            staff_id = insert(
                """
                INSERT INTO nsrlm.staff_users (
                    auth_user_id, phone, role, block_id, clf_id, thematic_id,
                    created_by_staff_id, account_status, deactivated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s,
                        CASE WHEN %s THEN NULL ELSE now() END)
                RETURNING id
                """,
                auth_user_id,
                f"+9198765432{len(accounts):02}",
                role,
                block_id,
                clf_id,
                thematic_id,
                creator,
                "active" if active else "inactive",
                active,
            )
            accounts[key] = {
                "id": staff_id,
                "auth_user_id": auth_user_id,
                "role": role,
                "block_id": block_id,
                "clf_id": clf_id,
                "thematic_id": thematic_id,
            }
            return staff_id

        admin = add("state_admin", "state_admin", None, None, None, None)
        add("state_project_manager", "state_project_manager", None, None, thematic, admin)
        block_admin = add("block_admin", "block_admin", block, None, None, admin)
        add("area_coordinator", "area_coordinator", block, None, thematic, block_admin)
        add("clf_manager", "clf_manager", block, clf, None, block_admin)
        add("inactive", "clf_manager", block, clf, None, block_admin, active=False)

    return accounts


def run(database_url, func, record_id):
    async def call():
        async with await psycopg.AsyncConnection.connect(database_url) as conn:
            return await func(conn, record_id)

    # Psycopg does not support the default Windows event loop.
    return asyncio.run(call(), loop_factory=asyncio.SelectorEventLoop)


@pytest.mark.parametrize("role", [role.value for role in StaffRole])
def test_role_and_scope_are_loaded(database_url, staff, role):
    expected = staff[role]
    found = run(database_url, resolve_active_staff, expected["auth_user_id"])
    assert found.model_dump(include=set(expected)) == expected


@pytest.mark.parametrize("role", [role.value for role in StaffRole])
def test_profile_includes_scope_names(database_url, staff, role):
    expected = staff[role]
    profile = run(database_url, get_staff_profile, expected["id"])
    assert profile.role == role
    assert profile.block_name == ("B" if expected["block_id"] else None)
    assert profile.clf_name == ("C" if expected["clf_id"] else None)
    assert profile.thematic_name == ("T" if expected["thematic_id"] else None)


def test_inactive_account_is_denied(database_url, staff):
    auth_user_id = staff["inactive"]["auth_user_id"]
    found = run(database_url, get_staff_by_auth_user_id, auth_user_id)
    assert found.account_status is StaffAccountStatus.INACTIVE
    with pytest.raises(StaffAccessDeniedError):
        run(database_url, resolve_active_staff, auth_user_id)


def test_unknown_user_is_denied(database_url):
    with pytest.raises(StaffAccessDeniedError):
        run(database_url, resolve_active_staff, uuid4())


def test_enums_match_database(database_url):
    with psycopg.connect(database_url) as conn:
        for enum, name in (
            (StaffRole, "nsrlm.staff_role"),
            (StaffAccountStatus, "nsrlm.staff_account_status"),
        ):
            labels = conn.execute(
                "SELECT enumlabel FROM pg_enum WHERE enumtypid = %s::regtype", (name,)
            ).fetchall()
            assert {label for (label,) in labels} == {member.value for member in enum}
