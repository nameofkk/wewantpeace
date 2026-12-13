"""iOS 다이내믹 아일랜드(라이브 액티비티) 푸시.

지구 어딘가에서 확인된(독립 매체 3곳 이상) 새 변화가 생기면, 아이폰 다이내믹 아일랜드와 잠금 화면에
그 소식을 띄운다. 누르면 앱의 이슈 상세 화면으로 간다.

누구에게 보내나 (5분마다, worker.tasks.push_live_activities)
- 앱에서 다이내믹 아일랜드를 켜 두고 토큰을 맡긴 사용자(live_activity_tokens)
- 팔로우한 나라의 확인된 변화만 (화면 약속: "When a country you follow changes", 12/13)
- 한 사람에게 하루 8건까지, 같은 소식은 한 번만
- 같은 소식을 푸시로 이미 받은 사람에게는 띄우지 않는다. 아일랜드로 띄운 소식은 푸시에서 뺀다
  (Apple 지침: "don't use push notifications alongside Live Activities for the same updates")
- 아일랜드를 펼치며 알리는 것은 새로 띄울 때와 경계(3)·심각(4) 단계일 때만
  (Apple 지침: "Alert people only for essential updates that require their attention")

어떻게 보내나
- 이미 떠 있는 아일랜드가 있으면(update 토큰, 8시간 안) 그 내용을 새 소식으로 바꾼다.
- 없으면 push-to-start 토큰(iOS 17.2+)으로 새로 띄운다. 새로 띄울 때는 알림 문구가 꼭 있어야 한다.
- APNs 가 토큰을 거절하면(410·BadDeviceToken) 그 토큰을 끈다.

켜는 법: 환경 변수 LIVE_ACTIVITY_ENABLED=true, APNS_TEAM_ID, APNS_KEY_ID, APNS_KEY_P8.
하나라도 없으면 아무것도 보내지 않는다(배포해도 안전).

앱 쪽 짝: mobile/targets/widget/IssueAlertAttributes.swift (필드 이름이 아래 content_state 와 같아야 한다)
"""
from __future__ import annotations

import base64
import json
import logging
import time
import uuid as _uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

ATTRIBUTES_TYPE = "IssueAlertAttributes"   # Swift 구조체 이름과 같아야 한다
SITE_URL = "https://www.wewantpeace.live"
NEW_WINDOW_MIN = 20       # 이 시간 안에 새 보도가 붙은 확인된 변화만 후보
MAX_PER_RUN = 5           # 한 번에 다루는 소식 수
DAILY_CAP = 8             # 한 사람에게 하루 최대
UPDATE_TOKEN_TTL_H = 8    # 라이브 액티비티는 iOS 가 8시간 뒤 끝낸다
STALE_AFTER_H = 3         # 이 뒤로는 화면에 '오래된 소식'으로 보인다
ALERT_MIN_LEVEL = 3       # 떠 있는 아일랜드를 바꿀 때 펼쳐서 알리는 단계(경계 이상)
TITLE_MAX = 90


@dataclass
class ApnsConfig:
    team_id: str
    key_id: str
    key_pem: str
    topic: str

    @classmethod
    def from_settings(cls) -> Optional["ApnsConfig"]:
        from backend.app.core.config import settings

        if not settings.live_activity_enabled:
            return None
        if not (settings.apns_team_id and settings.apns_key_id and settings.apns_key_p8):
            logger.warning("라이브 액티비티: LIVE_ACTIVITY_ENABLED 인데 APNS_* 값이 비어 있어 보내지 않음")
            return None
        return cls(
            team_id=settings.apns_team_id.strip(),
            key_id=settings.apns_key_id.strip(),
            key_pem=_pem(settings.apns_key_p8),
            topic=f"{settings.apple_bundle_id}.push-type.liveactivity",
        )


def _pem(raw: str) -> str:
    """.p8 내용 그대로든 base64 로 한 번 감싼 것이든 PEM 으로."""
    raw = raw.strip()
    if "BEGIN PRIVATE KEY" in raw:
        return raw.replace("\\n", "\n")
    return base64.b64decode(raw).decode()


