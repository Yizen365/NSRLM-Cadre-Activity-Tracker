import os
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import make_conninfo

# Set before the app is imported. These override .env, so tests can never reach
# the configured Supabase project or database.
os.environ["SUPABASE_URL"] = "https://test-project.supabase.co"
os.environ["SUPABASE_DATABASE_URL"] = "postgresql://unused@127.0.0.1:1/unused"
os.environ["SUPABASE_SECRET_KEY"] = "unused"

ADMIN_URL = os.environ.get("TEST_DATABASE_URL")
SNIPPETS = Path(__file__).parents[1] / "supabase" / "snippets"
SCHEMA_FILES = [
    "roles_and_schemas.sql",
    "functions.sql",
    "geography.sql",
    "organizations.sql",
    "thematics_and_staff.sql",
]


@pytest.fixture(scope="module")
def database_url():
    """A throwaway database with the real schema.

    Opt in with TEST_DATABASE_URL, a connection string allowed to create
    databases, such as postgresql://postgres:postgres@127.0.0.1:54322/postgres
    """
    if not ADMIN_URL:
        pytest.skip("TEST_DATABASE_URL is not set")

    name = f"nsrlm_test_{uuid4().hex}"
    with psycopg.connect(ADMIN_URL, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            url = make_conninfo(ADMIN_URL, dbname=name)
            with psycopg.connect(url) as conn:
                for file in SCHEMA_FILES:
                    conn.execute((SNIPPETS / file).read_text(encoding="utf-8"))
            yield url
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
