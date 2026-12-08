# RouteLens project status

## Current milestone: Phase 1 — Foundation

Completed:

- Isolated monorepo created at `/Users/awiskarpokhrel/routelens`.
- Architecture, risk register, data-source boundary, and schema proposal documented.
- Next.js frontend shell with dashboard navigation and observability-first design direction.
- FastAPI backend health endpoint and typed API foundation.
- Docker Compose and environment template added.
- Initial CI workflow added.
- Prefix normalization and demo search endpoint added at `GET /api/v1/prefixes/search?query=...`.
- Bounded RIPEstat client scaffold added with configurable timeout.
- Live and demo prefix/IP search, ASN search, BGP event feed, topology graph, incident candidates, watchlist authorization, and optional analyst tool loop added.
- Initial Alembic migration and container deployment manifest added.
- Local setup script, Makefile, safe container migration startup, and registration UI added.
- RPKI validation and optional OpenAI/Anthropic synthesis adapters added.

In progress:

- Database models/migrations and authentication.
- RIPEstat integration and prefix/ASN explorer flows.
- Persisted incident workflows, RIS Live ingestion, full auth UI, report export, and production deployment remain.

Known limitations:

- Live RIPE RIS and PostgreSQL are not enabled until services are started with Docker.
- AI provider integration is intentionally optional and follows after core routing exploration.
- Deployment requires a target GitHub repository and hosting credentials; local source is prepared first.
- This environment currently cannot resolve PyPI, npm, or GitHub, so dependency-backed test/build runs and the first push must happen from a network-enabled environment.

Next:

1. Add SQLAlchemy models and Alembic migration.
2. Implement registration/login and session protection.
3. Implement real RIPEstat lookups with cache and demo fallback.

## Verification log

- Python source and migration syntax: passed with `python3 -m compileall`.
- Git whitespace check: passed with `git diff --check`.
- Pytest/npm build/Docker smoke tests: not runnable here because dependencies are unavailable and Docker is not installed.
- Git remote: `https://github.com/awiskar3/RouteLens.git`, local branch `main`; push pending GitHub DNS/auth availability.
