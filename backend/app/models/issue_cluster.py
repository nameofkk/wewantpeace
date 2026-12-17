from datetime import datetime, timezone
from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, SmallInteger, String, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column
import uuid
from backend.app.core.database import Base, StringArray


class IssueCluster(Base):
    __tablename__ = "issue_clusters"
    __table_args__ = (
        Index("ix_clusters_country_severity", "country_code", "severity"),
        Index("ix_clusters_topic_last_event", "topic", "last_event_at"),
        Index("ix_clusters_country_last_event", "country_code", "last_event_at"),
        Index("ix_cluster_active_kscore", "is_active", "kscore"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    cluster_key: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    geohash5: Mapped[str] = mapped_column(String(8), nullable=False)
    topic: Mapped[str] = mapped_column(String(32), nullable=False)
    sub_topic: Mapped[str] = mapped_column(String(32), nullable=False, server_default="general")
    entity_anchor: Mapped[str | None] = mapped_column(String(256), nullable=True)
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    title_ko: Mapped[str | None] = mapped_column(String, nullable=True)
    event_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    severity: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, index=True)
    # 피해 단계 1~4 (화면 정의: 1 다친 사람·피해 없음, 2 피해·차질·부상, 3 사망 확인, 4 사망 10명 이상 또는 나라 전체 비상).
    # AI 가 기사마다 매긴 값 중 가장 높은 것. 예전 묶음은 NULL 이라 그때는 severity 로 어림한다(services/severity_level.py).
    harm_level: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    kscore: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, index=True)
    is_spike: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    spike_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    source_tiers: Mapped[list[str]] = mapped_column(StringArray, nullable=False, default=list)
    independent_sources: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    first_event_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    last_event_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    window_start: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    window_end: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, index=True)
    is_flagged: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    signal_corroboration_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    signal_types: Mapped[list[str]] = mapped_column(StringArray, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


class ClusterEvent(Base):
    __tablename__ = "cluster_events"

    cluster_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("issue_clusters.id", ondelete="CASCADE"),
        primary_key=True,
    )
    event_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("normalized_events.id", ondelete="CASCADE"),
        primary_key=True,
    )
