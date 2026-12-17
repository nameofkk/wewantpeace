"""
외부 사진 이용 규칙: 이용 허락이 확인된 사이트(MEDIA_ALLOWED_HOSTS)의 사진만 카드·공유 이미지에 쓴다.
기본값(비어 있음)이면 외부 사진을 하나도 쓰지 않고, og:image 긁어 오기도 꺼져 있다.
"""
from unittest.mock import patch

from worker import media_policy
from worker.collector import rss_collector
from worker.social import brief_card


def test_empty_allowlist_blocks_everything(monkeypatch):
    monkeypatch.delenv("MEDIA_ALLOWED_HOSTS", raising=False)
    assert media_policy.photo_allowed("https://news.example.com/a.jpg") is False
    assert media_policy.photo_allowed(None) is False


def test_allowlist_matches_host_and_subdomains_only(monkeypatch):
    monkeypatch.setenv("MEDIA_ALLOWED_HOSTS", " photos.example.org , .agency.example ")
    assert media_policy.photo_allowed("https://photos.example.org/x.jpg")
    assert media_policy.photo_allowed("https://cdn.photos.example.org/x.jpg")
    assert media_policy.photo_allowed("http://img.agency.example/y.png")
    # 이름 끝만 같은 다른 사이트, 다른 스킴, 상대 주소는 안 됨
    assert not media_policy.photo_allowed("https://evilphotos.example.org/x.jpg")
    assert not media_policy.photo_allowed("ftp://photos.example.org/x.jpg")
    assert not media_policy.photo_allowed("/static/x.jpg")


def test_brief_card_skips_photos_not_allowed(monkeypatch):
    monkeypatch.setenv("MEDIA_ALLOWED_HOSTS", "photos.example.org")
    fetched = []

    def fake_fetch(url):
        fetched.append(url)
        return "data:image/jpeg;base64,AAAA"

    with patch.object(brief_card, "fetch_photo", side_effect=fake_fetch):
        out = brief_card.load_photos(
            [("https://news.example.com/a.jpg", "News"), ("https://photos.example.org/b.jpg", "Agency")],
            want=2,
        )
    assert fetched == ["https://photos.example.org/b.jpg"]  # 허락 안 된 사진은 내려받지도 않는다
    assert [c for _, c in out] == ["Agency", "Agency"]


def test_brief_card_without_allowed_photos_renders_photo_less(monkeypatch):
    monkeypatch.delenv("MEDIA_ALLOWED_HOSTS", raising=False)
    with patch.object(brief_card, "fetch_photo") as fetch:
        out = brief_card.load_photos([("https://news.example.com/a.jpg", "News")], want=3)
    fetch.assert_not_called()
    assert out == [("", "")] * 3


def test_og_image_scraping_is_off_by_default(monkeypatch):
    monkeypatch.delenv("RSS_OG_IMAGE_FALLBACK", raising=False)
    entry = {"link": "https://news.example.com/story", "summary": "no image here"}
    with patch.object(rss_collector, "_fetch_og_image") as og:
        assert rss_collector._extract_image_url(entry) is None
    og.assert_not_called()


def test_og_image_scraping_can_be_turned_on(monkeypatch):
    monkeypatch.setenv("RSS_OG_IMAGE_FALLBACK", "1")
    entry = {"link": "https://news.example.com/story", "summary": "no image here"}
    with patch.object(rss_collector, "_fetch_og_image", return_value="https://news.example.com/og.jpg") as og:
        assert rss_collector._extract_image_url(entry) == "https://news.example.com/og.jpg"
    og.assert_called_once_with("https://news.example.com/story")
