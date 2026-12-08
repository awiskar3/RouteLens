# RouteLens

RouteLens is an Internet routing intelligence workspace for exploring prefixes, ASNs, BGP changes, and routing anomalies with evidence-aware language.

## Architecture

```text
Next.js + TypeScript  →  FastAPI  →  PostgreSQL
        ↓                    ↓
  charts/topology      RIPEstat / RIS Live
                             ↑
                      bounded collector
```

The UI is a dark-first observability product. The API keeps external data provenance explicit (`live`, `cached`, or `demo`) so sample data is never silently presented as real-time routing information.

## Stack

- Next.js App Router, React, TypeScript, Tailwind, Lucide, Recharts, Cytoscape.js
- FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, httpx
- PostgreSQL, Docker Compose
- Pytest, Vitest, Playwright, GitHub Actions

## Networking concepts

RouteLens treats a prefix as an IP network, an ASN as an administrative routing domain, an AS path as an observed sequence of ASNs, and announcements/withdrawals as BGP state changes. An unusual origin or path change is surfaced as potentially suspicious and requires investigation; it is not automatically a hijack.

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

The Compose file also has safe demo defaults through `.env.example`, so a fresh clone can boot without secrets; copy `.env.example` to `.env` when changing configuration. `NEXT_PUBLIC_API_URL` is a build-time frontend setting and must point at the deployed API URL for hosted builds.

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

For frontend-only iteration: `cd frontend && npm install && npm run dev`.

For API-only iteration:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic -c alembic.ini upgrade head
.venv/bin/uvicorn app.main:app --reload
```

Run backend tests with `backend/.venv/bin/pytest`; run frontend checks with `cd frontend && npm run lint && npm run build`.

## Data sources and limitations

Live prefix metadata is obtained from RIPEstat Routing Status when enabled. RIS Live is an optional bounded stream and is not required for the API to start. Demo mode contains curated, clearly labelled observations for offline demonstrations. Public services are rate limited and should not be overloaded. See the [RIPEstat Routing Status documentation](https://stat.ripe.net/docs/data-api/api-endpoints/routing-status.html).

## Project docs

- [Architecture](docs/architecture.md)
- [API notes](docs/api.md)
- [Project status](PROJECT_STATUS.md)

The AI analyst accepts `AI_PROVIDER=none`, `openai`, or `anthropic`. With no provider key it runs the controlled evidence tools and returns a deterministic evidence summary; configured providers only synthesize from those retrieved tool results.

## Deployment

`render.yaml` describes a Docker-based Render deployment for the API, frontend, and PostgreSQL. If Render assigns different service URLs, update `FRONTEND_ORIGIN` and `NEXT_PUBLIC_API_URL` in the Blueprint settings before redeploying. The API container runs the Alembic migration on startup. The same Dockerfiles can be used on any container platform.

If Docker cannot be installed on the host, use the non-Docker path in [operations.md](docs/operations.md). Read-only demo exploration does not require PostgreSQL; authenticated features do.
