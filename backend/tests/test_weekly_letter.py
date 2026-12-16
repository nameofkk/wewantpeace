"""주간 편지 "우주에서 온 편지": 사실 고르기, 그림 부품 글자, 메일 그리기, 10개 언어."""
import json
import re

import pytest

from worker.weekly import send as S
from worker.weekly.letter import bake as B
from worker.weekly.letter import compose as CP
from worker.weekly.letter import copy as K
from worker.weekly.letter import has_letter, render_mail
from worker.weekly.letter import render as R
from worker.weekly.letter import translate as TR

LEAD = "796562f6-74ae-4a46-9243-1e893a28c37d"
OTHER = "0f9427b2-5d10-4b74-8782-5546bd367ec0"


def _story(cid, cc, n, en, ko, daily=None):
    return {"cluster_id": cid, "cc": cc, "n_sources": n, "lat": 44.6, "lon": 20.3, "first": "2026-12-12T03:47:00+00:00",
            "en": en, "ko": ko, "daily": daily, "ai": True}


def _data(i18n=None, photos=True):
    lead = _story(LEAD, "RS", 26,
                  {"headline": "Explosions at an explosives factory near Belgrade kill 11", "short": "",
                   "what": "The first blast hit building T3. More detonations followed. Homes were damaged.",
                   "why": "Houses sit right beside the plant.", "watch": "Whether investigators call it sabotage."},
                  {"headline": "베오그라드 근교 폭약 공장 연쇄 폭발, 11명 사망", "short": "",
                   "what": "첫 폭발은 T3동에서 일어났습니다. 폭발이 이어졌습니다.", "why": "바로 옆이 주택가입니다.", "watch": "수사 결과."},
                  [{"date": f"2026-12-{d:02d}", "n": n} for d, n in zip(range(7, 14), [0, 0, 3, 0, 0, 412, 167])])
    other = _story(OTHER, "IL", 20, {"headline": "Eisenkot set to become prime minister", "short": "",
                                     "what": "Former army chief Gadi Eisenkot is set to become prime minister. More text.",
                                     "why": "", "watch": "Whether he can form a government."},
                   {"headline": "아이젠코트 총리 예정", "short": "", "what": "아이젠코트가 총리에 오를 예정입니다.", "why": "", "watch": "정부 구성."})
    letter = {
        "no": 14, "asof": "2026-12-13T05:02:00+00:00",
        "numbers": {"reports": 22590, "reports_prev": 24749, "events": 8025, "events_prev": 9526, "verified": 46, "pool": 400},
        "lead": {"outlets": [{"name": "BBC World News", "url": "https://www.bbc.co.uk/news/x"}],
                 "first": {"name": "The Express Tribune", "at": "2026-12-12T03:47:00+00:00"},
                 "heads": [{"outlet": "Yonhap", "at": "2026-12-12T07:33:00+00:00", "title": "Hundreds injured",
                            "title_ko": "수백 명 부상", "url": "https://www.yna.co.kr/view/1"}],
                 "graph": {"dates": [f"2026-12-{d:02d}" for d in range(7, 14)], "counts": [0, 0, 3, 0, 0, 412, 167]}},
        "postcard": {"src": "https://images-assets.nasa.gov/image/iss034e061717/iss034e061717~medium.jpg",
                     "nasa_id": "iss034e061717", "date": "2013-03-05", "query": "Belgrade",
                     "url": "https://images.nasa.gov/details/iss034e061717", "place_en": "Belgrade, Serbia",
                     "place_ko": "세르비아 베오그라드", "city": "Belgrade", "city_ko": "베오그라드"},
        "photos": {OTHER: {"src": "https://example.org/e.jpg", "title_en": "Gadi Eisenkot", "credit_en": "Yahav Trudler, CC BY-SA 3.0",
                           "url": "https://commons.wikimedia.org/x", "hand_en": "Eisenkot"}} if photos else {},
        "img": {"static": {"paper": "https://cdn/p.jpg", "stars": "https://cdn/s.png", "crease": "https://cdn/c.png",
                           "logo-dark": "https://cdn/l.png", "ruled": "https://cdn/r.png", "crumple-tr": "https://cdn/1.png",
                           "crumple-r": "https://cdn/2.png", "crumple-bl": "https://cdn/3.png"},
                "en": {p: f"https://cdn/{p}.en.png" for p in ("strip", "env", "dear", "sign", "ps", "stampv", "graph", "postcard", "polaIL")},
                "ko": {p: f"https://cdn/{p}.ko.png" for p in ("strip", "env", "dear", "sign", "ps", "stampv", "graph", "postcard", "polaIL")}},
    }
    if i18n:
        letter["i18n"] = i18n
        for lang in i18n:
            letter["img"][lang] = {p: f"https://cdn/{p}.{lang}.png" for p in ("env", "dear", "sign", "ps", "stampv")}
    return {"week_key": "2026-W50", "start": "2026-12-06", "end": "2026-12-13",
            "intro": {"en": {"subject": "Explosions near Belgrade", "preheader": "46 stories passed the check.",
                             "intro": "This week 46 stories passed our three-outlet check.",
                             "lines": ["Line one.", "Line two.", "Line three."]},
                      "ko": {"subject": "베오그라드 근교 폭발", "preheader": "46건이 확인을 통과했습니다.",
                             "intro": "이번 주에는 46건이 확인을 통과했습니다.", "lines": ["하나.", "둘.", "셋."]}},
            "stories": [lead, other],
            "also": [{"cluster_id": "a1", "cc": "JP", "n_sources": 7, "en": {"headline": "Tokyo unveils defence budget"},
                      "ko": {"headline": "일본 국방비 발표"}}],
            "letter": letter}


