"""주간 편지 HTML·텍스트판. 시안 mail-revamp/시안/build.py 의 build()·text() 를 칸 순서·크기·색 그대로 옮기고,
고정된 내용 대신 그 주 데이터(edition.py 의 data + compose.py 의 data["letter"])를 넣는다.

칸이 빌 때(사진·엽서·그래프를 못 만든 주)는 그 칸만 뺀다. 이미지 안 글자는 alt 에 같은 내용을 적는다(지침 9-3).
"""
from __future__ import annotations

from urllib.parse import quote
import html
import re
from datetime import datetime

from worker.weekly.letter import copy as K

SITE = "https://www.wewantpeace.live"
PAPER, INK, SUB, RULE, NIGHT = "#f3eee1", "#1c2127", "#4a4f55", "#cfc6b0", "#05080e"
NIGHT_INK, NIGHT_SUB = "#e9eef5", "#b9c2cc"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "-apple-system,'Segoe UI',Arial,sans-serif"
MONO = "'Courier New',Courier,Menlo,monospace"
SERIF_KO = "Georgia,AppleMyungjo,'Noto Serif KR',Batang,serif"
SANS_KO = "'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif"
TYPE = {
    "en": dict(serif=SERIF, sans=SANS, bf=SERIF, body=(17, 27), h1=(30, 35)),
    "ko": dict(serif=SERIF_KO, sans=SANS_KO, bf=SANS_KO, body=(16, 28), h1=(27, 35)),
}
# 영어·한국어 밖의 언어: 영어판 크기에 그 문자를 가진 시스템 서체를 뒤에 붙인다 (지침 9-3: 진짜 글자는 시스템 서체만)
_CJK = {"zh": "'PingFang SC','Microsoft YaHei','Noto Sans SC'", "ja": "'Hiragino Sans','Yu Gothic','Meiryo','Noto Sans JP'",
        "ar": "'Geeza Pro','Segoe UI','Tahoma','Noto Sans Arabic'"}
for _l in ("zh", "es", "ar", "pt", "fr", "ja", "ru", "id"):
    _x = _CJK.get(_l)
    TYPE[_l] = dict(serif=f"{SERIF},{_x}" if _x else SERIF, sans=f"{SANS},{_x}" if _x else SANS,
                    bf=(f"{SANS},{_x}" if _x else SERIF), body=(17, 28) if _x else (17, 27), h1=(28, 35) if _x else (30, 35))


def esc(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def _img(src, w, h, alt, cls="img", sans=SANS):
    return (f'<img class="{cls}" src="{esc(src)}" width="{w}" height="{h}" alt="{esc(alt)}" '
            f'style="display:block;width:{w}px;max-width:100%;height:auto;border:0;outline:none;font:14px {sans};color:{SUB}">')


def _bgi(src, pos):
    # 구김 겹침: 밑의 종이 타일이 비쳐 보이는 투명 PNG. 못 그리는 메일(Outlook)에선 그냥 생략됨
    return f"background-image:url({src});background-repeat:no-repeat;background-position:{pos};background-size:600px auto;" if src else ""


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?。])\s+", (text or "").strip()) if s]


def _period(t: str) -> str:
    t = (t or "").strip()
    return t if not t or t[-1] in ".!?。…" or t.endswith("다") else t + "."


def _first_sentence(text: str) -> str:
    s = _sentences(text)
    return s[0] if s else ""


_NAMES: dict = {}


def country(cc: str | None, lang: str) -> str:
    """나라 이름. 8개 언어는 그 호의 번역(data["letter"]["country_names"][언어])에서, 없으면 영어."""
    from worker.weekly.render import country as c
    if lang not in ("en", "ko"):
        return (_NAMES.get(lang) or {}).get(cc or "") or _en_name(cc)
    return _en_name(cc) if lang == "en" else c(cc, lang)


def _en_name(cc: str | None) -> str:
    """영어 나라 이름. clusterer 표(39곳)에 없으면 UCDP 수집기의 이름표(나라 이름 → 코드)를 뒤집어 쓴다."""
    from worker.weekly.render import country as c
    name = c(cc, "en")
    if cc and name == cc.upper():
        try:
            from worker.collector.ucdp_collector import _UCDP_COUNTRY_TO_ISO as M
        except Exception:
            M = {}
        inv = {v: k for k, v in M.items()}
        fix = {"KH": "Cambodia", "CD": "DR Congo", "MK": "North Macedonia", "MM": "Myanmar", "RU": "Russia", "YE": "Yemen"}
        return fix.get(cc.upper()) or inv.get(cc.upper(), name)
    return name


def story_url(cid: str, week: str, lang: str) -> str:
    from worker.weekly.render import story_url as u
    return u(cid, week, lang)


