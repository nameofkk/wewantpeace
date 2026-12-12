"""
외부 사진 이용 규칙.

언론사 RSS 의 사진은 기사와 함께 실려 오지만, 우리 서비스(유료 기능 포함)의 공유 이미지·SNS 카드에
내려받아 넣어도 된다는 허락은 확인되지 않았다. 그래서 이용 허락이 확인된 사이트만
MEDIA_ALLOWED_HOSTS 에 적고, 그 외 사진은 쓰지 않는다 (비우면 외부 사진을 하나도 쓰지 않는다).
글은 제목·링크·출처 표시만 쓰는 원칙과 같은 기준이다.

예: MEDIA_ALLOWED_HOSTS="photos.example.org"  (하위 도메인 포함, 사이트별로 이용 조건을 확인한 뒤에만 추가)
"""
import os
from urllib.parse import urlparse


def allowed_hosts() -> list[str]:
    raw = os.environ.get("MEDIA_ALLOWED_HOSTS", "")
    return [h.strip().lower().lstrip(".") for h in raw.split(",") if h.strip()]


def photo_allowed(url: str | None) -> bool:
    """이 주소의 사진을 공유 이미지·카드에 넣어도 되는지."""
    if not url or not url.startswith(("http://", "https://")):
        return False
    host = (urlparse(url).hostname or "").lower()
    if not host:
        return False
    return any(host == h or host.endswith("." + h) for h in allowed_hosts())


def og_image_fallback_enabled() -> bool:
    """RSS 에 사진이 없을 때 기사 페이지를 받아 og:image 를 긁어 오는 폴백. 기본 꺼짐."""
    return os.environ.get("RSS_OG_IMAGE_FALLBACK") == "1"
