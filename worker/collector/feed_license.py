"""
약관상 상업 이용이 안 되는 뉴스 피드 목록.

이 서비스는 Pro 구독을 팔기 때문에, 피드 약관이 "개인·비상업 용도만"이면 쓸 수 없다.
source_channels 에서 행을 지우거나 is_active=False 로 바꾸는 대신 코드에서 막는다.
is_active=False 로 바꾸면 recheck_inactive_feeds 가 피드가 살아 있다는 이유로 다시 켜기 때문.

- rfa.org (Radio Free Asia): 개인·비상업 용도만, 상업 이용은 별도 허락 필요
  (https://www.rfa.org/english/about/terms-of-use/, 2026-12-13 확인)
"""
from __future__ import annotations

from urllib.parse import urlsplit

NON_COMMERCIAL_FEED_HOSTS: tuple[str, ...] = (
    "rfa.org",
)


def is_non_commercial_feed(feed_url: str | None) -> bool:
    """피드 주소의 호스트가 비상업 전용 목록(하위 도메인 포함)에 있으면 True."""
    if not feed_url:
        return False
    try:
        host = (urlsplit(feed_url.strip()).hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    return any(host == h or host.endswith("." + h) for h in NON_COMMERCIAL_FEED_HOSTS)
