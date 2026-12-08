# Migrations

Alembic is configured in `alembic.ini`. The first revision will be generated
after the async database engine/session wiring is added in Phase 2. Keeping the
model contract in source now makes the relational boundaries explicit without
pretending a migration has run before PostgreSQL is available.
