from fastapi import Request

from app.core.auth_admin import AuthAdmin


def get_auth_admin(request: Request) -> AuthAdmin:
    """Return the client created at application startup."""
    return request.app.state.auth_admin
