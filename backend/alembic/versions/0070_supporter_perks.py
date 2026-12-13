"""supporter_perks — Pro+ 후원 혜택: 후원자 명단(옵트인), 월간 운영 노트, 새 기능 먼저 보기

새 표 3개만 만든다. 기존 표(users·subscriptions 등)는 바꾸지 않는다.

마이그레이션 줄: 0064(#17) → 0065(#22) → 0068(#27) → 0069(#29) → 0070(이 파일).
그래서 0069 뒤에 붙는다. 0069 가 먼저 main 에 들어가야 한다.

Revision ID: 0070
Revises: 0069
"""
import sqlalchemy as sa
from alembic import op

revision = "0070"
down_revision = "0069"


def upgrade() -> None:
    op.create_table(
        "supporter_profiles",
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("listed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("display_name", sa.String(40), nullable=True),
        sa.Column("message", sa.String(140), nullable=True),
        sa.Column("hidden_by_admin", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("opted_in_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index(
        "ix_supporter_profiles_listed", "supporter_profiles", ["opted_in_at"],
        postgresql_where=sa.text("listed AND NOT hidden_by_admin"),
    )

    op.create_table(
        "operator_notes",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("month_key", sa.String(7), nullable=False),
        sa.Column("title_ko", sa.String(200), nullable=False),
        sa.Column("title_en", sa.String(200), nullable=False),
        sa.Column("body_ko", sa.Text(), nullable=False),
        sa.Column("body_en", sa.Text(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False, server_default="draft"),
        sa.Column("published_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("author_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("status IN ('draft','published')", name="ck_operator_notes_status"),
    )
    op.create_index("ix_operator_notes_published", "operator_notes", ["status", "published_at"])

    op.create_table(
        "early_access_features",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("key", sa.String(64), nullable=False, unique=True),
        sa.Column("name_ko", sa.String(120), nullable=False),
        sa.Column("name_en", sa.String(120), nullable=False),
        sa.Column("description_ko", sa.Text(), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column("link", sa.String(300), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="hidden"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("status IN ('hidden','preview','released')", name="ck_early_access_status"),
    )


def downgrade() -> None:
    op.drop_table("early_access_features")
    op.drop_index("ix_operator_notes_published", table_name="operator_notes")
    op.drop_table("operator_notes")
    op.drop_index("ix_supporter_profiles_listed", table_name="supporter_profiles")
    op.drop_table("supporter_profiles")
