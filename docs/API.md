# API

All application endpoints use `/api/v1`. FastAPI publishes interactive docs at `/docs` and the OpenAPI schema at `/openapi.json`.

Implemented: `/health`; `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`; `/questions` GET/POST and question GET; `/groups` GET/POST, group join, member list/role update/removal, group assessments POST and group summary; `/attempts` POST; attempt plan GET/POST, run, final submission, hints, history; `/users/me/progress` and `/users/me/recommendations`.

Not implemented: password recovery/reset, question edit/version routes, organization APIs, assignment and complete timed-assessment start/submit/result endpoints, assessment exports, individual reports, complexity analysis and plan-feedback endpoints. Auth uses a browser cookie; write endpoints validate Pydantic input. Attempt responses are scoped to their owner, and group membership/report management requires a group-admin membership.
