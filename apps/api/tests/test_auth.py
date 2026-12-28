import json
import time
from typing import Annotated
from uuid import UUID, uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import Depends
from fastapi.testclient import TestClient
from jwt.algorithms import ECAlgorithm
from psycopg import OperationalError

from app.core import security
from app.db.dependencies import get_db
from app.dependencies.auth import require_roles
from app.dependencies.auth_admin import get_auth_admin
from app.main import app
from app.repositories import staff_users
from app.schemas.staff import StaffContext, StaffProfileResponse, StaffRole

ISSUER = "https://test-project.supabase.co/auth/v1"
KID = "test-key"
PRIVATE_KEY = ec.generate_private_key(ec.SECP256R1())
AUTH_USER_ID = uuid4()
BLOCK, CLF, THEMATIC = uuid4(), uuid4(), uuid4()

SCOPES = {
    StaffRole.CLF_MANAGER: (BLOCK, CLF, None),
    StaffRole.AREA_COORDINATOR: (BLOCK, None, THEMATIC),
    StaffRole.BLOCK_ADMIN: (BLOCK, None, None),
    StaffRole.STATE_PROJECT_MANAGER: (None, None, THEMATIC),
    StaffRole.STATE_ADMIN: (None, None, None),
}


@app.get("/test/admins-only", include_in_schema=False)
async def admins_only(
    staff: Annotated[
        StaffContext,
        Depends(require_roles(StaffRole.STATE_ADMIN, StaffRole.BLOCK_ADMIN)),
    ],
):
    return {"role": staff.role}


def make_token(key=PRIVATE_KEY, alg="ES256", kid=KID, drop=(), **overrides) -> str:
    now = int(time.time())
    claims = {
        "iss": ISSUER,
        "aud": "authenticated",
        "sub": str(AUTH_USER_ID),
        "iat": now,
        "exp": now + 3600,
        "role": "authenticated",
    } | overrides
    for name in drop:
        del claims[name]
    return jwt.encode(claims, key, algorithm=alg, headers={"kid": kid})


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def make_staff(role=StaffRole.STATE_ADMIN, status="active") -> StaffContext:
    block_id, clf_id, thematic_id = SCOPES[role]
    return StaffContext(
        id=uuid4(),
        auth_user_id=AUTH_USER_ID,
        phone="+919876543210",
        full_name="Test Staff",
        role=role,
        block_id=block_id,
        clf_id=clf_id,
        thematic_id=thematic_id,
        account_status=status,
    )


@pytest.fixture(autouse=True)
def jwks(monkeypatch):
    """Serve our test key in place of the Supabase JWKS endpoint."""
    jwk = json.loads(ECAlgorithm.to_jwk(PRIVATE_KEY.public_key()))
    jwk |= {"kid": KID, "alg": "ES256", "use": "sig"}
    security.get_jwks_client.cache_clear()
    monkeypatch.setattr(
        security.get_jwks_client(), "fetch_data", lambda: {"keys": [jwk]}
    )
    yield
    security.get_jwks_client.cache_clear()


@pytest.fixture
def accounts(monkeypatch) -> dict[UUID, StaffContext]:
    """In-memory staff_users, keyed by auth_user_id."""
    records: dict[UUID, StaffContext] = {}

    async def lookup(conn, auth_user_id):
        return records.get(auth_user_id)

    async def profile(conn, staff_id):
        staff = next(s for s in records.values() if s.id == staff_id)
        return StaffProfileResponse(
            **staff.model_dump(),
            block_name="Block" if staff.block_id else None,
            clf_name="CLF" if staff.clf_id else None,
            thematic_name="Thematic" if staff.thematic_id else None,
        )

    monkeypatch.setattr(staff_users, "get_staff_by_auth_user_id", lookup)
    monkeypatch.setattr(staff_users, "get_staff_profile", profile)
    return records


@pytest.fixture
def client(accounts):
    app.dependency_overrides[get_db] = lambda: None
    # Not used as a context manager, so the lifespan never opens the pool.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize("role", list(StaffRole))
def test_valid_token_returns_role_and_scope(client, accounts, role):
    staff = accounts[AUTH_USER_ID] = make_staff(role)

    response = client.get("/api/v1/staff/me", headers=bearer(make_token()))

    assert response.status_code == 200
    assert response.json() == staff.model_dump(
        mode="json", exclude={"auth_user_id", "account_status"}
    ) | {
        "block_name": "Block" if staff.block_id else None,
        "clf_name": "CLF" if staff.clf_id else None,
        "thematic_name": "Thematic" if staff.thematic_id else None,
    }


@pytest.mark.parametrize(
    "headers", [{}, {"Authorization": "Basic abc"}, {"Authorization": "Bearer"}]
)
def test_missing_token(client, accounts, headers):
    accounts[AUTH_USER_ID] = make_staff()
    response = client.get("/api/v1/staff/me", headers=headers)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


