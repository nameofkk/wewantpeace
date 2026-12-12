"""트랜잭션 메일 (Resend HTTP API). Railway 는 SMTP 포트를 막아 HTTP 로 보낸다.

admin.py / worker/tasks.py 에도 같은 발송 코드가 있다 — 여기는 백엔드 라우터에서 쓰는
가벼운 버전이고, 키가 없으면 보내지 않고 False 를 돌려준다.
"""
import hmac
import json
import logging
import os
import urllib.request
from hashlib import sha256

logger = logging.getLogger(__name__)

DEFAULT_FROM = "WeWantPeace <noreply@wewantpeace.live>"
SITE = "https://www.wewantpeace.live"
API = os.getenv("PUBLIC_API_BASE", "https://api.wewantpeace.live").rstrip("/")


def member_unsubscribe_token(user_id) -> str:
    """회원 마케팅 수신거부 토큰. routers/newsletter.py _generate_token 과 같은 값."""
    from backend.app.core.config import settings
    return hmac.new(settings.secret_key.encode(), str(user_id).encode(), sha256).hexdigest()[:32]


def member_unsubscribe_urls(user_id) -> dict:
    """회원(마케팅 동의자) 수신거부 주소.

    page: 메일 본문 링크 (확인 화면).
    one_click: List-Unsubscribe 헤더용. Gmail 등이 POST 하면 바로 수신거부된다 (RFC 8058).
    """
    t = member_unsubscribe_token(user_id)
    return {"page": f"{SITE}/unsubscribe?token={t}",
            "one_click": f"{API}/newsletter/unsubscribe/one-click?token={t}"}


def subscriber_unsubscribe_urls(token: str) -> dict:
    """무로그인 브리프 구독자 수신거부 주소 (page / one_click)."""
    return {"page": f"{SITE}/brief/unsubscribe?token={token}",
            "one_click": f"{API}/briefs/unsubscribe/one-click?token={token}"}


def one_click_headers(one_click_url: str) -> dict:
    """원클릭 수신거부 두 헤더 (RFC 8058, Google 발신자 가이드라인)."""
    return {"List-Unsubscribe": f"<{one_click_url}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}


def send_email(to: str, subject: str, html: str, text: str | None = None,
               headers: dict | None = None, from_addr: str | None = None) -> bool:
    key = os.environ.get("RESEND_API_KEY")
    if not key:
        logger.warning("RESEND_API_KEY 없음 — 메일 미발송: %s", subject)
        return False
    payload = {"from": from_addr or DEFAULT_FROM, "to": [to], "subject": subject, "html": html}
    if text:
        payload["text"] = text
    if headers:
        payload["headers"] = headers
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "WeWantPeace/1.0"},
    )
    try:
        urllib.request.urlopen(req, timeout=15)
        return True
    except Exception:
        logger.exception("메일 발송 실패: %s", subject)
        return False
