# Zyveniq

**Learn with purpose. Prove your potential.**

Zyveniq is a pilot coding-practice platform focused on the problem-solving process. Learners save a structured plan before running code, use an isolated Judge0 integration when configured, and keep an attempt and hint history.

## Pilot scope

Implemented: account registration/login/logout, signed HTTP-only sessions, public question library, plan version history, personal attempts, groups with secure one-time-visible join codes and admin roles, author-created questions, configured code execution, structured AI hint adapter, deterministic hint deductions, recommendation rules, assessment creation records, and group summary counts.

Partially implemented: assessment records can be created, but scheduled starts, timed learner attempts, deadline enforcement, results release, and detailed admin reports are deferred. Question test cases are stored separately from public question responses and submissions score against them; seeded questions provide small demonstration test sets only. Correctness is limited to the configured tests.

Deferred: password reset, email verification, platform-admin console and account suspension, organizations, question editing/version preservation, question-specific admin test-case UI, hidden-test management UI, assignments, full assessment lifecycle, per-user reports/exports, rich analytics, detailed complexity analysis, AI plan feedback, audit log, rate limiting, background execution jobs, notifications, and end-to-end browser tests. Do not use the pilot as a high-stakes hiring judge.

## Architecture

- `frontend/`: Next.js App Router, TypeScript, Tailwind CSS.
- `backend/app/`: FastAPI API, SQLAlchemy models, auth, Judge0 and OpenAI-compatible provider adapters.
- PostgreSQL is configured for Compose. SQLite is the default for local development.
- Alembic is the schema migration mechanism. Redis and a worker are deferred because current pilot requests are synchronous.
- API docs: `http://localhost:8000/docs`; OpenAPI JSON: `http://localhost:8000/openapi.json`.

## Requirements

- Python 3.11+ and pip.
- Node.js 20+ and pnpm (or Corepack).
- Docker Desktop only for the PostgreSQL Compose setup.

## Local development (SQLite)

From the repository root in PowerShell:

```powershell
Copy-Item .env.example .env
# Set SESSION_SECRET in .env to a new random value of 32+ characters.
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install -e 'backend[test]'
Set-Location backend
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```powershell
Set-Location frontend
pnpm install --frozen-lockfile
pnpm dev
```

Open `http://localhost:3000`. API health is `http://localhost:8000/api/v1/health`. Registration and the local dashboard work without AI or code-runner credentials. Run `python -m app.seed` again after deleting the local SQLite database. The seed script skips when questions exist.

`backend/requirements.lock` records the tested resolved Python dependencies. For a reproducible install in the matching Python/platform environment, use `python -m pip install -r backend/requirements.lock` from the repository root instead of resolving the ranges in `pyproject.toml`.

## PostgreSQL with Docker Compose

Install and start Docker Desktop first; Docker is not included in this development environment. Then:

```powershell
Copy-Item .env.example .env
# Set SESSION_SECRET and POSTGRES_PASSWORD to fresh random secrets.
docker compose up --build
```

Compose starts PostgreSQL, applies migrations, seeds the three demo questions, and starts both web applications. PostgreSQL is only reachable on the internal Compose network. Web/API ports bind to loopback for local use.

## Configuration

Copy `.env.example` to `.env`. `SESSION_SECRET` must be a randomly generated value of at least 32 characters; never use the example or development fallback outside local experimentation. `DATABASE_URL` defaults to `sqlite:///./thinkcode.db`; use `postgresql+psycopg://...` for PostgreSQL. `FRONTEND_ORIGIN` must match the browser origin for credentialed API calls. Set `SESSION_COOKIE_SECURE=true` behind HTTPS in production.

To enable Judge0, set `JUDGE0_URL` to the deployment base URL and set `JUDGE0_API_KEY` if required. Python, C, C++, and Java IDs are mapped in `backend/app/services/runner.py`. Code goes to that remote runner; the API does not execute learner code itself. Configure Judge0 with its own isolation and network/filesystem restrictions. Runner support has not been validated against a live Judge0 service in this environment.

For AI hints, configure an OpenAI-compatible chat completions endpoint with `AI_BASE_URL`, `AI_API_KEY`, and `AI_MODEL`. Credentials stay on the backend. Without these values, the API returns 503 and does not create a hint or deduction. The configured endpoint and model are not validated until requested.

## Migrations, seed, tests

```powershell
Set-Location backend
alembic upgrade head
python -m app.seed
pytest
```

Create a migration after changing SQLAlchemy models with `alembic revision --autogenerate -m "describe change"`; inspect the generated migration before applying it. Test uses a temporary in-memory SQLite database and configured service failures; production AI/runner services are not faked as live functionality.

Frontend checks:

```powershell
Set-Location frontend
pnpm lint
pnpm exec tsc --noEmit
pnpm build
```

## Scoring policy

Assessment-mode hints use a server-side ledger: syntax 10, data structure 15, algorithm 20, complexity-only 5 points. Learning-mode hints do not deduct points. A final incorrect result is zero; a correct result is `max(0, question maximum - ledger deductions)`. The current frontend starts learning-mode attempts. Distinct hint events are billed separately. Policy version is stored on ledger rows. There is no assessment UI to set/lock policy yet.

Example: max 100; two syntax hints, one data-structure hint, and one complexity hint deduct 40, so a correct final earns 60. An incorrect final earns 0. A score remains unknown until a final submission is evaluated.

Complexity-only guidance is constrained by the backend gate: a latest final passed submission, a known complexity target, and an inefficiency signal must exist. Static complexity analysis and meaningful-inefficiency detection are not implemented, so the service does not independently establish those signals; no automated optimization workflow is exposed yet.

## Security and operation limits

Passwords use PBKDF2-HMAC-SHA256; sessions are signed and stored in HTTP-only SameSite=Lax cookies. Authorization is enforced for attempt ownership and group-admin routes. Join codes are hashed in storage and only returned on group creation. Hidden test cases are omitted from public question responses. Database tables require Alembic migration before serving. The API currently uses synchronous SQLAlchemy sessions and in-process operations, lacks rate limiting and password recovery, and has no automated admin bootstrap flow. Use TLS, strong secrets, backups, provider quotas, and production-grade isolated execution before deploying to real classes. No compliance certification is claimed.

## Further documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Database](docs/DATABASE.md)
- [API](docs/API.md)
- [Scoring policy](docs/SCORING_POLICY.md)
- [AI behavior](docs/AI_BEHAVIOR.md)
- [Security](docs/SECURITY.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Development](docs/DEVELOPMENT.md)
