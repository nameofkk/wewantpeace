"""인앱 알림(notifications) 글자를 받는 사람·화면 언어에 맞추기.

예전에는 알림을 저장할 때 제목을 늘 한국어(title_ko)로, 본문 첫 줄을 "속보 알림 / Breaking alert"처럼
두 언어로 넣었다. 그래서 영어 화면에서도 알림함이 한국어로 보였다 (2026-12-18 사용자 지적).

- 저장할 때(worker save_in_app_notifications): 받는 사람 계정 언어로 제목·본문을 고른다.
- 읽을 때(GET /me/notifications?lang=xx): 이슈가 아직 있으면 그 이슈 제목을 화면 언어로 다시 고른다.
  계정 언어와 화면 언어가 달라도(쿠키로만 바꾼 경우 등) 화면 언어가 이긴다.
- 이슈가 다른 이슈에 합쳐지면(클러스터 병합) 알림도 합쳐진 이슈로 옮긴다(repoint_notifications).
  옮기지 않으면 빈 이슈가 지워질 때 알림의 cluster_id 가 비어(SET NULL) 화면이 공지로 잘못 보였다.

한국어·영어 밖의 언어는 저장된 기계 번역(content_translations)이 있으면 그것, 없으면 영어.
문구가 따로 없는 언어는 영어로 보낸다는 프로젝트 규칙(메일·푸시와 같음)을 따른다.
"""
from __future__ import annotations

import re
import uuid
from typing import Iterable, Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.content_translation import ContentTranslation
from backend.app.models.notification import Notification

# 이슈에 달린 알림 종류 ("spike" 는 v7 전 이름)
ALERT_TYPES = frozenset({"verified", "fast", "spike"})

_HANGUL = re.compile(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]")

_LABELS = {
    "ko": {"verified": "공식 확인된 이슈입니다", "fast": "속보 알림"},
    "en": {"verified": "Verified issue", "fast": "Breaking alert"},
}

# 이슈가 지워져(다른 이슈에 합쳐졌거나 오래돼 정리됨) 원래 제목을 다시 고를 수 없는데
# 저장된 제목이 화면 언어가 아닐 때. 어느 쪽인지 알 수 없으니 "합쳐졌다"고 단정하지 않는다
_GONE = {
    "ko": "이 알림의 이슈는 더 이상 볼 수 없습니다.",
    "en": "The story for this alert is no longer available.",
}


def _lang2(lang: Optional[str]) -> str:
    """한국어·영어 문구만 있는 곳에서 쓸 언어: ko 아니면 en."""
    return "ko" if lang == "ko" else "en"


def has_hangul(text: Optional[str]) -> bool:
    return bool(text and _HANGUL.search(text))


def alert_prefix(notif_type: str) -> str:
    return "⚠️ " if notif_type == "verified" else "🚨 "


def alert_label(notif_type: str, lang: Optional[str]) -> str:
    kind = "verified" if notif_type == "verified" else "fast"
    return _LABELS[_lang2(lang)][kind]


def gone_title(lang: Optional[str]) -> str:
    return _GONE[_lang2(lang)]


def pick_title(
    lang: Optional[str],
    title: Optional[str],
    title_ko: Optional[str],
    translated: Optional[str] = None,
) -> tuple[str, bool]:
    """(제목, 기계 번역 여부). ko → title_ko(없으면 title), en → title, 그 밖 → 번역(없으면 title)."""
    title = (title or "").strip()
    if lang == "ko":
        return (title_ko or "").strip() or title, False
    if lang and lang != "en" and translated and translated.strip():
        return translated.strip(), True
    return title, False


async def cluster_title_translations(
    db: AsyncSession, cluster_ids: Iterable[object], lang: Optional[str]
) -> dict[str, str]:
    """{이슈 id 문자열: 번역 제목}. ko·en 은 issue_clusters 에 이미 있으니 부르지 않는다."""
    if not lang or lang in ("ko", "en"):
        return {}
    ids = sorted({str(c) for c in cluster_ids if c})
    if not ids:
        return {}
    rows = (await db.execute(
        select(ContentTranslation.entity_id, ContentTranslation.text).where(
            ContentTranslation.entity_type == "cluster",
            ContentTranslation.field == "title",
            ContentTranslation.lang == lang,
            ContentTranslation.entity_id.in_(ids),
        )
    )).all()
    return {r.entity_id: r.text for r in rows}


async def repoint_notifications(db: AsyncSession, loser_id: object, winner_id: object) -> None:
    """합쳐져서 사라질 이슈(loser)에 달린 알림을 남는 이슈(winner)로 옮긴다."""
    if not loser_id or not winner_id or str(loser_id) == str(winner_id):
        return
    to_uuid = lambda v: v if isinstance(v, uuid.UUID) else uuid.UUID(str(v))  # noqa: E731
    await db.execute(
        update(Notification)
        .where(Notification.cluster_id == to_uuid(loser_id))
        .values(cluster_id=to_uuid(winner_id))
        .execution_options(synchronize_session=False)
    )
