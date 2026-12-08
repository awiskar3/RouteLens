"""create initial RouteLens relational schema"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

uuid = postgresql.UUID(as_uuid=True)
jsonb = postgresql.JSONB()


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.create_table("users", sa.Column("id", uuid, primary_key=True), sa.Column("email", sa.String(320), nullable=False, unique=True), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("display_name", sa.String(120), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_users_email", "users", ["email"])
    op.create_table("sessions", sa.Column("id", uuid, primary_key=True), sa.Column("user_id", uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("token_hash", sa.String(128), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_sessions_user_id", "sessions", ["user_id"]); op.create_index("ix_sessions_token_hash", "sessions", ["token_hash"]); op.create_index("ix_sessions_expires_at", "sessions", ["expires_at"])
    op.create_table("prefixes", sa.Column("id", uuid, primary_key=True), sa.Column("normalized", sa.String(64), nullable=False, unique=True), sa.Column("address_family", sa.Integer, nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_prefixes_normalized", "prefixes", ["normalized"])
    op.create_table("autonomous_systems", sa.Column("id", uuid, primary_key=True), sa.Column("asn", sa.Integer, nullable=False, unique=True), sa.Column("name", sa.String(255)), sa.Column("country", sa.String(2)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_autonomous_systems_asn", "autonomous_systems", ["asn"])
    op.create_table("bgp_events", sa.Column("id", uuid, primary_key=True), sa.Column("prefix_id", uuid, sa.ForeignKey("prefixes.id", ondelete="RESTRICT"), nullable=False), sa.Column("collector", sa.String(80), nullable=False, server_default="unknown"), sa.Column("event_type", sa.String(16), nullable=False), sa.Column("peer_asn", sa.Integer), sa.Column("origin_asn", sa.Integer), sa.Column("as_path", jsonb), sa.Column("source", sa.String(16), nullable=False), sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_bgp_events_prefix_id", "bgp_events", ["prefix_id"]); op.create_index("ix_bgp_events_observed_at", "bgp_events", ["observed_at"]); op.create_index("ix_bgp_events_prefix_time", "bgp_events", ["prefix_id", "observed_at"])
    op.create_table("incidents", sa.Column("id", uuid, primary_key=True), sa.Column("prefix_id", uuid, sa.ForeignKey("prefixes.id", ondelete="RESTRICT"), nullable=False), sa.Column("detection_type", sa.String(40), nullable=False), sa.Column("severity", sa.String(16), nullable=False), sa.Column("status", sa.String(16), nullable=False, server_default="open"), sa.Column("evidence", jsonb, nullable=False), sa.Column("summary", sa.Text, nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_incidents_prefix_id", "incidents", ["prefix_id"]); op.create_index("ix_incidents_status_severity", "incidents", ["status", "severity"])
    op.create_table("incident_notes", sa.Column("id", uuid, primary_key=True), sa.Column("incident_id", uuid, sa.ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False), sa.Column("user_id", uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("body", sa.Text, nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("watchlists", sa.Column("id", uuid, primary_key=True), sa.Column("user_id", uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(120), nullable=False), sa.Column("description", sa.Text), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_watchlists_user_id", "watchlists", ["user_id"])
    op.create_table("watchlist_items", sa.Column("id", uuid, primary_key=True), sa.Column("watchlist_id", uuid, sa.ForeignKey("watchlists.id", ondelete="CASCADE"), nullable=False), sa.Column("item_type", sa.String(16), nullable=False), sa.Column("item_value", sa.String(80), nullable=False), sa.Column("label", sa.String(120)))
    op.create_index("ix_watchlist_items_watchlist_id", "watchlist_items", ["watchlist_id"]); op.create_index("ix_watchlist_items_item_value", "watchlist_items", ["item_value"])
    op.create_table("investigations", sa.Column("id", uuid, primary_key=True), sa.Column("user_id", uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("question", sa.Text, nullable=False), sa.Column("status", sa.String(16), nullable=False, server_default="running"), sa.Column("answer", sa.Text), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("investigation_steps", sa.Column("id", uuid, primary_key=True), sa.Column("investigation_id", uuid, sa.ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False), sa.Column("tool_name", sa.String(80), nullable=False), sa.Column("arguments", jsonb, nullable=False), sa.Column("result", jsonb), sa.Column("status", sa.String(16), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("evidence_records", sa.Column("id", uuid, primary_key=True), sa.Column("investigation_id", uuid, sa.ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False), sa.Column("source_type", sa.String(32), nullable=False), sa.Column("source_id", sa.String(255), nullable=False), sa.Column("snapshot", jsonb, nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))


def downgrade() -> None:
    for table in ("evidence_records", "investigation_steps", "investigations", "watchlist_items", "watchlists", "incident_notes", "incidents", "bgp_events", "autonomous_systems", "prefixes", "sessions", "users"):
        op.drop_table(table)