def web_url(week: str, lang: str) -> str:
    from worker.weekly.render import web_url as u
    return u(week, lang)


def _dt(iso: str | None) -> datetime | None:
    return datetime.fromisoformat(iso) if iso else None


def content(data: dict, lang: str) -> dict:
    """HTML 과 텍스트판이 같이 쓰는 글자들."""
    c = K.c(lang)
    L = data["letter"]
    no = L["no"]
    week = data["week_key"]
    asof = _dt(L["asof"])
    intro = (data.get("intro") or {}).get(lang) or {}
    stories = data.get("stories") or []
    lead = stories[0] if stories else None
    lsrc = L.get("lead") or {}
    nums = L.get("numbers") or {}
    out: dict = {"no": no, "week": week}

    out["subject"] = c["subject"].format(no=no, s=(intro.get("subject") or (lead or {}).get(lang, {}).get("headline") or "").strip())
    out["pre"] = intro.get("preheader") or ""
    out["top"] = c["top"].format(no=no)
    out["head"] = (c["head"].format(no=no), f"CABIN W1 · {K.head_date(asof, lang)}")
    out["stampline"] = c["stampline"]  # {m} 은 읽는 시간 계산 뒤에 채운다
    out["asof"] = K.asof(asof, lang)
    out["open"] = intro.get("intro") or ""
    out["three"] = [x for x in (intro.get("lines") or []) if x][:3]

    s, e = _dt(data["start"] + "T00:00:00+00:00"), asof
    if lang == "ko":
        a, b = f"{s.month}월 {s.day}일", f"{e.day}일" if s.month == e.month else f"{e.month}월 {e.day}일"
    elif lang != "en":
        a, b = f"{s:%Y-%m-%d}", f"{e:%Y-%m-%d}"
    else:
        a, b = f"{s.day} {s:%b}", f"{e.day} {e:%b}"
    out["nums_p"] = c["nums_p"].format(a=a, b=b, t=f"{asof:%H:%M}")
    out["nums"] = []
    if nums:
        out["nums"] = [
            (K.num(nums.get("reports", 0)), c["nums"][0], c["prev"].format(x=K.num(nums.get("reports_prev", 0)))),
            (K.num(nums.get("events", 0)), c["nums"][1], c["prev"].format(x=K.num(nums.get("events_prev", 0)))),
            (K.num(nums.get("verified", 0)), c["nums"][2], c["pool"].format(x=K.num(nums.get("pool", 0)))),
        ]

    out["lead"] = None
    if lead:
        t = lead.get(lang) or {}
        first_at = _dt(lead.get("first")) or asof
        # 시안은 사건이 난 마을(바리치)까지 적었다. 운영에는 사건 마을 이름이 없어서(엽서 도시는 가장 가까운 큰 도시일 뿐)
        # 틀린 곳을 적지 않도록 나라와 날짜만 쓴다. 편집자가 letter_override.place_{언어} 를 주면 넣는다
        place = L.get(f"place_{lang}")
        kick = [country(lead.get("cc"), lang)] + ([place] if place else []) + [K.day(first_at, lang)]
        what = _sentences(t.get("what") or "")
        half = max(1, (len(what) + 1) // 2)
        g = lsrc.get("graph")
        lo = {
            "url": story_url(lead["cluster_id"], week, lang),
            "kicker": " · ".join(x for x in kick if x).upper() if lang == "en" else " · ".join(x for x in kick if x),
            "h1": t.get("headline") or "", "deck": L.get(f"deck_{lang}") or "",
            "p1": " ".join(what[:half]), "p2": " ".join(what[half:]),
            "why": t.get("why") or "", "watch": t.get("watch") or "",
            "n": lead["n_sources"],
            "ver": (c["ver"][0].format(n=lead["n_sources"]),
                    c["ver"][1].format(name=lsrc["first"]["name"], t=f"{_dt(lsrc['first']['at']):%H:%M}") if lsrc.get("first") else ""),
            "outlets": lsrc.get("outlets") or [],
            "heads": lsrc.get("heads") or [],
            "heads_note": L.get(f"heads_note_{lang}") or "",
            "photo": (L.get("photos") or {}).get(lead["cluster_id"]),
            "graph": g,
        }
        if g:
            ds = [datetime.fromisoformat(x) for x in g["dates"]]
            pts = ", ".join(f"{(f'{d.month}/{d.day}' if lang == 'ko' else f'{d.day} {d:%b}')} {K.num(n)}" for d, n in zip(ds, g["counts"]))
            lo["graph_alt"] = c["graph_alt"].format(a=K.day(ds[0], lang), b=K.day(ds[-1], lang), pts=pts, n=K.num(sum(g["counts"])))
        dd = f"{asof.day} {asof:%B} {asof.year}" if lang == "en" else f"{asof:%Y.%m.%d}"
        lo["stamp_alt"] = c["stamp_alt"].format(n=lead["n_sources"], d=dd)
        out["lead"] = lo

    pc = L.get("postcard")
    out["postcard"] = None
    if pc:
        from worker.weekly.letter.bake import postcard_L
        pl = postcard_L(pc, lang)
        nid = pc["nasa_id"].upper()
        out["postcard"] = {"alt": c["pc_alt"].format(place=pl["_place"], nid=nid, date=pl["_date"], msg=pl["msg"]),
                           "credit_en": f"{pc['place_en']} from the ISS: NASA {nid}, public domain",
                           "credit_ko": f"국제우주정거장에서 본 {pc['place_ko']}: NASA {nid}, 공공 저작물",
                           "url": pc["url"]}
        out["postcard"][f"credit_{lang}"] = out["postcard"].get(f"credit_{lang}") or f"{pl['_place']}, ISS: NASA {nid}, {c['pc_pd']}"

    photos = L.get("photos") or {}
    brief = []
    small_left = 2
    for st in stories[1:5]:
        t = st.get(lang) or {}
        text = _first_sentence(t.get("what") or "") or t.get("headline") or ""
        ph = photos.get(st["cluster_id"]) if small_left else None
        if ph:
            small_left -= 1
        brief.append({"label": f"{country(st.get('cc'), lang)}." if st.get("cc") else "", "text": text,
                      "n": K.outlets(st["n_sources"], lang), "url": story_url(st["cluster_id"], week, lang), "photo": ph})
    for a in (data.get("also") or [])[: max(0, 5 - len(brief))]:
        brief.append({"label": f"{country(a.get('cc'), lang)}." if a.get("cc") else "",
                      "text": _period((a.get(lang) or {}).get("headline") or (a.get("en") or {}).get("headline") or ""),
                      "n": K.outlets(a["n_sources"], lang), "url": story_url(a["cluster_id"], week, lang), "photo": None})
    out["brief"] = [b for b in brief if b["text"]]

    nexts = []
    for st in stories[1:3] + stories[:1]:
        w = (st.get(lang) or {}).get("watch")
        if w:
            nexts.append((f"{country(st.get('cc'), lang)}." if st.get("cc") else "", w, K.outlets(st["n_sources"], lang)))
    out["nexts"] = nexts
    out["more"] = c["more"].format(n=K.num(nums.get("verified", 0))) if nums.get("verified") else ""

    credits = []
    used = [out["lead"]["photo"]] if out["lead"] and out["lead"]["photo"] else []
    used += [b["photo"] for b in out["brief"] if b["photo"]]
    for ph in used:
        credits.append((ph.get(f"credit_{lang}") or ph.get("credit_en") or "", ph.get("url") or ""))
    if out["postcard"]:
        credits.insert(len(used[:1]), (out["postcard"][f"credit_{lang}"], out["postcard"]["url"]))
    out["credits"] = [x for x in credits if x[0]]
    out["plate"] = c["plate"].format(no=no, d=f"{asof:%Y-%m-%d}")
    out["ps"] = L.get(f"ps_{lang}") or c["ps"]
    return out


def text_version(data: dict, lang: str, k: dict, links: dict) -> str:
    c = K.c(lang)
    L = [k["subject"], k["stampline"].format(m=k.get("_min", 1), asof=k["asof"]), "", links["dear_alt"], ""]
    if k["open"]:
        L += [k["open"], ""]
    if k["three"]:
        L += [c["three_t"]] + [f"{i + 1}. {t}" for i, t in enumerate(k["three"])] + [""]
    if k["nums"]:
        L += [f"{c['nums_t']} ({k['nums_p']})"] + [f"- {v} {l} ({n})" for v, l, n in k["nums"]] + [""]
    lo = k["lead"]
    if lo:
        L += [lo["kicker"], lo["h1"], ""]
        L += [x for x in (lo["p1"], f"{c['whym']} {lo['why']}" if lo["why"] else "", lo["p2"],
                           f"{c['watch']} {lo['watch']}" if lo["watch"] else "") if x]
        L += ["", f"{lo['ver'][0]} {lo['ver'][1]}".strip()]
        L += [f"- {o['name']}: {o['url']}" for o in lo["outlets"]]
        if lo["heads"]:
            L += ["", c["heads_t"], c["heads_p"].format(k=len(lo["heads"]), n=lo["n"])]
            for h in lo["heads"]:
                tko = f" ({c['translated']}: {h[f'title_{lang}']})" if lang != "en" and h.get(f"title_{lang}") else ""
                L += [f"- {h['outlet']}, {_dt(h['at']):%H:%M} UTC: \"{h['title']}\"{tko}", f"  {h['url']}"]
            if lo["heads_note"]:
                L += [lo["heads_note"]]
        L += ["", f"{c['btn']}: {lo['url']}"]
    if k["postcard"]:
        L += ["", c["pc_t"], c["pc_p"], k["postcard"]["alt"]]
    if k["brief"]:
        L += ["", c["also"]] + [f"- {b['label']} {b['text']} ({b['n']})".replace("-  ", "- ") for b in k["brief"]]
        if k["more"]:
            L += [f"{k['more']}: {web_url(k['week'], lang)}"]
    if k["nexts"]:
        L += ["", c["next_t"]] + [f"- {x} {y} ({n})" for x, y, n in k["nexts"]]
    L += ["", html.unescape(re.sub(r"</?b>", "", c["define"])), "", c["sign_alt"], k["ps"], ""]
    if k["credits"]:
        L += [c["credit_t"]] + [f"- {t}: {u}" for t, u in k["credits"]]
    L += [c["credit_n"], "", links["why"]]
    L += [f"{c['links'][0]}: {links['settings']}", f"{c['links'][1]}: {links['unsubscribe']}",
          f"{c['links'][2]}: {links['forward']}", f"{c['links'][3]}: {links['switch']}",
          f"{c['links'][4]}: {links['report']}"]
    return "\n".join(L) + "\n"


def reading_minutes(text: str, lang: str) -> int:
    t = re.sub(r"https?://\S+", "", text)
    n = len(t.split()) / 230 if lang == "en" else len(re.sub(r"\s", "", t)) / 500
    return max(1, round(n))


def render_letter(data: dict, lang: str, *, name: str = "", personal: dict | None = None,
                  unsubscribe_url: str | None = None, switch_url: str | None = None,
                  subscriber: bool = False, feedback_token: str = "") -> dict:
    """{subject, preheader, html, text}. personal = bake.recipient_images 의 {env, dear} (없으면 호 공용판)."""
    from worker.weekly.letter import translate as TR
    K.use(data)
    if lang in TR.EXTRA:
        if not ((data.get("letter") or {}).get("i18n") or {}).get(lang):
            lang = "en"  # 이번 호 번역이 없으면 영어판
        else:
            data = TR.apply(data, lang)
    _NAMES.clear()
    _NAMES.update((data.get("letter") or {}).get("country_names") or {})
    c = K.c(lang)
    T = TYPE[lang]
    rtl = lang in TR.RTL
    dir_attr = ' dir="rtl"' if rtl else ""
    s, sans, bf = T["serif"], T["sans"], T["bf"]
    bs, bl = T["body"]
    hs, hl = T["h1"]
    keep = "word-break:keep-all;" if lang == "ko" else ""
    imgs = ((data["letter"].get("img") or {}).get(lang) or {}).copy()
    st = (data["letter"].get("img") or {}).get("static") or {}
    personal = personal or {}
    imgs.update({k: v for k, v in personal.items() if v})
    k = content(data, lang)
    week = k["week"]
    view = web_url(week, lang)
    other = "en" if lang == "ko" else "ko"
    links = {
        "settings": f"{SITE}/settings?ref=weekly",
        "unsubscribe": unsubscribe_url or f"{SITE}/settings?ref=weekly",
        "forward": view,
        "switch": switch_url or web_url(week, other),
        "report": f"mailto:hello@wewantpeace.live?subject={quote('Weekly ' + week + ': error or source')}",  # 사이트에 /contact 페이지가 없어 404 였음
        "why": c["why_sub"] if subscriber else c["why"],
    }
    first = K.first_name(name, lang) if personal else None
    links["dear_alt"] = c["dear"].format(name=first) if first else c["dear_none"]
    to = None
    if personal:
        from worker.weekly.letter.bake import env_to
        to = env_to(name, lang)
    pm = " ".join(K.postmark(_dt(data["letter"]["asof"]), lang))
    env_alt = c["env_alt"].format(pm=pm, to=to or c["reader"])

    txt = text_version(data, lang, k, links)
    k["_min"] = reading_minutes(txt, lang)
    txt = text_version(data, lang, k, links)

    a = lambda u, t, col=INK: f'<a href="{esc(u)}" style="color:{col};text-decoration:underline">{esc(t)}</a>'
    P = "padding-left:24px;padding-right:24px"
    h2 = lambda t: f'<div style="font:bold 21px/26px {s};color:{INK};{keep}">{esc(t)}</div>'
    sub = lambda t: f'<div style="margin-top:4px;font:14px/21px {sans};color:{SUB};{keep}">{esc(t)}</div>'
    img = lambda src, w, h, alt, cls="img": _img(src, w, h, alt, cls, sans)
    paper_bg = f"background:{PAPER} url({st['paper']})" if st.get("paper") else f"background:{PAPER}"
    stars_bg = f"background:{NIGHT} url({st['stars']})" if st.get("stars") else f"background:{NIGHT}"
    crease = (f'<tr><td style="padding:{{p}};line-height:0">{img(st["crease"], 600, 10, "")}</td></tr>'
              if st.get("crease") else '<tr><td style="padding:{p};line-height:0"></td></tr>')
    strip = (f'<tr><td style="padding:0;line-height:0">{img(imgs["strip"], 600, 12, "")}</td></tr>' if imgs.get("strip") else "")

    rows: list[str] = []
    R = rows.append

    # 맨 위 줄
    R(f"""<tr><td class="px" style="padding:16px 24px 12px">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td style="font:12px/16px {sans};color:{NIGHT_SUB}">{esc(k['top'])}</td>
  <td align="right" style="font:12px/16px {sans};color:{NIGHT_SUB}">{a(view, c['view'], NIGHT_SUB)} &nbsp;·&nbsp; {a(links['switch'], c['switch'], NIGHT_SUB)}</td>
 </tr></table>
</td></tr>""")
    # 봉투
    if imgs.get("env"):
        R(f'<tr><td style="padding:0;line-height:0"><a href="{esc(view)}">{img(imgs["env"], 600, 292, env_alt)}</a></td></tr>')

    paper: list[str] = []
    W = paper.append
    if strip:
        W(strip)
    dear = (f'<div style="padding:18px 0 0;line-height:0">{img(imgs["dear"], 290, 40, links["dear_alt"], cls="")}</div>' if imgs.get("dear")
            else f'<div style="padding:18px 0 0;font:italic 22px/28px {s};color:{INK}">{esc(links["dear_alt"])}</div>')
    logo = (img(st["logo-dark"], 170, 32, "WeWantPeace", cls="") if st.get("logo-dark")
            else f'<span style="font:bold 20px/32px {SERIF};color:{INK}">WeWantPeace</span>')
    W(f"""<tr><td class="px" style="padding:22px 24px 0;{_bgi(st.get('crumple-tr'), 'right top')}">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-bottom:3px double {INK}"><tr>
  <td valign="bottom" style="padding:0 0 12px"><a href="{SITE}">{logo}</a></td>
  <td class="hd2" valign="bottom" align="right" style="padding:0 0 12px;font:bold 11px/16px {MONO};letter-spacing:.08em;color:{INK}">{esc(k['head'][0])}<br><span style="font-weight:normal;color:{SUB}">{esc(k['head'][1])}</span></td>
 </tr></table>
 <div style="padding:8px 0 0;font:12px/16px {MONO};color:{SUB};{keep}">{esc(k['stampline'].format(m=k['_min'], asof=k['asof']))}</div>
 {dear}
 {f'<div style="padding:12px 0 0;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{esc(k["open"])}</div>' if k['open'] else ''}
</td></tr>""")
    if k["three"]:
        three = "".join(
            f'<tr><td valign="top" width="26" style="width:26px;font:bold 14px/24px {MONO};color:{SUB}">{i + 1}.</td>'
            f'<td style="font:15px/24px {sans};color:{INK};{keep}">{esc(t)}</td></tr>' for i, t in enumerate(k["three"]))
        W(f"""<tr><td class="px" style="padding:18px 24px 0">
 <div style="font:bold 11px/15px {MONO};letter-spacing:.08em;color:{INK};{keep}">{esc(c['three_t'])}</div>
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:6px">{three}</table>
</td></tr>""")
    if k["nums"]:
        nums = "".join(
            f'<td class="nm" width="33%" valign="top" style="width:33%;padding:12px 8px 10px;{"border-left:1px solid " + RULE + ";" if i else ""}">'
            f'<div class="nmb" style="font:bold 26px/30px {MONO};color:{INK};white-space:nowrap">{esc(v)}</div>'
            f'<div style="margin-top:4px;font:bold 13px/17px {sans};color:{INK};{keep}">{esc(l)}</div>'
            f'<div style="margin-top:2px;font:12px/16px {MONO};color:{SUB};{keep}">{esc(n)}</div></td>'
            for i, (v, l, n) in enumerate(k["nums"]))
        W(f"""<tr><td class="px" style="padding:22px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-top:1px solid {INK};border-bottom:1px solid {INK}">
  <tr><td colspan="3" style="padding:9px 0 0;font:bold 11px/15px {MONO};letter-spacing:.08em;color:{INK};{keep}">{esc(c['nums_t'])} <span style="font-weight:normal;color:{SUB};white-space:nowrap">· {esc(k['nums_p'])}</span></td></tr>
  <tr>{nums}</tr>
 </table>
</td></tr>""")

    lo = k["lead"]
    if lo:
        W(f"""<tr><td class="px" style="padding:28px 24px 0">
 <div style="font:bold 12px/16px {MONO};letter-spacing:.1em;color:{SUB}">{esc(lo['kicker'])}</div>
 <h1 class="h1" style="margin:8px 0 0;font:bold {hs}px/{hl}px {s};color:{INK};letter-spacing:-.01em;{keep}">{esc(lo['h1'])}</h1>
 {f'<p style="margin:10px 0 0;font:italic {bs}px/{bl - 2}px {s};color:{SUB};{keep}">{esc(lo["deck"])}</p>' if lo['deck'] else ''}
</td></tr>""")
        if lo["photo"] and imgs.get("photo"):
            ph = lo["photo"]
            alt = " ".join(x for x in (ph.get(f"title_{lang}") or ph.get("title_en"), ph.get(f"credit_{lang}") or ph.get("credit_en"),
                                       ph.get(f"hand_{lang}")) if x)
            W(f'<tr><td class="px" style="padding:12px 24px 0;line-height:0"><a href="{esc(lo["url"])}">{img(imgs["photo"], 552, 530, alt)}</a></td></tr>')
        body1 = esc(lo["p1"]) + (f'\n <p style="margin:12px 0 0"><b>{esc(c["whym"])}</b> {esc(lo["why"])}</p>' if lo["why"] else "")
        W(f'<tr><td class="px" style="padding:{"4px" if lo["photo"] else "14px"} 24px 0;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{body1}</td></tr>')
        W(crease.format(p="14px 0 0"))
        left = ((f'<p style="margin:0 0 14px">{esc(lo["p2"])}</p>' if lo["p2"] else "")
                + (f'<p style="margin:0"><b>{esc(c["watch"])}</b> {esc(lo["watch"])}</p>' if lo["watch"] else ""))
        graph = (f'<td class="col" valign="top" width="244" style="width:244px;line-height:0"><div class="gph" style="width:244px">'
                 f'{img(imgs["graph"], 244, 280, lo.get("graph_alt", ""), cls="")}</div></td>') if lo["graph"] and imgs.get("graph") else ""
        if left or graph:
            W(f"""<tr><td class="px" style="padding:8px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td class="col" valign="top" style="padding-right:18px;font:{bs}px/{bl}px {bf};color:{INK};{keep}">
   {left}
  </td>
  {graph}
 </tr></table>
</td></tr>""")
        srcs = " &nbsp;·&nbsp; ".join(a(o["url"], o["name"]) for o in lo["outlets"])
        stamp = (f'<td class="col" valign="middle" width="196" style="width:196px;line-height:0">{img(imgs["stampv"], 196, 104, lo["stamp_alt"], cls="")}</td>'
                 if imgs.get("stampv") else "")
        W(f"""<tr><td class="px" style="padding:14px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  {stamp}
  <td class="col" valign="middle" style="padding-left:{12 if stamp else 0}px;font:15px/23px {sans};color:{INK};{keep}">
   <b>{esc(lo['ver'][0])}</b> <span style="color:{SUB}">{esc(lo['ver'][1])}</span>{('<br>' + f'<span style="color:{SUB}">{esc(c["read"])}</span> ' + srcs) if srcs else ''}
  </td>
 </tr></table>
</td></tr>""")
        if lo["heads"]:
            heads = "".join(
                f'<tr><td style="padding:0 0 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
                f'bgcolor="{"#f8f5ec" if i % 2 == 0 else "#efe9da"}" style="background:{"#f8f5ec" if i % 2 == 0 else "#efe9da"};border:1px solid #d6ccb4;border-bottom-color:#c4b99e"><tr>'
                f'<td style="padding:10px 14px 11px">'
                f'<div style="font:bold 11px/15px {MONO};letter-spacing:.06em;color:{SUB};{keep}">{esc(h["outlet"])} · '
                f'<span style="white-space:nowrap">{_dt(h["at"]):%H:%M} UTC</span></div>'
                f'<div style="margin-top:3px;font:bold 17px/23px {SERIF};color:{INK}"><a href="{esc(h["url"])}" style="color:{INK};text-decoration:none">“{esc(h["title"])}”</a></div>'
                + (f'<div style="margin-top:2px;font:14px/20px {sans};color:{SUB};{keep}">{esc(c["translated"]) + ": " if c["translated"] else ""}{esc(h[f"title_{lang}"])}</div>'
                   if lang != "en" and h.get(f"title_{lang}") else "")
                + '</td></tr></table></td></tr>'
                for i, h in enumerate(lo["heads"]))
            note = (f'<div style="margin-top:4px;font:italic {bs}px/{bl}px {s};color:{INK};{keep}">{esc(lo["heads_note"])}</div>'
                    if lo["heads_note"] else "")
            W(f"""<tr><td class="px" style="padding:26px 24px 0">
 {h2(c['heads_t'])}{sub(c['heads_p'].format(k=len(lo['heads']), n=lo['n']))}
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px">{heads}</table>
 {note}
</td></tr>""")
        W(f"""<tr><td class="px" style="padding:18px 24px 28px">
 <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{INK}" style="background:{INK};border-radius:2px">
  <a href="{esc(lo['url'])}" style="display:inline-block;padding:13px 22px;font:bold 15px/20px {sans};color:{PAPER};text-decoration:none">{esc(c['btn'])} &rarr;</a>
 </td></tr></table>
</td></tr>""")

    if k["postcard"] and imgs.get("postcard"):
        W(crease.format(p="0"))
        W(f'<tr><td class="px" style="padding:20px 24px 0">{h2(c["pc_t"])}{sub(c["pc_p"])}</td></tr>')
        W(f'<tr><td class="px" style="padding:8px 24px 0;line-height:0">{img(imgs["postcard"], 552, 338, k["postcard"]["alt"])}</td></tr>')

    if k["brief"]:
        small_ids = iter([x for x in ("polaIL", "printTX") if imgs.get(x)])
        rows_b = []
        for b in k["brief"]:
            label = f"<b>{esc(b['label'])}</b> " if b["label"] else ""
            text = (f'{label}{esc(b["text"])} '
                    f'<span style="font:13px/{bl}px {MONO};color:{SUB};white-space:nowrap">{esc(b["n"])}</span>')
            pid = next(small_ids, None) if b["photo"] else None
            if not pid:
                rows_b.append(f'<tr><td style="padding:12px 0;border-top:1px dashed {RULE};font:{bs}px/{bl}px {bf};color:{INK};{keep}">{text}</td></tr>')
                continue
            w, h = (140, 172) if pid == "polaIL" else (170, 148)
            ph = b["photo"]
            rows_b.append(
                f'<tr><td style="padding:12px 0;border-top:1px dashed {RULE}">'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td class="ph" valign="top" width="{w}" style="width:{w}px;line-height:0">{img(imgs[pid], w, h, ph.get(f"title_{lang}") or ph.get("title_en") or "", cls="phi")}</td>'
                f'<td valign="top" style="padding-left:16px;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{text}'
                f'<div style="margin-top:8px;font:12px/17px {sans};color:{SUB};{keep}">{esc(ph.get(f"credit_{lang}") or ph.get("credit_en") or "")}</div></td>'
                f'</tr></table></td></tr>')
        more = (f'<tr><td style="padding:12px 0 0;border-top:1px dashed {RULE};font:bold 15px/20px {sans}">{a(view + "#all", k["more"])}</td></tr>'
                if k["more"] else "")
        W(f"""<tr><td class="px" style="padding:22px 24px 0;{_bgi(st.get('crumple-r'), 'right center')}">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-top:3px double {INK}">
  <tr><td style="padding:16px 0 6px">{h2(c['also'])}</td></tr>
  {''.join(rows_b)}
  {more}
 </table>
</td></tr>""")

    if k["nexts"]:
        nexts = "".join(
            f'<tr><td style="padding:0 16px 0 18px;font:{bs}px/28px {bf};color:{INK};{keep}">'
            f'<b>{esc(x)}</b> {esc(y)} <span style="font:13px/28px {MONO};color:{SUB};white-space:nowrap">{esc(n)}</span></td></tr>'
            for x, y, n in k["nexts"])
        ruled = f" url({st['ruled']})" if st.get("ruled") else ""
        W(f"""<tr><td class="px" style="padding:26px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#fbfaf4"
  style="background:#fbfaf4{ruled};border:1px solid #d8d0bc;border-right-color:#c9bfa6;border-bottom-color:#bfb498">
  <tr><td bgcolor="#fbfaf4" style="padding:10px 16px 6px 18px;height:24px;background:#fbfaf4;border-bottom:2px solid #d9938a;font:bold 18px/24px {s};color:{INK};{keep}">{esc(c['next_t'])}</td></tr>
  <tr><td style="height:14px;line-height:14px;font-size:0">&nbsp;</td></tr>
  {nexts}
  <tr><td style="height:12px;line-height:12px;font-size:0">&nbsp;</td></tr>
 </table>
</td></tr>""")
    W(f'<tr><td class="px" style="padding:14px 24px 0;font:13px/20px {sans};color:{SUB};{keep}">{c["define"]}</td></tr>')

    W(crease.format(p="22px 0 0"))
    credits = "".join(f'<div style="font:12px/18px {sans};color:{SUB};{keep}">{a(u, t, SUB) if u else esc(t)}</div>' for t, u in k["credits"])
    sign = (f'<div style="line-height:0">{img(imgs["sign"], 270, 99, c["sign_alt"], cls="")}</div>' if imgs.get("sign")
            else f'<div style="font:italic 20px/28px {s};color:{INK}">{esc(c["sign_alt"])}</div>')
    ps = (f'<div style="padding:18px 0 18px;line-height:0">{img(imgs["ps"], 552, 96, k["ps"])}</div>' if imgs.get("ps")
          else f'<div style="padding:18px 0 18px;font:italic {bs}px/{bl}px {s};color:{INK};{keep}">{esc(k["ps"])}</div>')
    W(f"""<tr><td class="px" style="padding:14px 24px 18px;{_bgi(st.get('crumple-bl'), 'left bottom')}">
 {sign}
 <div style="padding:2px 0 0;font:12px/18px {MONO};letter-spacing:.06em;color:{SUB}">{esc(c['from_line'])}</div>
 {ps}
 {f'<div style="font:bold 11px/16px {MONO};letter-spacing:.08em;color:{INK}">{esc(c["credit_t"])}</div>' if credits else ''}
 {credits}
 <div style="margin-top:6px;font:12px/18px {sans};color:{SUB};{keep}">{esc(c['credit_n'])}</div>
</td></tr>""")
    if strip:
        W(strip)

    R(f"""<tr><td style="padding:10px 0 0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}"{f' background="{esc(st["paper"])}"' if st.get("paper") else ''}
 style="{paper_bg};border-right:1px solid #b9ae94;border-bottom:2px solid #a89c80"{dir_attr}>
{chr(10).join(paper)}
</table>
</td></tr>""")

    foot = [(links["settings"], c["links"][0]), (links["unsubscribe"], c["links"][1]), (links["forward"], c["links"][2]),
            (links["switch"], c["links"][3]), (links["report"], c["links"][4])]
    flinks = " &nbsp;·&nbsp; ".join(f'<span style="white-space:nowrap">{a(u, t, NIGHT_INK)}</span>' for u, t in foot)
    R(f"""<tr><td class="px" style="padding:26px 24px 30px">
 <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="border:1px solid #4a535d;padding:7px 11px;font:bold 11px/14px {MONO};letter-spacing:.1em;color:#c9d1da">{esc(k['plate'])}</td></tr></table>
 <p style="margin:16px 0 0;font:13px/20px {sans};color:{NIGHT_SUB};{keep}">{esc(links['why'])}</p>
 <p style="margin:10px 0 0;font:13px/22px {sans};color:{NIGHT_INK};{keep}">{flinks}</p>
 <p style="margin:18px 0 0;font:12px/18px {sans};color:#8f99a3">WeWantPeace · wewantpeace.live</p>
</td></tr>""")

    body_bg = stars_bg
    stars_attr = f' background="{esc(st["stars"])}"' if st.get("stars") else ""
    doc = f"""<!doctype html>
<html lang="{lang}"{dir_attr} xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>{esc(k['subject'])}</title>
<style>
@media (max-width:620px){{
 .w{{width:100%!important}} .px{{padding-left:16px!important;padding-right:16px!important}}
 .h1{{font-size:25px!important;line-height:31px!important}}
 .col{{display:block!important;width:100%!important;padding:0!important}}
 .gph{{margin:4px auto 0!important;width:220px!important}}
 .img{{width:100%!important;height:auto!important}}
 .hd2{{display:none!important}}
 .nm{{padding:10px 4px 8px!important}} .nmb{{font-size:21px!important;line-height:25px!important}}
 .ph{{width:112px!important}} .phi{{width:112px!important;height:auto!important}}
}}
</style>
</head>
<body style="margin:0;padding:0;{body_bg};-webkit-text-size-adjust:100%">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:{NIGHT}">{esc(k['pre'])}&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{NIGHT}"{stars_attr} style="{stars_bg}">
<tr><td align="center" style="padding:0 0 24px">
<table role="presentation" class="w" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px">
{chr(10).join(rows)}
</table>
</td></tr>
</table>
</body>
</html>
"""
    return {"subject": k["subject"], "preheader": k["pre"], "html": doc, "text": txt, "lang": lang}