class ApnsClient:
    """APNs HTTP/2 클라이언트. JWT 는 50분마다 새로 만든다(APNs 는 20~60분 사이만 받는다)."""

    HOSTS = {False: "https://api.push.apple.com", True: "https://api.sandbox.push.apple.com"}

    def __init__(self, cfg: ApnsConfig, http=None):
        self.cfg = cfg
        self._jwt: Optional[str] = None
        self._jwt_at = 0.0
        self._http = http

    def _token(self) -> str:
        import jwt  # PyJWT

        if not self._jwt or time.time() - self._jwt_at > 50 * 60:
            self._jwt_at = time.time()
            self._jwt = jwt.encode(
                {"iss": self.cfg.team_id, "iat": int(self._jwt_at)},
                self.cfg.key_pem,
                algorithm="ES256",
                headers={"kid": self.cfg.key_id},
            )
        return self._jwt

    async def send(self, device_token: str, payload: dict, *, sandbox: bool, priority: int) -> tuple[int, str]:
        """(HTTP 상태, 거절 이유). 200 이 성공."""
        import httpx

        if self._http is None:
            self._http = httpx.AsyncClient(http2=True, timeout=10)
        try:
            r = await self._http.post(
                f"{self.HOSTS[sandbox]}/3/device/{device_token}",
                content=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode(),
                headers={
                    "authorization": f"bearer {self._token()}",
                    "apns-push-type": "liveactivity",
                    "apns-topic": self.cfg.topic,
                    "apns-priority": str(priority),
                    "apns-expiration": str(int(time.time()) + 3600),
                },
            )
        except Exception as e:  # 네트워크 오류는 다음 회차에 다시
            logger.warning("APNs 전송 실패: %s", e)
            return 0, "network"
        reason = ""
        if r.status_code != 200:
            try:
                reason = r.json().get("reason", "")
            except Exception:
                reason = r.text[:80]
        return r.status_code, reason

    async def close(self):
        if self._http is not None:
            await self._http.aclose()


# ── 내용 만들기 ──────────────────────────────────────────────────────────────


def _clean(title: str) -> str:
    from backend.app.routers.widget import clean_title

    return clean_title(title)[:TITLE_MAX]


def content_state(cluster, lang: str, followed: bool) -> dict:
    """Swift IssueAlertAttributes.ContentState 와 같은 모양. 날짜는 유닉스 초(Double)."""
    from backend.app.services.severity_level import level_of

    title = cluster.title_ko if (lang == "ko" and cluster.title_ko) else cluster.title
    last = cluster.last_event_at if cluster.last_event_at.tzinfo else cluster.last_event_at.replace(tzinfo=timezone.utc)
    return {
        "issueId": str(cluster.id),
        "country": cluster.country_code or "",
        "title": _clean(title),
        "level": level_of(cluster),
        "verified": bool(cluster.is_verified),
        "sources": max(cluster.independent_sources or 0, 1),
        "url": f"{SITE_URL}/issues/{cluster.id}",
        "eventAt": round(last.timestamp(), 3),
        "followed": followed,
    }


def alert_text(state: dict, lang: str) -> dict:
    """잠금 화면 알림 문구. 겁주는 말·느낌표 없이, 단계와 확인한 매체 수만."""
    from backend.app.services.severity_level import level_word

    word = level_word(state["level"], lang)
    if lang == "ko":
        sub = f"{word} · 매체 {state['sources']}곳 확인"
    else:
        sub = f"{word} · Verified by {state['sources']} outlets"
    return {"title": sub, "body": state["title"]}


def build_payload(event: str, state: dict, lang: str, *, now: float, with_alert: bool) -> dict:
    aps: dict = {
        "timestamp": int(now),
        "event": event,
        "content-state": state,
        "stale-date": int(now + STALE_AFTER_H * 3600),
        "relevance-score": state["level"] * 25,
    }
    if event == "start":
        aps["attributes-type"] = ATTRIBUTES_TYPE
        aps["attributes"] = {"scope": "earth"}
        with_alert = True  # push-to-start 는 알림 문구가 있어야 뜬다
    if with_alert:
        aps["alert"] = alert_text(state, lang)
        aps["sound"] = "default" if state["level"] >= 4 else ""
        if not aps["sound"]:
            del aps["sound"]
    return {"aps": aps}


# ── 고르고 보내기 ────────────────────────────────────────────────────────────


async def _candidates(db: AsyncSession, redis, now: datetime) -> list:
    from backend.app.models.issue_cluster import IssueCluster
    from backend.app.routers.widget import _public

    rows = (await db.execute(
        select(IssueCluster)
        .where(*_public(now), IssueCluster.is_verified == True,  # noqa: E712
               IssueCluster.country_code.isnot(None),
               IssueCluster.last_event_at >= now - timedelta(minutes=NEW_WINDOW_MIN))
        .order_by(IssueCluster.severity.desc(), IssueCluster.independent_sources.desc())
        .limit(30)
    )).scalars().all()
    out = []
    for c in rows:
        if await redis.exists(f"la:done:{c.id}"):
            continue
        out.append(c)
        if len(out) >= MAX_PER_RUN:
            break
    return out


