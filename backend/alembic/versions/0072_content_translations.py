"""content_translations — 이슈 제목 기계 번역 저장소 (다국어 뉴스 번역)

마이그레이션 번호는 코디네이터 배정(0072). main 에 합칠 때의 직전 번호는 0070(PR #26 Pro+)으로 본다.
합치는 순서가 바뀌면 down_revision 을 그때의 마지막 번호로 맞출 것.

Revision ID: 0072
Revises: 0070
"""
import sqlalchemy as sa
from alembic import op

revision = "0072"
down_revision = "0070"


def upgrade() -> None:
    op.create_table(
        "content_translations",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("entity_type", sa.String(16), nullable=False),
        sa.Column("entity_id", sa.String(64), nullable=False),
        sa.Column("field", sa.String(16), nullable=False),
        sa.Column("lang", sa.String(8), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("source_hash", sa.String(40), nullable=False),
        sa.Column("provider", sa.String(16), nullable=False),
        sa.Column("model", sa.String(64), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint("entity_type", "entity_id", "field", "lang", name="uq_content_translation"),
    )


def downgrade() -> None:
    op.drop_table("content_translations")