# ── 사실 고르기 ─────────────────────────────────────────────────────────────

def test_issue_no_counts_weeks_from_mockup():
    assert CP.issue_no("2026-W50") == 14
    assert CP.issue_no("2026-W51") == 15
    assert CP.issue_no("2027-W01") == 18  # 2026년은 53주까지 있다 (W53 = 17호)


def test_pick_heads_spreads_over_time_one_per_outlet():
    arts = [{"outlet": f"o{i % 6}", "key": f"c:{i % 6}", "tier": "B", "at": f"2026-12-12T{i:02d}:00:00+00:00",
             "title": f"t{i}", "title_ko": None, "url": f"https://x/{i}"} for i in range(12)]
    heads = CP.pick_heads(arts, 4)
    assert [h["outlet"] for h in heads] == ["o0", "o2", "o3", "o5"]
    assert len({h["outlet"] for h in heads}) == 4


def test_pick_outlets_prefers_trusted_with_links():
    arts = [{"outlet": "C1", "key": "c:1", "tier": "C", "at": "1", "title": "", "title_ko": None, "url": "https://c"},
            {"outlet": "A1", "key": "c:2", "tier": "A", "at": "2", "title": "", "title_ko": None, "url": "https://a"},
            {"outlet": "A2", "key": "c:3", "tier": "A", "at": "3", "title": "", "title_ko": None, "url": None}]
    assert [o["name"] for o in CP.pick_outlets(arts, 2)] == ["A1", "C1"]


def test_nearest_place_uses_city_entries_only():
    assert CP.nearest_place("UA", 50.40, 30.50) == "Kyiv"
    assert CP.nearest_place("UA", 49.0, 31.0) is None  # 나라 한가운데(나라 이름 좌표)는 도시가 아니다
    assert CP.nearest_place(None, 1, 1) is None


