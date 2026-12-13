"""지난 이야기 보관함 (12/13 전수 검토 S4·S5).

issue_clusters 는 마지막 기사 뒤 7일이 지나면 지워진다(backend/app/main.py _cleanup_stale_data).
그래서 요금제가 약속하는 "7일·30일·90일 지난 소식 보기"와, 순위 옆 선의 "그 나라 30일 범위"를
낼 데이터가 남지 않았다. 이 표는 묶음마다 한 줄씩, 화면에 필요한 요약만 90일 동안 남긴다.

- worker.tasks.archive_stories 가 15분마다 최근에 바뀐 묶음을 덮어쓴다(같은 id 면 값 갱신).
- worker.tasks.cleanup_old_data 가 마지막 기사 뒤 90일이 지난 줄을 지운다.
- 원래 묶음이 지워져도 이 줄은 남는다(외래 키 없음). 좌표는 원본 그대로 두고 내보낼 때 흐린다.
"""
from datetime import datetime, timezone
import uuid

from sqlalchemy import Boolean, Float, Index, Integer, JSON, SmallInteger, String, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base, StringArray

ARCHIVE_DAYS = 90


class StoryArchive(Base):
    __tablename__ = "story_archive"
    __table_args__ = (
        Index("ix_story_archive_last_event", "last_event_at"),
        Index("ix_story_archive_country_last", "country_code", "last_event_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)  # = issue_clusters.id
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    topic: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    title_ko: Mapped[str | None] = mapped_column(String, nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    severity: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    harm_level: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    independent_sources: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    event_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_tiers: Mapped[list[str]] = mapped_column(StringArray, nullable=False, default=list)
    # 보도한 매체 이름과 기사 주소 (최대 12개): [{"name": ..., "url": ...}]
    outlets: Mapped[list | None] = mapped_column(JSON, nullable=True)
    first_event_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    last_event_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    archived_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )
