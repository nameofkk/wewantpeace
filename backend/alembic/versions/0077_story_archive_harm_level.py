"""story_archive 표 + 피해 단계(harm_level) 칸 + 확인됨 기준 3곳 한 번 맞추기

12/13 새 화면 vs 실제 기능 전수 검토(docs/design-gaps-1213.md, 서버 몫 S1·S4·S5·S10).

1. story_archive (S4·S5): issue_clusters 는 7일 뒤 지워져서 "30일·90일 지난 소식"과 "그 나라 30일 범위"를
   낼 데이터가 없었다. 묶음마다 한 줄씩 요약을 90일 남긴다. 자세한 설명은 backend/app/models/story_archive.py.
2. harm_level (S10): 화면의 4단계(다친 사람 없음 / 피해·부상 / 사망 확인 / 사망 10명 이상·나라 전체 비상)를
   AI 분류가 따로 매긴다. normalized_events·issue_clusters 에 칸만 추가(NULL 기본값, 표를 다시 쓰지 않음).
3. 확인됨 기준 (S1): 서버가 "확인됨"을 독립 매체 2곳에서도 주던 것을 3곳으로 바꿨다(services/verification.py).
   이미 "확인됨"인데 3곳이 안 되는 살아 있는 묶음은 여기서 한 번 확인 중으로 돌리고, 정정 기록에
   reason='rule_change' 로 한 줄씩 남긴다(공개 정정 목록에는 안 나온다. 기준이 바뀐 것이지 기사를 고친 게 아니라서).

번호 0077 은 코디네이터 배정. 0076(레이어 스레드)이 먼저 합쳐지면 down_revision 을 "0076" 으로 바꾼다.

Revision ID: 0077
Revises: 0075
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision = "0077"
down_revision = "0075"
branch_labels = None
depends_on = None


def _has_column(bind, table: str, column: str) -> bool:
    return any(c["name"] == column for c in inspect(bind).get_columns(table))


def upgrade() -> None:
    bind = op.get_bind()
    pg = bind.dialect.name == "postgresql"
    tiers_type = postgresql.ARRAY(sa.String()) if pg else sa.Text()

    if not inspect(bind).has_table("story_archive"):
        op.create_table(
            "story_archive",
            sa.Column("id", sa.Uuid(), primary_key=True),
            sa.Column("country_code", sa.String(4), nullable=True),
            sa.Column("topic", sa.String(32), nullable=False),
            sa.Column("title", sa.String(), nullable=False),
            sa.Column("title_ko", sa.String(), nullable=True),
            sa.Column("lat", sa.Float(), nullable=True),
            sa.Column("lon", sa.Float(), nullable=True),
            sa.Column("severity", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("harm_level", sa.SmallInteger(), nullable=True),
            sa.Column("confidence", sa.Float(), nullable=False, server_default="0"),
            sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("independent_sources", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("event_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("source_tiers", tiers_type, nullable=False,
                      server_default=sa.text("'{}'") if pg else sa.text("'[]'")),
            sa.Column("outlets", sa.JSON(), nullable=True),
            sa.Column("first_event_at", sa.TIMESTAMP(timezone=True), nullable=False),
            sa.Column("last_event_at", sa.TIMESTAMP(timezone=True), nullable=False),
            sa.Column("archived_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()") if pg else sa.text("CURRENT_TIMESTAMP")),
        )
        op.create_index("ix_story_archive_last_event", "story_archive", ["last_event_at"])
        op.create_index("ix_story_archive_country_last", "story_archive", ["country_code", "last_event_at"])

    for table in ("normalized_events", "issue_clusters"):
        if not _has_column(bind, table, "harm_level"):
            op.add_column(table, sa.Column("harm_level", sa.SmallInteger(), nullable=True))

    # 확인됨 기준 3곳: 살아 있는 묶음만 (지난 묶음은 곧 지워지고, 보관함은 새 기준으로 채워진다)
    op.execute(sa.text(
        """
        INSERT INTO cluster_change_logs
            (cluster_id, cluster_title, cluster_title_ko, country_code, field, old_value, new_value, reason, updated_by, created_at)
        SELECT id, title, title_ko, country_code, 'is_verified', 'verified', 'unverified', 'rule_change', 'system', CURRENT_TIMESTAMP
        FROM issue_clusters
        WHERE is_verified AND is_active AND independent_sources < 3
        """
    ))
    op.execute(sa.text(
        "UPDATE issue_clusters SET is_verified = false WHERE is_verified AND is_active AND independent_sources < 3"
    ))


def downgrade() -> None:
    bind = op.get_bind()
    for table in ("issue_clusters", "normalized_events"):
        if _has_column(bind, table, "harm_level"):
            op.drop_column(table, "harm_level")
    if inspect(bind).has_table("story_archive"):
        op.drop_index("ix_story_archive_country_last", table_name="story_archive")
        op.drop_index("ix_story_archive_last_event", table_name="story_archive")
        op.drop_table("story_archive")
    # 확인됨 되돌리기는 하지 않는다(새 기준이 맞는 값). rule_change 기록이 남아 있어 필요하면 찾을 수 있다.
