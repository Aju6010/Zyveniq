# Deployment

Local pilot deployment uses Docker Compose with a private PostgreSQL service, API and Next.js web container. Database is not host-published; web and API bind to localhost. Compose runs Alembic then seeds the demo content before starting the API.

For a real deployment, provide managed PostgreSQL, TLS termination, a strong external session secret, secure cookies, backups and restore checks, provider quotas/monitoring, and a Judge0 service hardened independently. Set `FRONTEND_ORIGIN` to the exact HTTPS browser origin and rebuild the Next.js image with `NEXT_PUBLIC_API_URL` set to the reachable API URL. The Compose frontend build arg currently defaults to localhost and is not a production host configuration.

The application has no production observability, autoscaling, worker queue, migration rollback procedure, or disaster-recovery validation yet.
