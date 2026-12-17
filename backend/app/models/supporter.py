"""Pro+ 후원 혜택 (2026-12-12, PRD "Pro+ 후원 혜택")

- SupporterProfile: 후원자 명단에 이름을 올릴지(본인 동의, 기본은 안 올림)와 보여 줄 이름·한마디
- OperatorNote: 운영자가 매달 쓰는 운영 노트 (제목은 누구나, 본문은 Pro+)
- EarlyAccessFeature: Pro+ 에게 먼저 열어 주는 새 기능 목록

요금(Pro+ 월 9.99·연 89.99·평생 199.99달러)은 그대로다. 결제 표는 건드리지 않는다.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, Text, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class SupporterProfile(Base):
    __tablename__ = "supporter_profiles"

    # 회원이 지워지면 같이 지운다(탈퇴 시 명단에서도 사라짐)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    # 본인이 "명단에 올리기"를 켰을 때만 True. 기본 False(옵트인)
    listed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    # 명단에 보일 이름. 비우면 '익명 후원자'로 보인다. 이메일·닉네임은 절대 대신 쓰지 않는다
    display_name: Mapped[str | None] = mapped_column(String(40), nullable=True)
    message: Mapped[str | None] = mapped_column(String(140), nullable=True)
    # 관리자가 부적절한 이름·문구를 가린 경우
    hidden_by_admin: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    opted_in_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)


class OperatorNote(Base):
    __tablename__ = "operator_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    month_key: Mapped[str] = mapped_column(String(7), nullable=False)  # 'YYYY-MM'
    title_ko: Mapped[str] = mapped_column(String(200), nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    body_ko: Mapped[str] = mapped_column(Text, nullable=False)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="draft", server_default="draft")
    published_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)

    __table_args__ = (
        CheckConstraint("status IN ('draft','published')", name="ck_operator_notes_status"),
    )


class EarlyAccessFeature(Base):
    __tablename__ = "early_access_features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 화면이 기능을 켜고 끌 때 쓰는 이름 (예: 'globe_time_machine')
    key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    name_ko: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    description_ko: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    link: Mapped[str | None] = mapped_column(String(300), nullable=True)
    # preview: Pro+ 만 먼저 봄 / released: 모두에게 열림(목록에서 빠짐) / hidden: 준비 중
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="hidden", server_default="hidden")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=_now)

    __table_args__ = (
        CheckConstraint("status IN ('hidden','preview','released')", name="ck_early_access_status"),
    )
