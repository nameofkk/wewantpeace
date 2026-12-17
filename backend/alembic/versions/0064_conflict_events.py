"""conflict_events — 교전 이벤트 한 점씩 (전쟁 연출: 교전 원·미사일 아크·타임라인)

새 표만 만든다. 기존 표·데이터는 건드리지 않는다.
주의: backend 컨테이너는 시작할 때 alembic upgrade head 를 돌리므로, 이 파일이 main 에 들어가
배포되는 순간 운영 DB 에 표가 생긴다 (운영자 확인 뒤 병합).

Revision ID: 0064
Revises: 0063
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0064"
down_revision = "0063"


def upgrade() -> None:
    op.create_table(
        "conflict_events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("external_id", sa.String(128), nullable=False),
        sa.Column("event_type", sa.String(24), nullable=False),
        sa.Column("occurred_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("country_code", sa.String(4), nullable=True),
        sa.Column("place_name", sa.String(256), nullable=True),
        sa.Column("lat", sa.Float(), nullable=False),
        sa.Column("lon", sa.Float(), nullable=False),
        sa.Column("geo_precision", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("origin_lat", sa.Float(), nullable=True),
        sa.Column("origin_lon", sa.Float(), nullable=True),
        sa.Column("origin_estimated", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("actor1", sa.String(256), nullable=True),
        sa.Column("actor2", sa.String(256), nullable=True),
        sa.Column("fatalities", sa.Integer(), nullable=True),
        sa.Column("source_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("is_estimated", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("cluster_id", sa.Uuid(), sa.ForeignKey("issue_clusters.id", ondelete="SET NULL"), nullable=True),
        sa.Column("url", sa.String(1024), nullable=True),
        sa.Column("raw", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint("source", "external_id", name="uq_conflict_events_source_ext"),
    )
    op.create_index("ix_conflict_events_occurred", "conflict_events", ["occurred_at"])
    op.create_index("ix_conflict_events_country_occurred", "conflict_events", ["country_code", "occurred_at"])


def downgrade() -> None:
    op.drop_index("ix_conflict_events_country_occurred", table_name="conflict_events")
    op.drop_index("ix_conflict_events_occurred", table_name="conflict_events")
    op.drop_table("conflict_events")
