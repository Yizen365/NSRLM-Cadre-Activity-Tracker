# API Backend — Development Guidelines

## 1. Technology Stack

- **Framework:** FastAPI
- **Language:** Python
- **Database:** Supabase PostgreSQL
- **Database Driver:** `psycopg[binary,pool]` (Psycopg 3)
- **Database Access:** Asynchronous connection pooling
- **Validation & Serialization:** Pydantic
- **Migrations:** Supabase CLI migrations
- **Deployment:** Google Cloud Run

## 2. Database Access

- Do NOT use SQLAlchemy or any ORM.
- Write plain SQL using Psycopg 3.
- Use Psycopg's asynchronous connection pool (`AsyncConnectionPool`) for database connections.
- Initialize the pool during FastAPI application startup and close it during shutdown.
- Use Pydantic models for request validation and response serialization.
- Use Psycopg's `class_row` to map query results directly into Pydantic models where appropriate.
- Always use parameterized queries. Never interpolate user input or variables into SQL using f-strings, string concatenation, or formatting.
- Keep database operations asynchronous.

## 3. Project Architecture

Follow a modular, domain-oriented structure.

- **Routes:** Handle HTTP requests, dependencies, authentication requirements, and response codes.
- **Services:** Contain business logic and coordinate operations across repositories.
- **Repositories:** Own all SQL queries and database operations. Maintain one repository module per domain.
- **Models:** Define Pydantic request, response, and internal data models.
- **Dependencies:** Manage shared dependencies such as database connections and authenticated users.

Never place SQL queries directly inside route handlers or service modules.

## 4. Database Conventions

- Treat Supabase PostgreSQL as the source of truth for the database schema.
- Database schema changes must be implemented through Supabase CLI migrations.
- Do not modify the database schema independently of migration files.
- Respect existing constraints, foreign keys, indexes, triggers, functions, and database enums.
- Do not duplicate database-level validation unnecessarily in application code.
- Use transactions for operations involving multiple dependent database writes.
- Never expose database credentials or service-role keys to clients.

## 5. Authentication & Authorization

- Use Supabase Auth for phone OTP authentication.
- Verify Supabase access tokens on the backend.
- Enforce role-based and resource-level authorization in the backend.
- Never trust role, block, CLF, or thematic identifiers supplied by the client without validating permissions.
- Staff account provisioning is restricted to authorized administrators.

## 6. General Development Rules

- Follow existing project conventions before introducing new patterns.
- Keep functions focused and avoid unnecessary abstractions.
- Use dependency injection for shared resources.
- Handle database errors explicitly and return appropriate HTTP errors.
- Never expose internal exceptions, SQL queries, or sensitive information in API responses.
- Use environment variables for configuration.
- Do not introduce additional dependencies without a clear justification.
- Do not invent business rules, database fields, or workflows. Refer to the project's specifications and existing SQL schema. Ask for clarification when requirements are ambiguous.

## 7. Important Project Constraints

This backend belongs to the NSRLM Cadre Activity Tracker.

- The system supports approximately 8,000 cadres.
- The mobile application must support offline report drafting and later submission.
- Report approval follows the defined organizational hierarchy.
- Historical reports must remain consistent when task configurations change.
- Google Cloud Storage will handle report evidence uploads.
- Payment processing is outside the scope of this application.

**Primary principle:** Keep the backend predictable, maintainable, secure, and consistent with the documented database schema and business workflows.