"""정정/업데이트 로그 모델. T15"""
from datetime import datetime, timezone
from sqlalchemy import ForeignKey, Integer, String, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column
import uuid
from backend.app.core.database import Base


class ClusterChangeLog(Base):
    __tablename__ = "cluster_change_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cluster_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("issue_clusters.id", ondelete="SET NULL"),
        nullable=True,  # 0065: 묶음이 정리돼도 정정 기록은 남는다
        index=True,
    )
    # 0065: 묶음이 지워진 뒤에도 공개 목록에 보여 줄 스냅샷 (기록할 때의 고친 뒤 값)
    cluster_title: Mapped[str | None] = mapped_column(String, nullable=True)
    cluster_title_ko: Mapped[str | None] = mapped_column(String, nullable=True)
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    field: Mapped[str] = mapped_column(String(32), nullable=False)  # "title" | "severity" | "title_ko" | "topic"
    old_value: Mapped[str | None] = mapped_column(String, nullable=True)
    new_value: Mapped[str | None] = mapped_column(String, nullable=True)
    reason: Mapped[str] = mapped_column(String(256), nullable=False, default="system")  # "admin_edit" | "reprocess" | "system"
    updated_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")  # "admin" | "system"
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
