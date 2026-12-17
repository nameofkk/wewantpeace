"""
업무용 팀 알림과 팀 공지 (요금제 개편 PRD H-4).

(1) 업무용 사용자의 관심 장소에 사건이 생기면, 그 사람의 팀 받는 사람(확인 링크를 누른 메일)과
    Slack·Teams 웹훅에도 같은 알림을 보낸다. 같은 사건은 업무용 사용자마다 한 번만 (Redis 키).
    팀 알림은 업무용 사용자 본인의 요약 설정·하루 상한·조용한 시간과 상관없이 바로 간다(팀이 쓰는 알림이라서).
(2) 팀 공지: POST /business/broadcast 의 글을 같은 받는 사람과 웹훅에 보낸다.

메일과 웹훅은 느릴 수 있어 worker 작업(worker.tasks.forward_team_alert)에서 부른다.
"""
from __future__ import annotations

import asyncio
import logging
import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.entitlements import limits_for
from backend.app.models.pricing import TeamWebhook, UserContact
from backend.app.models.user import User, UserPreference
from backend.app.services import pricing_mail
from backend.app.services.webhooks import build_payload, post_webhook

logger = logging.getLogger(__name__)

TEAM_FWD_KEY_PREFIX = "team:fwd:"
TEAM_FWD_TTL = 7 * 86400

def display_name(user: User) -> str:
    return (user.display_name or user.nickname or (user.email or "").split("@")[0] or "WeWantPeace user").strip()


async def _targets(db: AsyncSession, owner: User) -> tuple[list[UserContact], list[TeamWebhook]]:
    """확인된 팀 받는 사람과 웹훅. 요금제 한도를 넘는 몫(요금제가 내려간 경우)은 오래된 순서로 한도까지만."""
    lim = limits_for(owner.plan)
    contacts = (await db.execute(
        select(UserContact).where(UserContact.user_id == owner.id, UserContact.kind == "team",
                                  UserContact.status == "confirmed").order_by(UserContact.id)
    )).scalars().all()
    hooks = (await db.execute(
        select(TeamWebhook).where(TeamWebhook.user_id == owner.id).order_by(TeamWebhook.id)
    )).scalars().all()
    return list(contacts)[: lim.team_recipients], list(hooks)[: lim.team_webhooks]


async def _owner_lang(db: AsyncSession, user_id: uuid.UUID) -> str:
    lang = (await db.execute(select(UserPreference.language).where(UserPreference.user_id == user_id))).scalar()
    return pricing_mail.mail_lang(lang)


async def send_to_team(db: AsyncSession, owner: User, title: str, lines: list[str], link: Optional[str],
                       broadcast_message: Optional[str] = None) -> dict:
    """한 업무용 사용자의 팀 전체에 보낸다. 돌려주는 값: 메일·웹훅 성공 수."""
    if not limits_for(owner.plan).team_recipients and not limits_for(owner.plan).team_webhooks:
        return {"emails": 0, "webhooks": 0, "skipped": "plan"}
    contacts, hooks = await _targets(db, owner)
    lang = await _owner_lang(db, owner.id)
    name = display_name(owner)
    emails = 0
    for c in contacts:
        if broadcast_message is not None:
            ok = await asyncio.to_thread(pricing_mail.send_broadcast_mail, c.email, c.token, name, broadcast_message, lang)
        else:
            ok = await asyncio.to_thread(pricing_mail.send_team_alert_mail, c.email, c.token, name, title, lines, link, lang)
        emails += 1 if ok else 0
    sent_hooks = 0
    for h in hooks:
        if broadcast_message is not None:
            payload = build_payload(h.kind, pricing_mail.t(lang, "bc_subj", name=name), [broadcast_message], None)
        else:
            payload = build_payload(h.kind, title, lines, link)
        status = await asyncio.to_thread(post_webhook, h.url, payload)
        h.last_status = status
        sent_hooks += 1 if status == "ok" else 0
    await db.flush()
    return {"emails": emails, "webhooks": sent_hooks, "contacts": len(contacts), "hooks": len(hooks)}


async def forward_team_alert(db: AsyncSession, redis, owner_ids: list[str], cluster: dict) -> dict:
    """사건 1건을 업무용 사용자들의 팀에 보낸다. cluster: id, title, title_ko, country_code, verified."""
    from backend.app.core.mailer import SITE
    done = 0
    for oid in owner_ids:
        try:
            uid = uuid.UUID(str(oid))
        except ValueError:
            continue
        key = f"{TEAM_FWD_KEY_PREFIX}{cluster['id']}:{uid}"
        if redis is not None and not await redis.set(key, "1", ex=TEAM_FWD_TTL, nx=True):
            continue
        owner = await db.get(User, uid)
        if not owner or not limits_for(owner.plan).team_recipients:
            continue
        lang = await _owner_lang(db, uid)
        title = (cluster.get("title_ko") if lang == "ko" else None) or cluster.get("title") or ""
        lines = []
        if cluster.get("country_code"):
            lines.append(str(cluster["country_code"]))
        lines.append(pricing_mail.t(lang, "team_verified" if cluster.get("verified") else "team_unverified"))
        link = f"{SITE}/issues/{cluster['id']}?ref=team"
        try:
            await send_to_team(db, owner, title, lines, link)
            done += 1
        except Exception:
            logger.exception("팀 알림 실패: owner=%s cluster=%s", uid, cluster.get("id"))
    return {"owners": done}
