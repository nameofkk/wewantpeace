"""community_submissions — 검증 커뮤니티: 출처 링크 추가·오류 신고·사람 검토

새 표 하나만 만든다. 기존 표와 행은 건드리지 않는다.
- cluster_id 는 issue_clusters 에 ON DELETE SET NULL (7일 지난 묶음이 정리돼도 기여 기록은 남음)
- change_log_id 는 cluster_change_logs 에 ON DELETE SET NULL (신고로 고친 정정 기록과 연결)
주의: backend 컨테이너는 시작할 때 alembic upgrade head 를 돌리므로 main 에 들어가 배포되는 순간 운영 DB 에 반영된다.
번호 0068 은 이 작업 전용으로 배정됨. down_revision 은 합치는 시점의 마지막 번호로 맞출 것
(지금은 PR #22 의 0065 뒤. 0066·0067 이 먼저 들어가면 "0067" 로 바꾼다).

Revision ID: 0068
Revises: 0065
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision = "0068"
down_revision = "0065"

TABLE = "community_submissions"


def upgrade() -> None:
    if TABLE in inspect(op.get_bind()).get_table_names():
        return
    op.create_table(
        TABLE,
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("cluster_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("issue_clusters.id", ondelete="SET NULL"), nullable=True),
        sa.Column("cluster_title", sa.String(), nullable=True),
        sa.Column("country_code", sa.String(4), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("url", sa.String(1024), nullable=True),
        sa.Column("domain", sa.String(255), nullable=True),
        sa.Column("mistake_type", sa.String(24), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("review_note", sa.String(300), nullable=True),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("change_log_id", sa.Integer(), sa.ForeignKey("cluster_change_logs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("kind IN ('source','mistake')", name="ck_community_submissions_kind"),
        sa.CheckConstraint("status IN ('pending','accepted','rejected')", name="ck_community_submissions_status"),
        sa.CheckConstraint(
            "mistake_type IS NULL OR mistake_type IN "
            "('wrong_topic','wrong_country','wrong_place','wrong_facts','duplicate','other')",
            name="ck_community_submissions_mistake_type",
        ),
        sa.CheckConstraint("kind <> 'source' OR url IS NOT NULL", name="ck_community_submissions_source_url"),
    )
    op.create_index("ix_community_submissions_status_created", TABLE, ["status", "created_at"])
    op.create_index("ix_community_submissions_cluster", TABLE, ["cluster_id"])
    op.create_index("ix_community_submissions_user", TABLE, ["user_id"])


def downgrade() -> None:
    op.drop_table(TABLE)
