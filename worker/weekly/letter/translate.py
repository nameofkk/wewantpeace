"""주간 편지를 영어·한국어 밖의 8개 언어로 옮긴다 (zh es ar pt fr ja ru id).

언어 목록은 "서비스 10개 언어" 작업(frontend/lib/languages.ts)과 같다: en ko zh es ar pt fr ja ru id.
그 주 영어 본문(AI 문구)과 메일 고정 문구를 언어마다 한 번씩 Claude Haiku 로 옮겨 data["letter"]["i18n"][언어] 에 넣는다.
주 1회 8번 호출이라 비용은 작다. 실패한 언어는 비워 두고, 그 언어 사용자는 영어판을 받는다.

PR #32 의 worker/claude_client.py 가 있으면 그 호출(한도·키 오류 차단 공유)을 쓰고, 없으면 같은 API 를 httpx 로 부른다.
"""
from __future__ import annotations

import json
import logging
import os
import re

logger = logging.getLogger(__name__)

LANGS = ["en", "ko", "zh", "es", "ar", "pt", "fr", "ja", "ru", "id"]
EXTRA = [x for x in LANGS if x not in ("en", "ko")]
RTL = {"ar"}
NAMES = {"zh": "Simplified Chinese", "es": "Spanish", "ar": "Arabic", "pt": "Brazilian Portuguese",
         "fr": "French", "ja": "Japanese", "ru": "Russian", "id": "Indonesian"}
MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")

SYSTEM = (
    "You translate a weekly world-conflict newsletter from English into {target}. "
    "The user message is a JSON object. Return a JSON object with exactly the same keys and structure, "
    "every string translated. Rules: keep numbers, dates, times, casualty counts and the names of people, "
    "places, outlets and armed groups accurate (use the usual {target} spelling of place names). "
    "Keep placeholders in curly braces such as {{n}} or {{no}} exactly as they are, untranslated. "
    "Keep HTML tags such as <b> as they are. Plain, short news sentences. No em dashes. "
    "No exclamation marks. Do not add or drop facts. Return only the JSON object."
)


def _call(system: str, user: str, max_tokens: int = 8000, timeout: float = 120.0) -> str:
    try:
        from worker.claude_client import claude_ready, create_message  # PR #32
        if not claude_ready():
            raise RuntimeError("Claude 를 지금 쓸 수 없음 (키 없음 또는 한도)")
        return create_message(system, user, max_tokens=max_tokens, json_mode=True, timeout=timeout, model=MODEL)
    except ImportError:
        pass
    import httpx

    key = os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY 없음")
    r = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": MODEL, "max_tokens": max_tokens, "thinking": {"type": "disabled"},
              "system": system + "\n\nReturn only the JSON object. No markdown fences, no extra text.",
              "messages": [{"role": "user", "content": user}]},
        timeout=timeout,
    )
    r.raise_for_status()
    body = r.json()
    if body.get("stop_reason") == "refusal":
        raise RuntimeError("Claude refusal")
    text = "".join(b.get("text", "") for b in body.get("content", []) if b.get("type") == "text")
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    return t[t.find("{"): t.rfind("}") + 1] if "{" in t else t


def payload(data: dict) -> dict:
    """옮길 영어 글자만 모은다. 키 구조는 apply() 가 그대로 되읽는다."""
    from worker.weekly.letter import copy as K

    intro = (data.get("intro") or {}).get("en") or {}
    L = data.get("letter") or {}
    lead = L.get("lead") or {}
    p = {
        "copy": {k: (list(v) if isinstance(v, tuple) else v) for k, v in K.C["en"].items() if k not in K.NO_TRANSLATE},
        "intro": {k: intro.get(k) for k in ("subject", "preheader", "intro") if intro.get(k)},
        "lines": [x for x in (intro.get("lines") or []) if x],
        "stories": [{k: (s.get("en") or {}).get(k, "") for k in ("headline", "short", "what", "why", "watch")}
                    for s in (data.get("stories") or [])[:5]],
        "also": [(a.get("en") or {}).get("headline", "") for a in (data.get("also") or [])[:5]],
        "heads": [h["title"] for h in lead.get("heads") or []],
        "countries": {},
    }
    pc = L.get("postcard")
    if pc:
        p["postcard_place"] = pc.get("place_en") or ""
        p["postcard_city"] = pc.get("city") or ""
    from worker.weekly.render import country
    for s in (data.get("stories") or [])[:5] + (data.get("also") or [])[:5]:
        if s.get("cc"):
            p["countries"][s["cc"]] = country(s["cc"], "en")
    for k in ("ps_en", "deck_en", "heads_note_en"):
        if L.get(k):
            p[k] = L[k]
    return p


def _placeholders(s) -> set:
    return set(re.findall(r"\{[a-z_]+\}", json.dumps(s, ensure_ascii=False)))


