"""피해 단계 1~4 (12/13 전수 검토 S10).

화면 정의: Watch "No one hurt, nothing damaged", Serious "Damage, disruption or injuries",
Severe "Deaths confirmed", Critical "10 or more deaths, or a country-wide emergency".
예전엔 0~100 점수를 잘라서 냈고, AI 채점표가 20~39점에 "1-2 casualties" 를 넣어서
사람이 숨진 사건이 Watch 로 보일 수 있었다. 이제 AI 가 같은 호출에서 단계를 따로 매긴다.
"""
from types import SimpleNamespace

from backend.app.services.severity_level import level_of
from worker.processor import normalizer as nz
from worker.processor.clusterer import max_harm


def _entry(**kw):
    base = {"topic": "conflict", "sub_topic": "general", "severity": 30, "country_code": "UA",
            "title_ko": "드론 공격으로 2명 사망", "body_ko": "드론 공격으로 2명이 숨졌다."}
    base.update(kw)
    return base


def test_prompt_defines_harm_like_the_screen():
    for p in (nz._AI_CLASSIFY_PROMPT, nz._AI_CLASSIFY_BATCH_PROMPT):
        assert '"harm": N' in p
        assert "Deaths confirmed" in p and "10 or more deaths, or a country-wide emergency" in p


def test_parse_harm():
    assert nz._parse_classify_entry(_entry(harm=3))[-1] == 3
    assert nz._parse_classify_entry(_entry(harm=9))[-1] is None
    assert nz._parse_classify_entry(_entry(harm="3"))[-1] is None
    assert nz._parse_classify_entry(_entry())[-1] is None
    assert nz._parse_classify_entry(_entry(topic="unknown", severity=0, harm=3))[-1] == 1


def test_two_deaths_is_severe_even_with_low_score():
    # 예전 규칙: 점수 30 → Watch(1). 이제 AI 가 매긴 단계 3(사망 확인)을 쓴다
    c = SimpleNamespace(topic="conflict", severity=30, harm_level=3)
    assert level_of(c) == 3
    # 단계가 없는 예전 묶음은 점수로 어림
    assert level_of(SimpleNamespace(topic="conflict", severity=30, harm_level=None)) == 1
    assert level_of(SimpleNamespace(topic="conflict", severity=70)) == 3


def test_cluster_keeps_highest_harm():
    assert max_harm(None, 2) == 2
    assert max_harm(3, 2, None) == 3
    assert max_harm(None, None) is None


def test_normalize_carries_harm_from_ai(monkeypatch):
    monkeypatch.setattr(nz, "_classify_with_ai",
                        lambda title, body: ("conflict", "general", 30, "UA", "제목", "본문", 3))
    monkeypatch.setattr(nz, "_translate_to_korean", lambda t: None)
    res = nz.normalize("Drone strike kills two in Kharkiv. Officials said two people died.", "A",
                       __import__("datetime").datetime.now(), source_title="Drone strike kills two in Kharkiv")
    assert res is not None and res.harm_level == 3


def test_old_cached_six_tuple_still_works(monkeypatch):
    monkeypatch.setattr(nz, "_classify_with_ai",
                        lambda title, body: ("conflict", "general", 30, "UA", "제목", "본문"))
    monkeypatch.setattr(nz, "_translate_to_korean", lambda t: None)
    res = nz.normalize("Drone strike kills two in Kharkiv. Officials said two people died.", "A",
                       __import__("datetime").datetime.now(), source_title="Drone strike kills two in Kharkiv")
    assert res is not None and res.harm_level is None
