"""교전 이벤트 한 건 (2026-12).

지도·지구본의 전쟁 연출(교전 원, 미사일 아크, 시간 순서 타임라인)이 읽는 표.
뉴스 이슈(issue_clusters)와 따로 두는 이유: 이슈는 "기사 묶음"이고, 이건 "어디서 언제 무엇이" 한 점이다.

출처별 성격
- ucdp  : 사람이 검토한 분쟁 사건 (좌표·사망자 추정치 있음). is_estimated=False
- gdelt : 기사 자동 분류(CAMEO 19·20). 잡음이 많아 여러 매체가 같은 곳을 보도한 경우만 넣고
          is_estimated=True 로 화면에 '추정'을 붙인다.
origin_* 는 미사일·드론 발사 지점. 기사에서 확인되지 않으면 비워 두고, 추정했으면 origin_estimated=True.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, SmallInteger, String, TIMESTAMP, UniqueConstraint, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class ConflictEvent(Base):
    __tablename__ = "conflict_events"
    __table_args__ = (
        UniqueConstraint("source", "external_id", name="uq_conflict_events_source_ext"),
        Index("ix_conflict_events_occurred", "occurred_at"),
        Index("ix_conflict_events_country_occurred", "country_code", "occurred_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[str] = mapped_column(String(16), nullable=False)          # ucdp | gdelt
    external_id: Mapped[str] = mapped_column(String(128), nullable=False)
    event_type: Mapped[str] = mapped_column(String(24), nullable=False)      # battle | air_strike | shelling | bombing | unconventional | violence_civilians
    occurred_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    place_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    geo_precision: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)  # 1 정확·도시, 2 주·도, 3 나라
    origin_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    origin_lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    origin_estimated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    actor1: Mapped[str | None] = mapped_column(String(256), nullable=True)
    actor2: Mapped[str | None] = mapped_column(String(256), nullable=True)
    fatalities: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)  # 서로 다른 매체 수
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    is_estimated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    cluster_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("issue_clusters.id", ondelete="SET NULL"), nullable=True,
    )
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    raw: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )
