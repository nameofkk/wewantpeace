"""약관에 'AI 학습에 쓰지 말 것'이 있는 출처(RFE/RL: 라디오 파르다, Current Time, Radio Svoboda 등)의
글을 무료 AI 로 보내지 않게 하는 판단.

왜: Gemini API 무료 등급 약관은 보낸 내용과 응답을 제품 제공·개선·개발에 쓴다고 적고 있다
(유료 등급은 쓰지 않음). RFE/RL 은 자기 콘텐츠를 AI 학습에 쓰지 못하게 한다.

규칙
- 출처 판단: backend/app/services/source_terms.py 의 ai_training_allowed=False 출처.
  기사 주소(raw_metadata["link"])와 피드 주소를 같이 본다.
- 이런 글은 분류·번역·이슈 제목·이슈 묶기·SNS/메일 요약에서 Groq, Gemini, OpenAI, 비공식 구글 번역(gtx)을
  쓰지 않고 Claude(유료 API)만 쓴다. 제공자 제한은 worker/ai_config.py 의 paid_ai_only().
- Claude 를 못 쓰면(키 없음, 한도) AI 를 부르지 않는다. 분류는 키워드 규칙, 번역은 원문 그대로 둔다.
"""
from __future__ import annotations

from backend.app.services.source_terms import ai_training_banned


def is_restricted(meta: dict | None, feed_url: str | None = None) -> bool:
    """RawEvent.raw_metadata 와 채널 피드 주소로 판단."""
    link = meta.get("link") if isinstance(meta, dict) else None
    return ai_training_banned(link, feed_url)


async def restricted_raw_ids(db, raw_ids) -> set:
    """raw_event id 목록 중 제한 출처 글의 id 집합 (이미 저장된 이벤트를 다시 처리하는 작업용)."""
    ids = list({r for r in raw_ids if r})
    if not ids:
        return set()
    from sqlalchemy import select
    from backend.app.models.raw_event import RawEvent
    from backend.app.models.source_channel import SourceChannel

    rows = await db.execute(
        select(RawEvent.id, RawEvent.raw_metadata, SourceChannel.feed_url)
        .outerjoin(SourceChannel, SourceChannel.id == RawEvent.source_channel_id)
        .where(RawEvent.id.in_(ids))
    )
    return {rid for rid, meta, feed_url in rows.all() if is_restricted(meta, feed_url)}