def test_nasa_photo_picks_iss_only(monkeypatch):
    calls = []

    class Resp:
        def __init__(self, body):
            self.body = body

        def raise_for_status(self):
            pass

        def json(self):
            return self.body

    def fake_get(url, params=None, timeout=None):
        calls.append(url)
        if "search" in url:
            return Resp({"collection": {"items": [{"data": [{"nasa_id": "PIA0001"}]},
                                                  {"data": [{"nasa_id": "iss034e061717", "date_created": "2013-03-05T00:00:00Z"}]}]}})
        return Resp({"collection": {"items": [{"href": "http://images-assets.nasa.gov/x~thumb.jpg"},
                                              {"href": "http://images-assets.nasa.gov/x~medium.jpg"}]}})

    import httpx
    monkeypatch.setattr(httpx, "get", fake_get)
    pc = CP.nasa_iss_photo(["Belgrade"])
    assert pc["nasa_id"] == "iss034e061717" and pc["src"] == "https://images-assets.nasa.gov/x~medium.jpg"
    assert pc["date"] == "2013-03-05"


# ── 그림 부품 글자 ──────────────────────────────────────────────────────────

def test_first_name_rules():
    assert K.first_name("Mina Park", "en") == "Mina"
    assert K.first_name("박민아", "ko") == "민아"
    assert K.first_name("user12345", "en") is None
    assert K.first_name("a@b.com", "en") is None


def test_graph_labels_from_counts():
    g = B.graph_L({"dates": [f"2026-12-{d:02d}" for d in range(7, 14)], "counts": [0, 0, 3, 0, 0, 412, 167]}, "en")
    assert g["ymax"] >= 412 and g["yt"][0] == 0
    labelled = [p for p in g["pts"] if p[2]]
    assert [p[2] for p in labelled] == ["412", "167"]
    assert g["note"] == "Total this week: 582"


def test_issue_jobs_skip_missing_parts():
    d = _data(photos=False)
    ids = [j[0] for j in B.issue_jobs(d, "en")]
    assert "photo" not in ids and "polaIL" not in ids
    assert {"strip", "env", "dear", "sign", "ps", "stampv", "graph", "postcard"} <= set(ids)


def test_recipient_env_needs_real_name():
    assert B.env_to("Mina Park", "en") == "Mina Park"
    assert B.env_to("박민아", "ko") == "박민아 님"
    assert B.env_to("", "en") is None


# ── 메일 그리기 ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize("lang", ["en", "ko"])
def test_render_letter_sections_and_rules(lang):
    d = _data()
    m = R.render_letter(d, lang, name="Mina Park" if lang == "en" else "박민아",
                        personal={"env": "https://cdn/me.env.png", "dear": "https://cdn/me.dear.png"},
                        unsubscribe_url="https://www.wewantpeace.live/unsubscribe?token=t")
    h, t = m["html"], m["text"]
    assert len(h.encode()) < 102 * 1024  # Gmail 자르기 한도 (지침 9-3)
    assert "—" not in h and "—" not in t  # 긴 줄표 금지 (지침 9-5)
    assert 'name="color-scheme" content="light"' in h
    assert "https://cdn/me.env.png" in h and "https://cdn/me.dear.png" in h
    assert "unsubscribe?token=t" in h and "unsubscribe?token=t" in t
    for alt in re.findall(r'<img [^>]*alt="([^"]*)"', h):
        pass
    assert all(" alt=" in tag for tag in re.findall(r"<img [^>]*>", h))
    assert "22,590" in h and "iss034e061717".upper() in h
    if lang == "en":
        assert m["subject"].startswith("Weekly letter No. 14: ")
        assert "SERBIA · SAT 12 DEC" in h
        assert "Dear Mina," in h and "Dear Mina," in t
        assert "Total 582" in h  # 그래프 alt 에 숫자 그대로
    else:
        assert m["subject"].startswith("주간 편지 14호: ")
        assert "민아 님께," in h
        assert "번역: 수백 명 부상" in h
        assert "첫 폭발은 T3동에서 일어났습니다." in t and "폭발이 이어졌습니다." in t


def test_render_without_personal_uses_common_greeting():
    m = R.render_letter(_data(), "en", name="Mina Park")
    assert "Dear reader," in m["html"] and "Mina" not in m["html"]