async def push_live_activities(db: AsyncSession, redis, client: Optional[ApnsClient] = None,
                               now: Optional[datetime] = None) -> dict:
    from backend.app.models.live_activity import LiveActivityToken
    from backend.app.models.user import UserArea
    from backend.app.services.severity_level import level_of

    own_client = client is None
    if client is None:
        cfg = ApnsConfig.from_settings()
        if cfg is None:
            return {"status": "disabled"}
        client = ApnsClient(cfg)

    now = now or datetime.now(timezone.utc)
    try:
        cands = await _candidates(db, redis, now)
        if not cands:
            return {"status": "ok", "candidates": 0, "sent": 0}

        toks = (await db.execute(
            select(LiveActivityToken).where(LiveActivityToken.status == "active")
        )).scalars().all()
        def _aw(dt: datetime) -> datetime:
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

        start: dict[_uuid.UUID, LiveActivityToken] = {}
        upd: dict[_uuid.UUID, LiveActivityToken] = {}
        fresh = now - timedelta(hours=UPDATE_TOKEN_TTL_H)
        for t in toks:  # 사용자마다 종류별로 가장 최근 토큰 하나
            pool = start if t.kind == "start" else upd if t.kind == "update" else None
            if pool is None or (pool is upd and _aw(t.last_seen_at) < fresh):
                continue
            if t.user_id not in pool or _aw(t.last_seen_at) > _aw(pool[t.user_id].last_seen_at):
                pool[t.user_id] = t
        users = set(start) | set(upd)
        if not users:
            return {"status": "ok", "candidates": len(cands), "sent": 0, "users": 0}

        follows: dict[_uuid.UUID, set[str]] = {}
        for uid, cc in (await db.execute(
            select(UserArea.user_id, UserArea.country_code)
            .where(UserArea.user_id.in_(users), UserArea.is_active == True,  # noqa: E712
                   UserArea.area_type == "country", UserArea.country_code.isnot(None))
        )).all():
            follows.setdefault(uid, set()).add(cc)

        day = now.strftime("%Y%m%d")
        sent = expired = 0
        ts = now.timestamp()
        for c in cands:
            lvl = level_of(c)
            for uid in users:
                followed = c.country_code in follows.get(uid, set())
                if not followed:
                    continue
                dedup = f"la:u:{uid}:{c.id}"
                if await redis.exists(dedup):
                    continue
                if await redis.exists(f"push:u:{uid}:{c.id}"):
                    continue  # 푸시로 이미 받았다
                cnt_key = f"la:cnt:{uid}:{day}"
                if int(await redis.get(cnt_key) or 0) >= DAILY_CAP:
                    continue

                ok = False
                for tok, event in ((upd.get(uid), "update"), (start.get(uid), "start")):
                    if tok is None:
                        continue
                    state = content_state(c, tok.lang, followed)
                    # 새로 띄울 때(알림 문구가 꼭 있어야 함)와 경계·심각 단계일 때만 펼쳐서 알린다
                    payload = build_payload(event, state, tok.lang, now=ts,
                                            with_alert=(event == "start" or lvl >= ALERT_MIN_LEVEL))
                    status, reason = await client.send(tok.token, payload, sandbox=tok.sandbox,
                                                       priority=10 if event == "start" or followed else 5)
                    if status == 200:
                        tok.last_push_at = now
                        ok = True
                        break
                    if status == 410 or reason in ("BadDeviceToken", "Unregistered", "ExpiredToken"):
                        tok.status = "expired"
                        expired += 1
                        if event == "update":
                            upd.pop(uid, None)
                        continue  # update 토큰이 죽었으면 start 로 새로 띄운다
                    logger.info("APNs 거절 %s %s (user=%s)", status, reason, uid)
                    break
                if ok:
                    sent += 1
                    await redis.setex(dedup, 48 * 3600, "1")
                    await redis.incr(cnt_key)
                    await redis.expire(cnt_key, 2 * 86400)
            await redis.setex(f"la:done:{c.id}", 48 * 3600, "1")
        await db.flush()
        logger.info("라이브 액티비티: 후보 %d, 보냄 %d, 끈 토큰 %d", len(cands), sent, expired)
        return {"status": "ok", "candidates": len(cands), "sent": sent, "expired": expired, "users": len(users)}
    finally:
        if own_client:
            await client.close()
