"""user_preferences.daily_edition_at — 매일판 메일 받기를 켠 시각

매일판(daily edition)은 Pro 이상 기능이고, 매일 오는 메일이라 본인이 켠 사람에게만 보낸다
(마케팅 동의만으로 매일 보내면 스팸 신고가 늘어난다). 비어 있으면(NULL) 안 받음.
칸 하나 추가뿐이라 기존 행은 건드리지 않고, 잠금도 짧다 (NULL 기본값 칸 추가는 표를 다시 쓰지 않는다).

주의
- backend 컨테이너는 시작할 때 alembic upgrade head 를 돌리므로, main 에 들어가 배포되는 순간 운영 DB 에 반영된다.
- 번호 0069 는 코디네이터가 이 작업에 배정한 번호다. down_revision 은 합치는 시점에 main 의 마지막 번호로
  맞춰야 한다 (지금은 PR #22 의 0065 를 가리킨다. 0066~0068 이 먼저 들어가면 그 마지막 것으로 바꾼다).

Revision ID: 0069
Revises: 0065
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0069"
down_revision = "0065"

TABLE = "user_preferences"
COLUMN = "daily_edition_at"


def _has_column(bind) -> bool:
    return any(c["name"] == COLUMN for c in inspect(bind).get_columns(TABLE))


def upgrade() -> None:
    if not _has_column(op.get_bind()):
        op.add_column(TABLE, sa.Column(COLUMN, sa.TIMESTAMP(timezone=True), nullable=True))


def downgrade() -> None:
    if _has_column(op.get_bind()):
        op.drop_column(TABLE, COLUMN)
