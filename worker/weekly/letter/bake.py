"""편지 부품(봉투·손글씨·사진 쪽지·엽서·그래프·도장)을 그 주 내용으로 굽는다.

시안의 bake.js·quant.py 와 같은 방법: assets.html 을 2배 해상도로 열어 부품만 투명 PNG 로 찍고(Playwright),
256색으로 줄인다(Floyd-Steinberg). 구운 PNG 와 고정 재질 이미지(종이·구김·별 등)는 R2 에 올려 메일에서 주소로 부른다.

- issue_images(data): 한 호에 한 번 (일요일 build_weekly_edition). 영·한 부품 + 받는 사람 이름 없는 봉투·인사.
- recipient_images(data, lang, names): 발송 직전, 받는 사람 이름이 들어간 봉투·인사만.
"""
from __future__ import annotations

import hashlib
import io
import logging
from datetime import datetime
from pathlib import Path

from worker.weekly.letter import copy as K

logger = logging.getLogger(__name__)

HERE = Path(__file__).parent
ASSETS = HERE / "assets.html"
STATIC = ["paper.jpg", "stars.png", "crumple-tr.png", "crumple-r.png", "crumple-bl.png",
          "crease.png", "ruled.png", "logo-dark.png"]
# 시안 quant.py 처럼 구운 부품은 전부 256색으로 줄인다 (줄이지 않는 구김 PNG 는 STATIC 쪽이라 여기 없음)
NO_QUANT: set[str] = set()


# ── 부품마다 넣을 글자 ───────────────────────────────────────────────────────

def _dt(iso: str | None) -> datetime | None:
    return datetime.fromisoformat(iso) if iso else None


def env_L(letter: dict, lang: str, to: str | None) -> dict:
    c = K.c(lang)
    no = letter["no"]
    d = _dt(letter["asof"])
    return {"ret": list(c["env_ret"]), "lab": list(c["env_lab"]), "pmc": list(K.postmark(d, lang)),
            "seal": [s.format(no=no) for s in c["env_seal"]], "no": str(no),
            "to": [to or c["reader"], c["planet"]]}


def env_to(name: str, lang: str) -> str | None:
    n = " ".join((name or "").split())
    if not n or K.first_name(n, lang) is None:
        return None
    return f"{n} 님" if lang == "ko" and not n.endswith("님") else n


def dear_L(name: str | None, lang: str) -> dict:
    c = K.c(lang)
    first = K.first_name(name or "", lang)
    return {"dear": c["dear"].format(name=first) if first else c["dear_none"]}


