# Architecture

- Navigation: Expo Router.
- Styling: Choose one styling approach and establish reusable design tokens.
- API: Centralized FastAPI client.
- Authentication: Supabase Auth with secure session storage.
- Offline storage: SQLite for persistent local drafts.
- Network handling: Queue submissions and retry when connectivity returns.
- Forms: Reusable form controls and validation.
- State management: Introduce a state library only when actual complexity warrants it.
- TypeScript: Strict mode.
- Platform: Android only; avoid unnecessary iOS-specific implementation.

For offline functionality, don't rely on AsyncStorage as your primary report database. SQLite is a better foundation for structured report drafts and submission queues.