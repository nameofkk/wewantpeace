"""
기사 장소 표기 규칙 (backend/app/services/place_label.py) 시험.

제목은 운영 /issues 응답(2026-12-16)에서 가져온 실제 제목이거나, 디자인 지시문 17-2 의
"Brussels, Russia" 사례를 그대로 옮긴 것이다.
"""
import uuid
from datetime import datetime, timezone

import pytest

from backend.app.services.place_label import (
    COUNTRY_NAME_EN,
    _CITIES,
    _index,
    place_label,
)


def L(title, cc):
    return place_label(title, cc)


# ── 기본: 작은 곳, 큰 곳 ───────────────────────────────────────────────────────

def test_city_in_story_country():
    p = L("Russian attack on Zaporizhzhia kills one, injures 14", "UA")
    assert p.label == "Zaporizhzhia, Ukraine"
    assert (p.name, p.country_code, p.abroad) == ("Zaporizhzhia", "UA", False)
    assert p.name_ko == "자포리자"


def test_no_place_falls_back_to_story_country():
    p = L("EU works toward a 22nd sanctions package on Russia", "RU")
    assert p.name is None and p.country_code is None and p.abroad is False
    assert p.label == "Russia"


def test_no_place_no_country():
    assert L("Something happened", None).label is None
    assert L(None, None).label is None


# ── 디자인 17-2: 나라 밖에서 일어난 이야기 ─────────────────────────────────────

def test_brussels_story_about_russia_is_not_brussels_russia():
    p = L("EU ministers in Brussels agree a 22nd sanctions package on Russia", "RU")
    assert p.label == "Brussels, Belgium"
    assert p.country_code == "BE"
    assert p.abroad is True


@pytest.mark.parametrize("title,cc,label", [
    ("Russian strikes on Kyiv kill seven, as prisoner exchange in Belarus underway", "RU", "Kyiv, Ukraine"),
    ("According to Zelensky, five people were killed in the Russian attack on Kiev", "RU", "Kyiv, Ukraine"),
    ("Colombian mercenaries’ base destroyed near Kharkov", "RU", "Kharkiv, Ukraine"),
    ("Yemen's Houthis claim attacks on Riyadh landmark, Jeddah port, other Saudi facilities", "YE", "Riyadh, Saudi Arabia"),
    ("Iranian FM arrives in Niamey for talks with Sahel officials", "IR", "Niamey, Niger"),
    ("Siamese twins die in Gaza due to lack of medical capabilities", "IL", "Gaza, Palestine"),
])
def test_abroad_in_locative_position(title, cc, label):
    p = L(title, cc)
    assert p.label == label
    assert p.abroad is True


@pytest.mark.parametrize("title,cc,label", [
    # Aden 은 앞선 다른 사건이라 사우디 기사의 장소가 아니다
    ("Houthi Strikes on Saudi Arabia Claimed After Aden Attack", "SA", "Saudi Arabia"),
    # 제목 맨 앞 다른 나라 지명은 사람·정부를 꾸미는 말인 경우가 많다
    ("Shanghai Vice Mayor Visits Taiwan to Participate in City Forum", "TW", "Taiwan"),
    ("Pyongyang intends to strengthen its nuclear arsenal", "KR", "South Korea"),
])
def test_abroad_without_locative_is_not_used(title, cc, label):
    p = L(title, cc)
    assert p.label == label
    assert p.abroad is False


# ── 바다·해협, 분쟁 지역: 나라를 붙이지 않음 ───────────────────────────────────

def test_water_has_no_country():
    p = L("A new tanker was attacked in the Strait of Hormuz after being hit", "IR")
    assert (p.name, p.country_code, p.label, p.abroad) == ("Strait of Hormuz", None, "Strait of Hormuz", False)


def test_longest_name_wins():
    assert L("UKMTO reports 'illegal boarding' of vessel off Gulf of Aden", "YE").label == "Gulf of Aden"
    assert L("Airstrike hits a school in Gaza City", "PS").label == "Gaza City, Palestine"
    assert L("Police raid in East Jerusalem", "IL").label == "East Jerusalem"


@pytest.mark.parametrize("title,cc,label", [
    ("Jerusalem tower fire brought under control; 54 injured", "IL", "Jerusalem"),
    ("Drones hit an oil depot in Sevastopol overnight", "UA", "Sevastopol"),
    ("Earthquake of Magnitude 3.2 Hits Jammu Kashmir’s Doda", "IN", "Jammu and Kashmir"),
    ("Moldova strips citizenship of 41 security forces in Transnistria", None, "Transnistria"),
])
def test_disputed_place_has_no_country(title, cc, label):
    p = L(title, cc)
    assert p.label == label
    assert p.country_code is None and p.abroad is False


