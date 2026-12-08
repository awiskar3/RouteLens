# RouteLens project status

## Current milestone: Phase 5 — Hardening and deployment handoff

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
- Incident status/note API contracts and PDF report generation added.
- Optional RIS collector now persists normalized live events through an authenticated API ingestion endpoint; BGP monitor uses bounded SSE in demo mode.

Completed in the current local build:

- Database models/migrations and authentication foundation.
- RIPEstat integration, prefix/ASN explorers, RPKI, and source-labelled demo fallback.
- RIS Live bounded collector, topology, incidents, watchlists, analyst, and deployment configuration.

Still in progress:

- Persisted incident state/notes UI wiring and report links.
- Full end-to-end browser verification.
- GitHub push and public deployment.

Known limitations:

- Live RIPE RIS and PostgreSQL are not enabled until services are started with Docker.
- AI provider integration is intentionally optional and follows after core routing exploration.
- Deployment requires a target GitHub repository and hosting credentials; local source is prepared first.
- This environment currently cannot resolve PyPI, npm, or GitHub, so dependency-backed test/build runs and the first push must happen from a network-enabled environment.

Next:

1. Finish persisted incident workflows and evidence-linked report export.
2. Install dependencies in a network-enabled environment and run the full test/build matrix.
3. Push `main` to GitHub and deploy the Docker services.

## Verification log

- Python source and migration syntax: passed with `python3 -m compileall`.
- Git whitespace check: passed with `git diff --check`.
- Pytest/npm build/Docker smoke tests: not runnable here because dependencies are unavailable and Docker is not installed.
- Git remote: `https://github.com/awiskar3/RouteLens.git`, local branch `main`; push pending GitHub DNS/auth availability.