def test_render_mail_falls_back_to_old_template_without_letter():
    d = _data()
    assert has_letter(d)
    d2 = dict(d)
    d2.pop("letter")
    assert not has_letter(d2)


# ── 10개 언어 ───────────────────────────────────────────────────────────────

def test_norm_lang_and_decide():
    assert S.norm_lang("pt-BR") == "pt" and S.norm_lang("zh_Hans") == "zh" and S.norm_lang("de") is None
    assert S.decide_user_lang("Mina", None, "ja", source="device") == "ja"
    assert S.decide_user_lang("Mina", None, "ja", source="chosen") == "ja"
    assert S.decide_user_lang("Mina", None, "de", source="device") == "en"
    # 옛 기본값(ko, source 없음)은 믿지 않는다
    assert S.decide_user_lang("Mina Park", None, "ko") == "en"
    assert S.decide_user_lang("박민아", None, "ko") == "ko"


def test_extra_language_without_translation_gets_english():
    m = R.render_letter(_data(), "ja")
    assert m["lang"] == "en" and m["subject"].startswith("Weekly letter")


def _ja_i18n():
    src = TR.payload(_data())
    tr = json.loads(json.dumps(src))
    tr["intro"] = {"subject": "ベオグラード近郊で爆発", "preheader": "46件", "intro": "今週は46件が確認されました。"}
    tr["lines"] = ["一。", "二。", "三。"]
    tr["stories"][0]["headline"] = "ベオグラード近郊の爆薬工場で爆発、11人死亡"
    tr["copy"]["three_t"] = "今週の3行"
    tr["copy"]["outlets"] = "{n}社"
    tr["copy"]["more"] = "確認済み全件"  # {n} を落とした訳は捨てる
    tr["countries"]["RS"] = "セルビア"
    return {"ja": TR.clean(src, tr)}


def test_clean_drops_lost_placeholders():
    i18n = _ja_i18n()
    assert "more" not in i18n["ja"]["copy"]
    assert i18n["ja"]["copy"]["outlets"] == "{n}社"


def test_render_translated_language():
    d = _data(i18n=_ja_i18n())
    m = R.render_letter(d, "ja")
    assert m["lang"] == "ja"
    h = m["html"]
    assert '<html lang="ja"' in h and "今週の3行" in h and "セルビア" in h
    assert "ベオグラード近郊の爆薬工場で爆発、11人死亡" in h
    assert "See all 46 verified stories" in h  # 버려진 번역 칸은 영어로
    assert ">English</a>" in h  # 언어 바꾸기 링크


def test_arabic_is_rtl():
    src = TR.payload(_data())
    d = _data(i18n={"ar": TR.clean(src, {"intro": {"subject": "انفجارات"}, "stories": src["stories"]})})
    h = R.render_letter(d, "ar")["html"]
    assert '<html lang="ar" dir="rtl"' in h


def test_send_groups_extra_languages_with_english():
    d = _data(i18n=_ja_i18n())
    rs = [S.Recipient(email="a@x.io", lang="en", kind="user", token="t" * 32),
          S.Recipient(email="b@x.io", lang="ja", kind="user", token="u" * 32),
          S.Recipient(email="c@x.io", lang="es", kind="user", token="v" * 32),
          S.Recipient(email="d@x.io", lang="ko", kind="user", token="w" * 32)]
    en = S.send_edition(d, rs, "en", dry_run=True)
    assert en["targets"] == 3 and en["by_lang"] == {"en": 2, "ja": 1}  # es 번역 없음 → 영어판
    ko = S.send_edition(d, rs, "ko", dry_run=True)
    assert ko["targets"] == 1 and ko["by_lang"] == {"ko": 1}


def test_render_mail_uses_letter_when_present():
    m = render_mail(_data(), "en")
    assert "Postcard from orbit" in m["html"]
