"""검증 커뮤니티 제출물 (PRD 8장 "다음" 단계: 출처 링크 추가, 분류 틀림 신고, 기여 배지)

한 표에 두 종류를 담는다.
- kind="source"  : 이용자가 사건 묶음에 다른 매체 기사 링크를 보탠다
- kind="mistake" : 이용자가 사건 묶음의 분류·나라·장소·내용이 틀렸다고 신고한다

사람이 검토하기 전에는 아무것도 화면에 반영되지 않는다(status="pending").
사건 묶음은 7일 뒤 정리되므로 cluster_id 는 SET NULL 로 두고 제목·나라를 스냅샷으로 남긴다
(정정 기록 0065 와 같은 방식). 신고를 받아들여 실제로 고쳤다면 change_log_id 로 정정 기록과 잇는다.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String, Text, TIMESTAMP, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base

SUBMISSION_KINDS = ("source", "mistake")
SUBMISSION_STATUSES = ("pending", "accepted", "rejected")
MISTAKE_TYPES = ("wrong_topic", "wrong_country", "wrong_place", "wrong_facts", "duplicate", "other")


class CommunitySubmission(Base):
    __tablename__ = "community_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    cluster_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("issue_clusters.id", ondelete="SET NULL"), nullable=True,
    )
    # 묶음이 지워져도 내 기여 목록·검토 화면에 보여 줄 스냅샷
    cluster_title: Mapped[str | None] = mapped_column(String, nullable=True)
    country_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)  # source 는 필수, mistake 는 근거 링크(선택)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    mistake_type: Mapped[str | None] = mapped_column(String(24), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    review_note: Mapped[str | None] = mapped_column(String(300), nullable=True)  # 제출한 사람에게 보여 줄 한 줄
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    change_log_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("cluster_change_logs.id", ondelete="SET NULL"), nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint("kind IN ('source','mistake')", name="ck_community_submissions_kind"),
        CheckConstraint("status IN ('pending','accepted','rejected')", name="ck_community_submissions_status"),
        CheckConstraint(
            "mistake_type IS NULL OR mistake_type IN "
            "('wrong_topic','wrong_country','wrong_place','wrong_facts','duplicate','other')",
            name="ck_community_submissions_mistake_type",
        ),
        CheckConstraint("kind <> 'source' OR url IS NOT NULL", name="ck_community_submissions_source_url"),
        Index("ix_community_submissions_status_created", "status", "created_at"),
        Index("ix_community_submissions_cluster", "cluster_id"),
        Index("ix_community_submissions_user", "user_id"),
    )
