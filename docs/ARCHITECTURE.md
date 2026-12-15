# Architecture

The pilot is a modular monolith: Next.js frontend → versioned FastAPI REST API → SQLAlchemy persistence in SQLite (local) or PostgreSQL (Compose). The API owns identity, permissions, attempt state, plan revisions, hint records, and score calculation.

External integrations are adapter boundaries. `services/runner.py` submits code to Judge0; it never calls `exec` or runs code in the API process. `services/ai.py` calls an OpenAI-compatible chat completion endpoint and validates the required hint fields before persisting a hint. Missing configuration returns an explicit service error.

Current execution and AI operations are synchronous request/response flows. A queue, Redis, workers, request-level quotas, and robust job-state polling are future work. Migrations run via Alembic; API startup does not silently create production tables.
