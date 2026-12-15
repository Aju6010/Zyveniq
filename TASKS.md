# Build checklist

- [x] Inspect repository and requirements; workspace started empty.
- [x] Establish FastAPI, SQLAlchemy, Alembic, environment configuration, health checks.
- [x] Implement registration/login/logout, group creation/join/admin roles, public questions, planning history, attempts, configured-runner submissions, deterministic scoring, AI hint adapter, basic recommendations, and assessment records.
- [x] Build a responsive Next.js learner workspace connected to the API, including theme preference, search, plan form, code entry, group create/join, and useful error states.
- [x] Add Judge0 and OpenAI-compatible AI adapters with explicit unconfigured states.
- [x] Add database migrations, seed data, Docker Compose files, CI workflow, and product/security documentation.
- [x] Run backend tests, Alembic drift check, frontend lint/type check/production build, and local API/browser smoke checks.
- [ ] Complete assessment lifecycle, account recovery/verification, Monaco editor, admin/report surfaces, rate limits, and production security/operations hardening (see README limitations).