def clean(src: dict, out: dict) -> dict:
    """모양이 다르거나 자리표시자({n})를 잃은 항목은 버린다 (그 칸은 영어로 남는다)."""
    good: dict = {}
    for k, v in src.items():
        o = out.get(k) if isinstance(out, dict) else None
        if o is None:
            continue
        if isinstance(v, dict):
            good[k] = clean(v, o) if isinstance(o, dict) else {}
        elif isinstance(v, list):
            if isinstance(o, list) and len(o) == len(v):
                items = []
                for a, b in zip(v, o):
                    if isinstance(a, dict):
                        items.append(clean(a, b) if isinstance(b, dict) else {})
                    elif isinstance(b, str) and b.strip() and _placeholders(a) == _placeholders(b):
                        items.append(b.strip().replace("—", ", "))
                    else:
                        items.append(a)
                good[k] = items
        elif isinstance(v, str):
            if isinstance(o, str) and o.strip() and _placeholders(v) == _placeholders(o):
                good[k] = o.strip().replace("—", ", ")
    return good


def translate_issue(data: dict, langs: list[str] | None = None) -> dict:
    """{언어: 옮긴 글자}. 실패한 언어는 빠진다. 한국어판의 빈 칸(엽서 장소·매체 제목)도 여기서 채운다."""
    translate_ko_bits(data)
    src = payload(data)
    user = json.dumps(src, ensure_ascii=False)
    out: dict = {}
    for lang in langs or EXTRA:
        try:
            raw = _call(SYSTEM.format(target=NAMES[lang]), user)
            got = clean(src, json.loads(raw))
            if got.get("stories") or got.get("intro"):
                out[lang] = got
            else:
                logger.warning("주간 편지 번역 비어 있음: %s", lang)
        except Exception as e:
            logger.warning("주간 편지 번역 실패(%s): %s", lang, str(e)[:200])
    return out


def translate_ko_bits(data: dict) -> dict:
    """한국어판은 AI 본문이 이미 있다. 엽서 장소 이름과 한국어 번역이 없는 매체 제목만 옮긴다."""
    L = data.get("letter") or {}
    src: dict = {}
    pc = L.get("postcard") or {}
    if pc.get("city"):
        src["postcard_city"] = pc["city"]
        src["postcard_place"] = pc.get("place_en") or ""
    heads = (L.get("lead") or {}).get("heads") or []
    miss = [h["title"] for h in heads if not h.get("title_ko")]
    if miss:
        src["heads"] = miss
    if not src:
        return {}
    try:
        got = clean(src, json.loads(_call(SYSTEM.format(target="Korean"), json.dumps(src, ensure_ascii=False), max_tokens=1500)))
    except Exception as e:
        logger.warning("주간 편지 한국어 장소·제목 번역 실패: %s", str(e)[:200])
        return {}
    if got.get("postcard_city"):
        pc["city_ko"] = got["postcard_city"]
        pc["place_ko"] = got.get("postcard_place") or pc.get("place_ko")
    it = iter(got.get("heads") or [])
    for h in heads:
        if not h.get("title_ko"):
            t = next(it, None)
            if t and t != h["title"]:
                h["title_ko"] = t
    return got


def apply(data: dict, lang: str) -> dict:
    """옮긴 글자를 data 의 언어 칸(intro[lang], stories[i][lang] …)에 채운 사본. 번역이 없으면 그대로."""
    import copy as _copy

    tr = ((data.get("letter") or {}).get("i18n") or {}).get(lang)
    if not tr:
        return data
    d = _copy.deepcopy(data)
    en_intro = (d.get("intro") or {}).get("en") or {}
    d.setdefault("intro", {})[lang] = {**en_intro, **(tr.get("intro") or {}),
                                       "lines": tr.get("lines") or en_intro.get("lines") or []}
    for s, t in zip(d.get("stories") or [], tr.get("stories") or []):
        s[lang] = {**(s.get("en") or {}), **{k: v for k, v in t.items() if v}}
    for a, t in zip(d.get("also") or [], tr.get("also") or []):
        a[lang] = {"headline": t or (a.get("en") or {}).get("headline", "")}
    L = d["letter"]
    for h, t in zip((L.get("lead") or {}).get("heads") or [], tr.get("heads") or []):
        h[f"title_{lang}"] = t
    if L.get("postcard"):
        L["postcard"][f"place_{lang}"] = tr.get("postcard_place") or L["postcard"].get("place_en")
        L["postcard"][f"city_{lang}"] = tr.get("postcard_city") or L["postcard"].get("city")
    for k in ("ps", "deck", "heads_note"):
        if tr.get(f"{k}_en"):
            L[f"{k}_{lang}"] = tr[f"{k}_en"]
    L.setdefault("country_names", {})[lang] = tr.get("countries") or {}
    return d
