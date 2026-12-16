"""
업무용 팀 웹훅 (Slack, Microsoft Teams) 보내기 (요금제 개편 PRD H-4).

서버가 아무 주소나 부르지 않도록 정해 둔 주소만 받는다.
- Slack 수신 웹훅: https://hooks.slack.com/...
- Teams: https://<이름>.webhook.office.com/... (옛 커넥터),
         https://<이름>.logic.azure.com/..., https://<이름>.powerplatform.com/... (Workflows)
https 만, 사용자 이름·비밀번호가 붙은 주소와 443 이 아닌 포트는 거절한다. 다른 곳으로 넘겨주기(redirect)는 따라가지 않는다.
"""
from __future__ import annotations

import logging
from typing import Optional
from urllib.parse import urlsplit

import httpx

logger = logging.getLogger(__name__)

TIMEOUT_S = 10.0

_SLACK_HOSTS = {"hooks.slack.com"}
_TEAMS_SUFFIXES = (".webhook.office.com", ".logic.azure.com", ".powerplatform.com")


class WebhookUrlError(ValueError):
    pass


def classify_webhook_url(url: str) -> str:
    """허용된 웹훅 주소면 'slack' 또는 'teams' 를 돌려준다. 아니면 WebhookUrlError."""
    if not url or len(url) > 600:
        raise WebhookUrlError("bad_url")
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        raise WebhookUrlError("bad_url")
    if parts.scheme != "https":
        raise WebhookUrlError("https_only")
    if parts.username or parts.password or "@" in parts.netloc:
        raise WebhookUrlError("bad_url")
    try:
        port = parts.port
    except ValueError:
        raise WebhookUrlError("bad_url")
    if port not in (None, 443):
        raise WebhookUrlError("bad_port")
    host = (parts.hostname or "").lower().rstrip(".")
    if not host or not parts.path or parts.path == "/":
        raise WebhookUrlError("bad_url")
    if host in _SLACK_HOSTS:
        return "slack"
    if any(host.endswith(s) and len(host) > len(s) for s in _TEAMS_SUFFIXES):
        return "teams"
    raise WebhookUrlError("host_not_allowed")


def build_payload(kind: str, title: str, lines: list[str], link: Optional[str] = None) -> dict:
    """Slack 은 text, Teams 는 Adaptive Card 메시지 모양 (Workflows·옛 커넥터 둘 다 받는 형식)."""
    body_lines = [x for x in lines if x]
    if kind == "slack":
        text = f"*{title}*"
        if body_lines:
            text += "\n" + "\n".join(body_lines)
        if link:
            text += f"\n<{link}|WeWantPeace>"
        return {"text": text}
    blocks: list[dict] = [{"type": "TextBlock", "text": title, "weight": "Bolder", "wrap": True}]
    blocks += [{"type": "TextBlock", "text": x, "wrap": True} for x in body_lines]
    card: dict = {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": blocks,
    }
    if link:
        card["actions"] = [{"type": "Action.OpenUrl", "title": "WeWantPeace", "url": link}]
    return {
        "type": "message",
        "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "contentUrl": None, "content": card}],
    }


def post_webhook(url: str, payload: dict) -> str:
    """보내고 결과를 짧은 글자로 돌려준다(team_webhooks.last_status 에 저장): 'ok', 'http_404', 'error', 'blocked'."""
    try:
        classify_webhook_url(url)
    except WebhookUrlError:
        return "blocked"
    try:
        with httpx.Client(timeout=TIMEOUT_S, follow_redirects=False) as client:
            r = client.post(url, json=payload, headers={"User-Agent": "WeWantPeace/1.0"})
        if 200 <= r.status_code < 300:
            return "ok"
        return f"http_{r.status_code}"
    except Exception as e:  # 네트워크 오류는 기록만
        logger.warning("웹훅 보내기 실패: %s", type(e).__name__)
        return "error"
