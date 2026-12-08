# RouteLens contributor guide

## Structure

- `frontend/`: Next.js App Router UI. Keep data access in `lib/` and reusable UI in `components/`.
- `backend/`: FastAPI API and domain services. Routes validate and delegate; integrations own external calls.
- `collector/`: optional bounded BGP ingestion process. It must never be required for the API to boot.
- `docs/`: architecture notes and operational documentation.

## Conventions

- Use strict TypeScript and typed Python. Avoid `any` and unvalidated dictionaries at boundaries.
- Keep demo data explicit: every response includes a `source` of `live`, `cached`, or `demo`.
- Never describe an unusual routing event as a confirmed hijack without evidence.
- External RIPE calls must have timeouts, caching, and a clear user-facing fallback.
- New API behavior needs a focused pytest test; new UI behavior needs a Vitest or Playwright test where practical.
- Update `PROJECT_STATUS.md` when a milestone changes.

## Local commands

```bash
docker compose up --build
cd frontend && npm install && npm run dev
cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
```