# ── 지명이 아닌 쓰임 걸러내기 ─────────────────────────────────────────────────

@pytest.mark.parametrize("title,cc,label", [
    ("Moscow says it downed 50 Ukrainian drones overnight", "RU", "Russia"),
    ("Kyiv accuses Moscow of breaking the Easter truce", "UA", "Ukraine"),
    ("Iran Says Talks With Beijing Were Productive", "IR", "Iran"),
    ("Zelenskyy thanks G20 leaders, urges pressure on Moscow", "RU", "Russia"),
    ("Tehran announces that 8 tankers were injured and Washington denies", "IR", "Iran"),
])
def test_capital_as_government_is_not_a_place(title, cc, label):
    assert L(title, cc).label == label


def test_hyphen_compound_is_not_a_place():
    p = L("Moscow-backed forces clash with police in Transnistria", None)
    assert p.label == "Transnistria"


def test_outlet_and_treaty_names_are_not_places():
    assert L("One in five Israelis have cut off relationships - The Jerusalem Post", "IL").label == "Israel"
    assert L("Russia accused of breaching the Geneva Conventions", "RU").label == "Russia"
    assert L("Kyiv Independent: grain exports up 10%", "UA").label == "Ukraine"


def test_lowercase_common_word_is_not_a_place():
    assert L("Car tyre prices soar across Lebanon", "LB").label == "Lebanon"
    assert L("Strike hits port of Tyre in southern Lebanon", "LB").label == "Tyre, Lebanon"


def test_person_named_golan_is_not_golan_heights():
    assert L("I'll follow Yair Golan everywhere, Ben-Gvir vows", "IL").label == "Israel"
    assert L("Rocket lands in the Golan Heights", "IL").label == "Golan Heights"


# ── 지명 사전 자체 점검 ───────────────────────────────────────────────────────

def test_index_builds_without_duplicate_aliases():
    entries, pattern = _index()
    assert len(entries) > 300
    assert pattern.search("Kyiv")


def test_no_country_names_in_place_list():
    countries = {n.lower() for n in COUNTRY_NAME_EN.values()}
    entries, _ = _index()
    assert not (set(entries) & countries)


def test_every_city_country_has_an_english_name():
    for row in _CITIES:
        assert row[2] in COUNTRY_NAME_EN, row


# ── API 응답에 실림 ───────────────────────────────────────────────────────────

def test_cluster_out_carries_place_fields():
    from backend.app.models.issue_cluster import IssueCluster
    from backend.app.routers.issues import _cluster_to_out

    now = datetime.now(timezone.utc)
    c = IssueCluster(
        id=uuid.uuid4(), cluster_key="RU:sanctions", geohash5="u151k", topic="sanctions",
        country_code="RU", lat=61.0, lon=105.0,
        title="EU ministers in Brussels agree a 22nd sanctions package on Russia",
        event_count=3, severity=40, confidence=0.7, kscore=5.0, is_verified=True,
        source_tiers=["A"], independent_sources=3,
        first_event_at=now, last_event_at=now, window_start=now, window_end=now,
    )
    out = _cluster_to_out(c).model_dump()
    assert out["country_code"] == "RU"  # 기사 나라는 그대로
    assert out["place_name"] == "Brussels"
    assert out["place_name_ko"] == "브뤼셀"
    assert out["place_country_code"] == "BE"
    assert out["place_label"] == "Brussels, Belgium"
    assert out["place_abroad"] is True


@pytest.mark.parametrize("title,cc,label", [
    # 12/17 운영: "İstanbul" 이 든 제목에서 KeyError 로 이슈 페이지가 500 이었다
    ("Explosion in İstanbul kills two", "TR", "Istanbul, Türkiye"),
    ("ISTANBUL protest grows", "TR", "Istanbul, Türkiye"),
    ("Clashes in DİYARBAKIR overnight", "TR", "Diyarbakir, Türkiye"),
    ("Diyarbakır mayor detained", "TR", "Diyarbakir, Türkiye"),
    ("Drones over Kyıv", "UA", "Kyiv, Ukraine"),
])
def test_turkish_dotted_and_dotless_i_do_not_crash(title, cc, label):
    assert L(title, cc).label == label
