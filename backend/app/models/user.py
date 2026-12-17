from datetime import datetime, time, timezone
from sqlalchemy import (
    Boolean, CheckConstraint, Date, Float, ForeignKey, Index, Integer, JSON, SmallInteger,
    String, TIMESTAMP, Text, Time, UniqueConstraint, Uuid
)
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column
import uuid
from backend.app.core.database import Base, StringArray


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    firebase_uid: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    email: Mapped[str | None] = mapped_column(String(256), nullable=True)
    plan: Mapped[str] = mapped_column(String(16), nullable=False, default="free")

    # 프로필
    nickname: Mapped[str | None] = mapped_column(String(30), nullable=True, unique=True)
    display_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    bio: Mapped[str | None] = mapped_column(String(200), nullable=True)
    profile_image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    birth_year: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    home_country: Mapped[str] = mapped_column(String(4), nullable=False, server_default="")

    # 계정 상태 및 권한
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    role: Mapped[str] = mapped_column(String(16), nullable=False, default="user")

    # 약관 동의
    agreed_terms_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    agreed_privacy_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    marketing_agreed_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)

    # 레퍼럴
    referral_code: Mapped[str | None] = mapped_column(String(12), nullable=True, unique=True)
    referred_by_code: Mapped[str | None] = mapped_column(String(12), nullable=True)
    referral_pro_expires_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)

    # 어드민 수동 플랜 설정 (expire_subscriptions 크론에서 다운그레이드 방지)
    admin_plan_override: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false", default=False)

    # 정지
    suspended_until: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    suspend_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    last_active: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint("plan IN ('free','pro','pro_plus','business')", name="ck_users_plan"),
        CheckConstraint("status IN ('active','suspended','deleted')", name="ck_users_status"),
        CheckConstraint("role IN ('user','moderator','admin')", name="ck_users_role"),
    )

    def is_admin(self) -> bool:
        return self.role == "admin"

    def is_moderator(self) -> bool:
        return self.role in ("moderator", "admin")

    def is_active(self) -> bool:
        return self.status == "active"


class UserArea(Base):
    __tablename__ = "user_areas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    area_type: Mapped[str] = mapped_column(String(16), nullable=False, default="country")
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    geojson: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    label: Mapped[str | None] = mapped_column(String(128), nullable=True)
    notify_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notify_fast: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true", default=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    # 0078 요금제 개편: 도시+반경 장소, 여행 날짜, 일정(ICS)에서 만든 장소, 여행 카드 공유
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    radius_km: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    geonameid: Mapped[int | None] = mapped_column(Integer, nullable=True)
    starts_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    ends_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    source: Mapped[str] = mapped_column(String(8), nullable=False, server_default="manual", default="manual")
    feed_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("calendar_feeds.id", ondelete="CASCADE"), nullable=True
    )
    share_slug: Mapped[str | None] = mapped_column(String(12), nullable=True, unique=True)
    share_show_dates: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false", default=False)

    __table_args__ = (
        CheckConstraint(
            "area_type IN ('country','polygon','radius')", name="ck_user_areas_type"
        ),
        CheckConstraint("source IN ('manual','ics')", name="ck_user_areas_source"),
        Index("ix_user_areas_type_active", "area_type", "is_active"),
    )


class UserPushToken(Base):
    __tablename__ = "user_push_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    fcm_token: Mapped[str] = mapped_column(String(512), nullable=False)
    platform: Mapped[str] = mapped_column(String(16), nullable=False, default="web")
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    last_used: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    last_seen_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint("user_id", "fcm_token", name="uq_user_push_tokens"),
    )


class UserPreference(Base):
    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    # 10개 언어(backend/app/core/languages.py) 중 하나. 모르면 영어 (첫 로그인 때 화면이 기기 언어로 바꿔 저장).
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    # language 를 누가 정했나: "chosen" = 사용자가 직접 고름, "device" = 첫 로그인 때 기기 언어로 채움, None = 예전 값.
    # "device" 저장은 "chosen" 을 덮지 않는다 (/me/preferences PATCH).
    language_source: Mapped[str | None] = mapped_column(String(8), nullable=True)
    min_severity: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=35)
    topics: Mapped[list[str]] = mapped_column(
        StringArray,
        nullable=False,
        default=lambda: ["conflict", "terror", "coup", "sanctions", "cyber", "protest"],
    )
    quiet_hours_start: Mapped[time | None] = mapped_column(Time, nullable=True)
    quiet_hours_end: Mapped[time | None] = mapped_column(Time, nullable=True)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="Asia/Seoul")
    min_kscore: Mapped[float] = mapped_column(nullable=False, default=4.0)
    intent: Mapped[str] = mapped_column(String(16), nullable=False, default="general")
    home_country: Mapped[str] = mapped_column(String(4), nullable=False, server_default="")
    notify_engagement: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true", default=True)
    # 매일판 메일(Pro 이상) 받기를 켠 시각. None = 안 받음. 플랜이 free 로 내려가면 이 값은 두고 발송만 멈춘다 (0069)
    daily_edition_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    # 0078 요금제 개편: 알림 빈도(바로·하루 요약·주간 요약), 업무용 관심 업종
    alert_frequency: Mapped[str] = mapped_column(String(8), nullable=False, server_default="instant", default="instant")
    sectors: Mapped[list | None] = mapped_column(JSON, nullable=True)