def graph_L(g: dict, lang: str) -> dict:
    c = K.c(lang)
    counts, dates = g["counts"], [datetime.fromisoformat(x) for x in g["dates"]]
    top = max(counts)
    step = _nice_step(top)
    ymax = step * 2 if top <= step * 2 else step * 4
    yt = [0, ymax // 2, ymax]
    n = len(counts)
    fx = [i / (n - 1) if n > 1 else 0.5 for i in range(n)]
    i_max = counts.index(top)
    pts = [[fx[i], v, (K.num(v) if i in (i_max, n - 1) else None)] for i, v in enumerate(counts)]
    lab = (lambda d: f"{d.day} {d:%b}") if lang == "en" else (lambda d: f"{d.month}/{d.day}")
    xt = [[fx[0], lab(dates[0])], [fx[n // 2], lab(dates[n // 2])], [fx[-1], lab(dates[-1])]] if n >= 3 else \
         [[f, lab(d)] for f, d in zip(fx, dates)]
    a, b = K.day(dates[0], lang), K.day(dates[-1], lang)
    if lang == "en":
        a, b = a.title(), b.title()
    return {"t": c["graph"][0], "s": c["graph"][1].format(a=a, b=b), "note": c["graph"][2].format(n=K.num(sum(counts))),
            "pts": pts, "ymax": ymax, "yt": yt, "xt": xt}


def _nice_step(v: int) -> int:
    """눈금 반 칸: 1·2·5×10^k 중 v/2 이상인 가장 작은 값."""
    import math
    if v <= 2:
        return 1
    half = v / 2
    p = 10 ** int(math.floor(math.log10(half)))
    for m in (1, 2, 5, 10):
        if m * p >= half:
            return int(m * p)
    return int(10 * p)


def stamp_L(n: int, d: datetime, lang: str) -> dict:
    c = K.c(lang)
    dd = f"{d.day} {d:%b} {d.year}".upper() if lang == "en" else f"{d:%Y.%m.%d}"
    return {"v": [c["stamp"][0], c["stamp"][1].format(n=n), c["stamp"][2].format(d=dd)]}


def postcard_L(pc: dict, lang: str) -> dict:
    c = K.c(lang)
    pl = pc.get(f"place_{lang}") or pc["place_en"]
    place = pc.get(f"city_{lang}") or pc.get("city") or pl
    msg = pc.get(f"msg_{lang}") or c["pc_msg"].format(place=place)
    d = pc.get("date") or ""
    try:
        dt = datetime.fromisoformat(d)
        dtxt = (f"{dt.day} {dt:%B} {dt.year}" if lang == "en" else f"{dt.year}년 {dt.month}월 {dt.day}일" if lang == "ko"
                else f"{dt:%Y-%m-%d}")
    except ValueError:
        dtxt = d
    return {"hdr": c["pc_hdr"], "msg": msg, "src": pc["src"],
            "cap": [f"NASA {pc['nasa_id'].upper()}", pl, dtxt, c["pc_pd"]],
            "_date": dtxt, "_place": pl}


def photo_L(ph: dict, lang: str) -> dict:
    return {"src": ph["src"], "slip": [ph.get(f"title_{lang}") or ph.get("title_en") or "",
                                       ph.get(f"credit_{lang}") or ph.get("credit_en") or ""],
            "hand": ph.get(f"hand_{lang}") or ""}


def small_photo_L(ph: dict, lang: str) -> dict:
    return {"src": ph["src"], "hand": ph.get(f"hand_{lang}") or ""}


def issue_jobs(data: dict, lang: str) -> list[tuple[str, dict]]:
    """(부품 id, 글자) 목록. 부품이 들어갈 칸이 비면(사진 없음 등) 굽지 않는다."""
    L = data["letter"]
    c = K.c(lang)
    d = _dt(L["asof"])
    jobs = [("strip", {}), ("env", env_L(L, lang, None)), ("dear", dear_L(None, lang)),
            ("sign", {"a": c["sign"][0], "b": c["sign"][1]}),
            ("ps", {"ps": L.get(f"ps_{lang}") or c["ps"]})]
    stories = data.get("stories") or []
    lead = L.get("lead") or {}
    if stories:
        jobs.append(("stampv", stamp_L(stories[0]["n_sources"], d, lang)))
        ph = (L.get("photos") or {}).get(stories[0]["cluster_id"])
        if ph:
            jobs.append(("photo", photo_L(ph, lang)))
    if lead.get("graph"):
        jobs.append(("graph", graph_L(lead["graph"], lang)))
    if L.get("postcard"):
        jobs.append(("postcard", postcard_L(L["postcard"], lang)))
    small = [s for s in stories[1:5] if (L.get("photos") or {}).get(s["cluster_id"])][:2]
    for kind, s in zip(("polaIL", "printTX"), small):
        jobs.append((kind, small_photo_L(L["photos"][s["cluster_id"]], lang)))
    return jobs


# ── 굽기 ─────────────────────────────────────────────────────────────────────

def quantize(png: bytes) -> bytes:
    from PIL import Image

    im = Image.open(io.BytesIO(png)).convert("RGBA")
    q = im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    out = io.BytesIO()
    q.save(out, format="PNG", optimize=True)
    return out.getvalue()


def bake(jobs: list[tuple[str, str, dict]]) -> list[bytes | None]:
    """jobs = [(lang, 부품 id, 글자)] → 2배 해상도 PNG. 하나가 실패해도 나머지는 굽는다."""
    from playwright.sync_api import sync_playwright
    try:
        from worker.social.card_html_generator import _CHROMIUM_ARGS
    except Exception:
        _CHROMIUM_ARGS = []

    out: list[bytes | None] = []
    with sync_playwright() as p:
        import os
        exe = os.getenv("WEEKLY_LETTER_CHROMIUM")  # 로컬 미리보기용. 운영 워커는 기본 Chromium
        browser = p.chromium.launch(args=_CHROMIUM_ARGS, **({"executable_path": exe} if exe else {}))
        try:
            page = browser.new_page(viewport={"width": 700, "height": 900}, device_scale_factor=2)
            page.goto(ASSETS.resolve().as_uri(), wait_until="load", timeout=30000)
            for lang, pid, L in jobs:
                try:
                    page.evaluate("D => window.draw(D)", {"lang": lang, "id": pid, "L": L})
                    page.evaluate("() => document.fonts.ready")
                    page.wait_for_timeout(250)
                    png = page.locator("#" + pid).screenshot(omit_background=True, timeout=20000)
                    out.append(png if pid in NO_QUANT else quantize(png))
                except Exception:
                    logger.exception("주간 편지 부품 굽기 실패: %s %s", lang, pid)
                    out.append(None)
        finally:
            browser.close()
    return out


def _store(png: bytes, name: str, upload: bool, save_dir: str | None, ext: str = "png") -> str | None:
    from worker.weekly.render import _store as store
    return store(png, name, ext, upload, save_dir)


def static_urls(upload: bool = True, save_dir: str | None = None) -> dict:
    """고정 재질 이미지. 내용 해시를 이름에 넣어 같은 파일은 같은 주소가 된다."""
    out = {}
    for f in STATIC:
        b = (HERE / "img" / f).read_bytes()
        stem, ext = f.rsplit(".", 1)
        url = _store(b, f"letter-{stem}-{hashlib.sha1(b).hexdigest()[:10]}", upload, save_dir, ext)
        if url:
            out[stem] = url
    return out


def issue_images(data: dict, upload: bool = True, save_dir: str | None = None) -> dict:
    """{static: {...}, en: {부품: 주소}, ko: {...}} 를 돌려준다 (data["letter"]["img"] 에 넣을 것)."""
    from worker.weekly.letter import translate as TR

    week = data["week_key"]
    stamp = datetime.utcnow().strftime("%m%d%H%M")
    langs = ["en", "ko"] + [x for x in TR.EXTRA if ((data.get("letter") or {}).get("i18n") or {}).get(x)]
    jobs = []
    for lang in langs:
        d = TR.apply(data, lang) if lang in TR.EXTRA else data
        K.use(d)
        jobs += [(lang, pid, L) for pid, L in issue_jobs(d, lang)]
    images: dict = {"static": static_urls(upload, save_dir), **{x: {} for x in langs}}
    for (lang, pid, _), png in zip(jobs, bake(jobs)):
        if png:
            url = _store(png, f"letter-{week}-{pid}-{lang}-{stamp}", upload, save_dir)
            if url:
                images[lang][pid] = url
    return images


def recipient_images(data: dict, lang: str, names: list[str], upload: bool = True,
                     save_dir: str | None = None) -> dict:
    """{이름: {env, dear}}. 이름이 없거나 이상한 사람은 호 공용 봉투·인사를 쓰니 여기서 빠진다."""
    L = data["letter"]
    K.use(data)
    want = []
    for n in dict.fromkeys(names):
        to = env_to(n, lang)
        if to:
            want.append((n, to))
    if not want:
        return {}
    jobs = []
    for n, to in want:
        jobs.append((lang, "env", env_L(L, lang, to)))
        jobs.append((lang, "dear", dear_L(n, lang)))
    pngs = bake(jobs)
    out: dict = {}
    week = data["week_key"]
    for i, (n, _) in enumerate(want):
        h = hashlib.sha1(f"{week}|{lang}|{n}".encode()).hexdigest()[:12]
        env, dear = pngs[2 * i], pngs[2 * i + 1]
        if not env or not dear:
            continue
        e = _store(env, f"letter-{week}-env-{lang}-{h}", upload, save_dir)
        d = _store(dear, f"letter-{week}-dear-{lang}-{h}", upload, save_dir)
        if e and d:
            out[n] = {"env": e, "dear": d}
    return out
