# Security notes

Implemented controls: PBKDF2 password hashes; signed expiring HTTP-only SameSite=Lax session cookie; credentialed CORS allowlist; normalized unique account email; attempt-owner checks; group-admin authorization; last-group-admin protection; group join-code hashing; non-public test-case serialization; Pydantic request validation; backend-owned score calculation; provider keys are server-side.

Operational requirements: set a random 32+ character `SESSION_SECRET`, use HTTPS and `SESSION_COOKIE_SECURE=true`, restrict database access, use a hardened isolated Judge0 deployment, configure outbound network restrictions/quotas, rotate credentials, and back up the database. The Compose sample is for local development, not a hardened production deployment.

Deferred controls include login/hint/run rate limits, email verification, password recovery and revocation of already-issued stateless sessions, CSRF tokens, audit logs, user suspension UI, content moderation, data export/deletion, formal retention settings, and security review. There is no claim of legal compliance or perfect AI-use detection.
