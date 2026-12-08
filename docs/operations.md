# Local operations

## Without Docker

Run `./scripts/setup.sh`, then start the API and frontend in separate terminals:

```bash
make api
make frontend
```

The API can run in demo mode without PostgreSQL for read-only exploration, but
registration and watchlists require PostgreSQL and the Alembic migration.

## With Docker/Colima

```bash
colima start
docker compose up --build
```

The collector is intentionally separate from the API. Start it only with a
bounded `RIS_FILTER` and only after confirming the upstream service is healthy:

```bash
docker compose --profile collector up --build
```

It persists normalized live announcements and withdrawals through the API using
`COLLECTOR_TOKEN`; the default Compose profile does not start it.