PUBLIC_PEM = PRIVATE_KEY.public_key().public_bytes(
    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
)

INVALID_TOKENS = {
    "garbage": lambda: "not-a-jwt",
    "expired": lambda: make_token(exp=int(time.time()) - 60),
    "wrong signature": lambda: make_token(key=ec.generate_private_key(ec.SECP256R1())),
    "unknown key id": lambda: make_token(kid="other"),
    "wrong issuer": lambda: make_token(iss="https://evil.supabase.co/auth/v1"),
    "wrong audience": lambda: make_token(aud="anon"),
    "alg none": lambda: make_token(key=None, alg="none"),
    "symmetric alg": lambda: make_token(key="x" * 32, alg="HS256"),
    "public key as hmac secret": lambda: _hs256_with_public_key(),
    "non-uuid subject": lambda: make_token(sub="someone"),
    "no subject": lambda: make_token(drop=["sub"]),
    "no expiry": lambda: make_token(drop=["exp"]),
}


def _hs256_with_public_key() -> str:
    # PyJWT refuses to sign with a PEM, so assemble the attack token by hand.
    import base64
    import hashlib
    import hmac

    _, payload, _ = make_token().split(".")
    header = base64.urlsafe_b64encode(
        json.dumps({"alg": "HS256", "typ": "JWT", "kid": KID}).encode()
    ).rstrip(b"=")
    signed = header + b"." + payload.encode()
    mac = hmac.new(PUBLIC_PEM, signed, hashlib.sha256).digest()
    return (signed + b"." + base64.urlsafe_b64encode(mac).rstrip(b"=")).decode()


@pytest.mark.parametrize("name", INVALID_TOKENS)
def test_invalid_tokens(client, accounts, name):
    accounts[AUTH_USER_ID] = make_staff()
    response = client.get("/api/v1/staff/me", headers=bearer(INVALID_TOKENS[name]()))
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired access token"}


def test_missing_staff_record(client):
    response = client.get("/api/v1/staff/me", headers=bearer(make_token()))
    assert response.status_code == 403


def test_inactive_account(client, accounts):
    accounts[AUTH_USER_ID] = make_staff(status="inactive")
    response = client.get("/api/v1/staff/me", headers=bearer(make_token()))
    assert response.status_code == 403


@pytest.mark.parametrize("role", list(StaffRole))
def test_require_roles(client, accounts, role):
    accounts[AUTH_USER_ID] = make_staff(role)
    response = client.get("/test/admins-only", headers=bearer(make_token()))
    allowed = role in {StaffRole.STATE_ADMIN, StaffRole.BLOCK_ADMIN}
    assert response.status_code == (200 if allowed else 403)


def test_client_supplied_role_is_ignored(client, accounts):
    accounts[AUTH_USER_ID] = make_staff(StaffRole.CLF_MANAGER)
    token = make_token(
        role="state_admin",
        app_metadata={"role": "state_admin"},
        user_metadata={"role": "state_admin"},
    )
    response = client.get(
        "/test/admins-only?role=state_admin",
        headers=bearer(token) | {"X-Role": "state_admin"},
    )
    assert response.status_code == 403


def test_require_roles_needs_a_role():
    with pytest.raises(ValueError):
        require_roles()


def test_signing_keys_unavailable(client, monkeypatch):
    def fail():
        raise jwt.PyJWKClientConnectionError("down")

    monkeypatch.setattr(security.get_jwks_client(), "fetch_data", fail)
    response = client.get("/api/v1/staff/me", headers=bearer(make_token()))
    assert response.status_code == 503


def test_database_unavailable(client, monkeypatch):
    async def fail(conn, auth_user_id):
        raise OperationalError("secret connection details")

    monkeypatch.setattr(staff_users, "get_staff_by_auth_user_id", fail)
    response = client.get("/api/v1/staff/me", headers=bearer(make_token()))
    assert response.status_code == 503
    assert "secret" not in response.text


@pytest.mark.parametrize("role", [r for r in StaffRole if r != StaffRole.STATE_ADMIN])
@pytest.mark.parametrize("method", ["GET", "POST"])
def test_staff_management_is_state_admin_only(client, accounts, role, method):
    app.dependency_overrides[get_auth_admin] = lambda: None
    accounts[AUTH_USER_ID] = make_staff(role)
    response = client.request(
        method,
        "/api/v1/staff",
        headers=bearer(make_token()),
        json={"role": "block_admin", "phone": "+919800000001", "block_id": str(BLOCK)},
    )
    assert response.status_code == 403


@pytest.mark.parametrize("path", ["/staff", "/blocks", "/thematics"])
def test_staff_data_requires_authentication(client, path):
    assert client.get(f"/api/v1{path}").status_code == 401
