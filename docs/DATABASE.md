# Database

Alembic migrations define the schema. UUIDs are represented as portable strings; timestamps are UTC-aware on creation. `users` stores normalized unique emails and password hashes. `groups` store a hashed join code; `group_members` enforce one membership per user/group and carry the admin/member role. `questions` store public statements and private JSON test cases in separate response paths. Attempts own versioned `solution_plans`, `submissions`, `hint_events`, and a `score_ledger` with a unique hint reference. `assessments` store a group, selected question IDs, schedule, duration, AI flag, and draft/scheduled status.

Organization tenancy, question version snapshots, assessment attempt rows, verification/reset tokens, audit logs, and retention policies are deferred. Review model and migration changes before use; never hand-edit production data to change scores.
