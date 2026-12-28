# NSRLM Cadre Activity Tracker

## 1. Project Overview

This repository contains the NSRLM Cadre Activity Tracker, a system for managing cadre activities, task assignments, report submissions, and hierarchical report approvals.

Before implementing any feature, understand the existing project documentation and follow its defined business rules. Do not make assumptions about workflows or organizational structures.

## 2. Repository Structure

This is a **pnpm monorepo** containing multiple applications, including a Python backend.

- `apps/api/` — FastAPI backend (Python).
- `apps/web/` — Web application.
- `apps/mobile/` — React Native Android application.
- `packages/` — Shared packages and configurations.

Use pnpm for JavaScript/TypeScript workspace management. Use `uv` for Python dependency and environment management.

Do not introduce Turborepo.

## 3. Project Documentation

Treat the following documents as the authoritative source of project requirements:

- `docs/overview.md` — Project overview, objectives, scope, and general architecture.
- `docs/geography-hierarchy.md` — District, block, and village hierarchy.
- `docs/organization-hierarchy.md` — Organizational structure and reporting relationships.
- `docs/users-hierarchy.md` — User roles, permissions, and account management.
- `docs/workflows/` — Detailed business workflows:
  - Cadre registration
  - Staff registration
  - Task creation and assignment
  - Report lifecycle

The database schema and ER diagram are maintained in the project's database documentation. Refer to them before making database-related changes.

If a document's actual filename or location differs, inspect the repository rather than creating a duplicate.

## 4. Development Guidelines

- Read relevant documentation before implementing or modifying features.
- Treat documented business rules and database constraints as authoritative.
- Maintain consistency across the API, web, and mobile applications.
- Do not duplicate business logic unnecessarily across applications.
- Do not modify existing architectural decisions without explicit justification.
- Do not invent requirements, database fields, relationships, or workflows.
- If requirements are ambiguous or documentation conflicts, ask for clarification before proceeding.
- Keep implementations simple, modular, and maintainable.

## 5. Application-Specific Instructions

Check for additional `CLAUDE.md` files within individual applications before working on them.

These files contain application-specific development conventions and technical constraints.

**Priority:** Follow project documentation for business requirements and application-specific `CLAUDE.md` files for implementation conventions.