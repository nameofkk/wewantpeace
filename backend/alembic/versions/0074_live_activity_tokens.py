"""live_activity_tokens — iOS 다이내믹 아일랜드(라이브 액티비티) 푸시 토큰

user_push_tokens 와 따로 둔다. 기존 푸시가 '사용자당 최신 토큰 하나'를 고르기 때문에
섞이면 일반 알림이 끊긴다. 자세한 설명은 backend/app/models/live_activity.py.

마이그레이션 번호는 코디네이터 배정(0074). main 에 합칠 때의 직전 번호는 0073(PR #40)로 본다.
합치는 순서가 바뀌면 down_revision 을 그때의 마지막 번호로 맞출 것.

Revision ID: 0074
Revises: 0073
"""
import sqlalchemy as sa
from alembic import op

revision = "0074"
down_revision = "0073"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "live_activity_tokens",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("token", sa.String(400), nullable=False, unique=True),
        sa.Column("activity_id", sa.String(64), nullable=True),
        sa.Column("lang", sa.String(4), nullable=False, server_default="en"),
        sa.Column("sandbox", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("status", sa.String(16), nullable=False, server_default="active"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("last_seen_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("last_push_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.create_index("ix_live_activity_tokens_user_kind", "live_activity_tokens", ["user_id", "kind", "status"])


def downgrade() -> None:
    op.drop_index("ix_live_activity_tokens_user_kind", table_name="live_activity_tokens")
    op.drop_table("live_activity_tokens")
