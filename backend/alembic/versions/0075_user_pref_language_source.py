"""user_preferences.language_source: 언어를 누가 정했나 ("chosen" 직접 선택 / "device" 기기 언어 자동)

메일·푸시는 user_preferences.language 를 따른다. 첫 로그인 때 기기·브라우저 언어(10개 언어 중, 없으면 en)를
"device" 로 저장하고, 사용자가 설정에서 고르면 "chosen" 으로 바꾼다. "device" 저장은 "chosen" 을 덮지 않는다.
기존 행은 NULL (예전 값, 출처 모름).

Revision ID: 0075
Revises: 0074
"""
import sqlalchemy as sa
from alembic import op

revision = "0075"
down_revision = "0074"


def upgrade() -> None:
    op.add_column("user_preferences", sa.Column("language_source", sa.String(8), nullable=True))


def downgrade() -> None:
    op.drop_column("user_preferences", "language_source")
