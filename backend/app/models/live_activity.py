"""iOS 다이내믹 아일랜드(라이브 액티비티) 푸시 토큰.

user_push_tokens 에 같이 넣지 않는 이유: 기존 푸시는 '사용자당 가장 최근 토큰 하나'만 골라 보내는데,
라이브 액티비티 토큰이 섞이면 그 하나로 뽑혀 일반 알림이 끊긴다.

kind
- start  : iOS 17.2+ 'push-to-start' 토큰. 앱이 꺼져 있어도 서버가 아일랜드를 새로 띄울 수 있다. 기기(앱 설치)마다 하나.
- update : 이미 떠 있는 라이브 액티비티 하나에 딸린 토큰. 그 활동이 끝나면 쓸 수 없다(APNs 410).
"""
from datetime import datetime, timezone
import uuid

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class LiveActivityToken(Base):
    __tablename__ = "live_activity_tokens"
    __table_args__ = (
        Index("ix_live_activity_tokens_user_kind", "user_id", "kind", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    kind: Mapped[str] = mapped_column(String(8), nullable=False)  # start | update
    token: Mapped[str] = mapped_column(String(400), nullable=False, unique=True)
    activity_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lang: Mapped[str] = mapped_column(String(4), nullable=False, default="en")
    sandbox: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # active | replaced(같은 종류 새 토큰이 옴) | ended(앱이 끝냈다고 알림) | expired(APNs 가 거절)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    last_push_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
