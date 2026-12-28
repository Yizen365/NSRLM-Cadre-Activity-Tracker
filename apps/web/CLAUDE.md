# Web Application Development Guidelines

## 1. Project Context

This is the web frontend for the NSRLM Cadre Activity Tracker.

**Stack:**
- Next.js (App Router)
- TypeScript
- React
- Tailwind CSS
- Supabase Auth (`@supabase/ssr`, `@supabase/supabase-js`)
- FastAPI backend

**Architecture:**
- FastAPI is the authoritative backend for business logic, data access and authorization.
- Supabase is used for authentication.
- Communicate with application data exclusively through FastAPI APIs.
- Never access application tables directly from the browser using Supabase.
- Never treat frontend checks as a security boundary.

## 2. General Engineering Principles

- Write clean, readable, maintainable and modular code.
- Follow established Next.js, React and TypeScript conventions.
- Apply separation of concerns and avoid code duplication (DRY).
- Prefer simple solutions over unnecessary abstractions.
- Keep components and functions focused on a single responsibility.
- Use descriptive and consistent naming conventions.
- Avoid unnecessarily large components and files.
- Do not introduce dependencies or architectural complexity without justification.
- Inspect existing code and reuse established patterns before implementing anything.

## 3. Project Structure

Maintain a modular, feature-oriented architecture.

Suggested organization:

```text
src/
├── app/              # Routes and layouts
├── components/
│   ├── ui/           # Generic reusable UI primitives
│   ├── layout/       # Sidebar, header, navigation
│   └── shared/       # Components shared across features
├── features/         # Feature-specific components and logic
├── hooks/            # Shared React hooks
├── lib/
│   ├── api/          # FastAPI client and endpoints
│   ├── supabase/     # Supabase clients
│   └── utils/        # Shared utilities
├── types/            # Shared TypeScript types
└── config/           # Application configuration
```

Adapt the structure as the application grows. Do not create unnecessary folders or abstractions.

Keep feature-specific components, hooks, types and utilities within their respective feature where practical.

## 4. Components and Reusability

- Build reusable components for recurring UI patterns.
- Check for existing components before creating new ones.
- Keep generic UI components separate from feature-specific components.
- Prefer composition over components with excessive props and conditional logic.
- Use well-defined, typed component props.
- Avoid duplicating layouts, styling and interaction logic.
- Do not force unrelated interfaces into overly generic components.

## 5. Styling and Design System

- Build a clean, professional and functional administrative interface.
- Ensure responsive layouts across desktop, tablet and mobile.
- Use Tailwind CSS as the primary styling solution.
- Define global styles and design tokens in `src/app/globals.css`.
- Centralize colors, typography, spacing, border radii and other design tokens using CSS variables and Tailwind integration.
- Maintain consistent colors, typography, spacing and component styles throughout the application.
- Avoid arbitrary hardcoded colors and excessive inline styles.
- Keep global CSS limited to application-wide styles.
- Maintain sufficient contrast and visible interaction states.

## 6. Next.js and React

- Follow Next.js App Router conventions.
- Prefer Server Components by default.
- Use `"use client"` only when client-side interactivity or browser APIs are necessary.
- Keep Client Components as small and localized as possible.
- Use appropriate loading, error and not-found boundaries.
- Follow React's rules of hooks.
- Avoid unnecessary state, effects and re-renders.
- Derive values from existing state instead of duplicating them.
- Use memoization only when justified.
- Handle data fetching, caching and revalidation deliberately.

## 7. TypeScript

- Use strict TypeScript.
- Avoid `any` and unnecessary type assertions.
- Define explicit types for component props, API requests and responses.
- Handle nullable and optional values correctly.
- Reuse existing types instead of duplicating definitions.
- Do not invent API response structures; follow actual backend contracts.
- Use runtime validation for untrusted data where appropriate.

## 8. API Communication

- Centralize FastAPI communication in `src/lib/api`.
- Use a reusable API client for common configuration, authentication headers and error handling.
- Organize endpoint functions by feature.
- Avoid scattering raw `fetch()` calls throughout components.
- Handle loading, validation, network and API errors consistently.
- Do not invent endpoints or implement backend business rules in the frontend.
- Paginate and filter large datasets through backend APIs where supported.

## 9. Supabase Authentication

- Use `@supabase/ssr` and follow official Next.js SSR integration patterns.
- Maintain separate browser and server Supabase clients where appropriate.
- Keep session handling centralized.
- Never expose the Supabase service role key or other secrets to the browser.
- Do not manually store authentication secrets in local storage.
- FastAPI must independently verify authentication tokens and enforce role-based and resource-level authorization.
- Frontend route protection is for navigation and user experience, not security.

## 10. Forms, Accessibility and UX

- Build reusable form controls and consistent validation patterns.
- Provide meaningful field-level validation errors.
- Use backend validation as the final authority.
- Handle loading, disabled, success and failure states.
- Use semantic HTML and accessible labels.
- Support keyboard navigation and visible focus indicators.
- Use appropriate ARIA attributes where necessary.
- Do not rely exclusively on color to communicate status.
- Ensure dialogs, dropdowns and interactive elements are accessible.

## 11. Security and Performance

- Never commit secrets or credentials.
- Never trust client-provided roles, permissions or identity claims.
- Avoid exposing sensitive information in logs or error messages.
- Never render untrusted HTML without appropriate sanitization.
- Minimize unnecessary client-side JavaScript.
- Avoid unnecessary dependencies and API requests.
- Use appropriate Next.js image optimization.
- Avoid caching user-specific or authorization-sensitive responses inappropriately.

## 12. Claude's Development Workflow

Before implementation:
1. Inspect the existing project structure and relevant documentation.
2. Understand the requested feature and its dependencies.
3. Check for existing components, utilities and established patterns.
4. Identify missing requirements and ask for clarification rather than guessing.

During implementation:
1. Follow the established architecture and design system.
2. Reuse existing components and utilities.
3. Keep changes focused and modular.
4. Do not modify unrelated files unnecessarily.
5. Do not invent business rules, API contracts or workflows.
6. Do not introduce dependencies without justification.
7. Do not bypass TypeScript or linting errors.

After implementation:
1. Run relevant lint and TypeScript checks.
2. Resolve errors introduced by your changes.
3. Verify the build when appropriate.
4. Summarize modified files and important implementation decisions.
5. Document significant architectural changes.

## 13. Core Principle

Prioritize correctness, maintainability, consistency, security and simplicity.

Build incrementally. Do not prematurely implement abstractions or infrastructure that the current requirements do not justify.

When uncertain about business requirements or architectural decisions, consult existing project documentation and ask for clarification rather than making assumptions.