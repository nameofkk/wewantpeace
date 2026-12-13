"""매일판 메일 HTML·텍스트 + 주간판과 같이 쓰는 줄(순위 변화·정정 기록).

생김새는 주간판(worker/weekly/render.py)의 글자 체계·색·표 레이아웃을 그대로 따른다
(영어 NYT The Morning, 한국어 뉴닉 실측). 매일판은 짧아야 해서 사진·지도·차트는 없다.
끝에 "You're caught up" 으로 끝을 알려 준다 (PRD 7장 "끝이 있는 브리핑").
"""
from __future__ import annotations

from datetime import datetime

from worker.weekly.render import (
    ACCENT, API, BODY, GRAY, INK, SANS_EN, SANS_KO, SITE, TYPE,
    _bullets, _hair, _label, _row, country, esc,
)

T = {
    "en": {
        "title": "The Daily Brief", "today": "TODAY'S CHANGES", "yours": "COUNTRIES YOU FOLLOW",
        "corr": "CORRECTIONS", "moves": "VERIFIED REPORTING: BIGGEST MOVES IN 30 DAYS",
        "worse": "Rising", "ease": "Easing",
        "verified": "verified", "unverified": "not yet verified",
        "sources": "{n} independent sources", "source1": "1 source",
        "n_today": "{n} reports in the last 24 hours", "n_today1": "1 report in the last 24 hours",
        "quiet": "No new reports in the last 24 hours.",
        "rank": "#{rank} in verified reporting", "rank_was": "#{was} 30 days ago",
        "dir": {"worse": "more reporting than usual", "ease": "less reporting than usual", "flat": "about usual"},
        "f_title": "Headline corrected", "f_topic": "Category changed", "f_severity": "Importance adjusted",
        "f_country_code": "Country corrected", "f_location": "Location corrected",
        "f_independent_sources": "Outlet count corrected", "f_is_verified": "Verification changed",
        "done": "You're caught up.", "next": "Next edition tomorrow morning.",
        "how": "How we choose:",
        "how_body": "Stories here were reported by at least three independent outlets in the last 24 hours, one per country. "
                    "We don't give countries a score; they are ranked by how many independent outlets confirmed their changes in the last seven days.",
        "why_get": "You get this because you turned on the daily edition (WeWantPeace Pro).",
        "settings": "Email settings", "unsub": "Turn off the daily edition",
        "intro": "Here's what changed in the last 24 hours.",
    },
    "ko": {
        "title": "매일판", "today": "오늘 바뀐 것", "yours": "내가 팔로우한 나라",
        "corr": "정정", "moves": "확인 보도 순위: 30일 동안 크게 움직인 나라",
        "worse": "높아짐", "ease": "누그러짐",
        "verified": "확인됨", "unverified": "미확인",
        "sources": "독립 출처 {n}곳", "source1": "출처 1곳",
        "n_today": "24시간 동안 {n}건", "n_today1": "24시간 동안 1건",
        "quiet": "24시간 동안 새 소식이 없어요.",
        "rank": "확인 보도 {rank}위", "rank_was": "30일 전 {was}위",
        "dir": {"worse": "평소보다 보도 많음", "ease": "평소보다 보도 적음", "flat": "평소 수준"},
        "f_title": "제목 정정", "f_topic": "분류 변경", "f_severity": "중요도 조정",
        "f_country_code": "나라 정정", "f_location": "위치 정정",
        "f_independent_sources": "매체 수 정정", "f_is_verified": "확인 상태 변경",
        "done": "오늘 소식은 여기까지예요.", "next": "내일 아침에 또 보내드려요.",
        "how": "고르는 방법.",
        "how_body": "지난 24시간 동안 서로 다른 매체 3곳 이상이 보도한 사건만, 나라마다 1건씩 실어요. "
                    "나라에 점수를 매기지 않고, 지난 7일 동안 그 나라 소식을 확인한 독립 매체 수로 순위를 정해요.",
        "why_get": "매일판 받기를 켜셔서 보내드려요 (WeWantPeace Pro).",
        "settings": "메일 설정", "unsub": "매일판 끄기",
        "intro": "지난 24시간 동안 바뀐 것을 모았어요.",
    },
}

_WD_KO = ["월", "화", "수", "목", "금", "토", "일"]


def daily_story_url(cluster_id: str, date: str, lang: str) -> str:
    return (f"{SITE}/issues/{cluster_id}?ref=daily&utm_source=newsletter&utm_medium=email"
            f"&utm_campaign=daily-{date}&lang={lang}")


def issue_date(date: str, lang: str) -> str:
    d = datetime.fromisoformat(date)
    if lang == "ko":
        return f"{d:%Y.%m.%d}. {_WD_KO[d.weekday()]}요일"
    return f"{d:%A}, {d:%B} {d.day}, {d.year}"


def source_label(it: dict, lang: str) -> str:
    t = T[lang]
    n = it.get("n_sources") or 1
    src = t["sources"].format(n=n) if n > 1 else t["source1"]
    return f'{src} · {t["verified"] if it.get("verified") else t["unverified"]}'


def rank_line(r: dict | None, lang: str, *, direction: bool = True) -> str:
    """'확인 보도 3위 (30일 전 7위) · 평소보다 보도 많음' — 점수 숫자는 없다. 순위가 없으면 빈 문자열."""
    if not r or not r.get("rank"):
        return ""
    t = T[lang]
    line = t["rank"].format(rank=r["rank"])
    if r.get("rank_30d_ago"):
        line += f' ({t["rank_was"].format(was=r["rank_30d_ago"])})'
    if not direction:
        return line
    return f'{line} · {t["dir"].get(r.get("direction") or "flat", t["dir"]["flat"])}'


def _corr_value(c: dict, key: str, lang: str) -> str:
    """정정 전·후 값. 확인 상태는 화면 단어로, 나라는 나라 이름으로 바꾼다."""
    v = c.get(key) or ""
    field = c.get("field")
    if field == "is_verified":
        return T[lang]["verified"] if v == "verified" else T[lang]["unverified"]
    if field == "country_code":
        return country(v, lang) or v
    return v


def correction_line(c: dict, lang: str) -> str:
    """정정 한 줄 (HTML). 제목·분류는 고치기 전→후, 중요도(0~100 점수)는 값 없이 '조정'만."""
    t = T[lang]
    field = c.get("field") or ""
    label = t.get(f"f_{field}", t["f_title"])
    where = country(c.get("country_code"), lang)
    head = f'<b style="color:{INK};">{esc(label)}{" · " + esc(where) if where else ""}:</b> '
    if c.get("before") and c.get("after"):
        body = f'{esc(_corr_value(c, "before", lang))} → {esc(_corr_value(c, "after", lang))}'
    else:
        body = esc(c.get("title") or "")
    if c.get("issue_id"):
        body = f'<a href="{esc(SITE)}/issues/{esc(c["issue_id"])}" style="color:{BODY};text-decoration:underline;">{body}</a>'
    return head + body


def correction_text(c: dict, lang: str) -> str:
    t = T[lang]
    label = t.get(f"f_{c.get('field') or ''}", t["f_title"])
    if c.get("before") and c.get("after"):
        return f"{label}: {_corr_value(c, 'before', lang)} → {_corr_value(c, 'after', lang)}"
    return f"{label}: {c.get('title') or ''}"


def moves_lines(moves: dict | None, lang: str) -> list[str]:
    """주간판 '30일 동안 크게 움직인 나라' 칸의 줄들 (HTML)."""
    if not moves:
        return []
    t = T[lang]
    out = []
    for direction in ("worse", "ease"):
        for m in moves.get(direction) or []:
            out.append(f'<b style="color:{INK};">{esc(t[direction])} · {esc(country(m["cc"], lang))}:</b> '
                       f'{esc(rank_line(m, lang, direction=False))}')
    return out


def render_daily(data: dict, lang: str, *, follow: list[str] | None = None,
                 unsubscribe_url: str | None = None, settings_url: str | None = None) -> dict:
    """{subject, preheader, html, text}. follow=이 사람이 팔로우한 나라 (없으면 칸 생략)."""
    t = T[lang]
    ty = TYPE[lang]
    pad = ty["pad"]
    date = data["date"]
    stories = data.get("stories") or []
    sans = SANS_EN if lang == "en" else SANS_KO
    fs, lh = ty["body"]

    mast = (_hair() +
            f'<div style="text-align:center;padding:18px 0 4px;font-family:{SANS_EN};font-size:12px;line-height:16px;'
            f'letter-spacing:.18em;font-weight:700;color:{ACCENT};">WEWANTPEACE</div>'
            f'<div style="text-align:center;font-family:{ty["font"]};font-size:{ty["title"]}px;line-height:{ty["title"] + 6}px;'
            f'font-weight:700;color:{INK};">{esc(t["title"])}</div>'
            f'<div style="text-align:center;padding:8px 0 16px;font-family:{ty["font"]};font-size:12px;line-height:16px;color:{BODY};">'
            f'{esc(issue_date(date, lang))}</div>' + _hair())
    intro = (f'<p style="margin:16px 0 0;font-family:{ty["font"]};font-size:{fs}px;line-height:{lh}px;color:{BODY};'
             f'word-break:keep-all;">{esc(t["intro"])}</p>')

    # 오늘 바뀐 것 — 번호 + 제목 링크 + 나라 · 출처 수 · 확인 라벨
    rows = []
    for k, s in enumerate(stories, 1):
        u = daily_story_url(s["cluster_id"], date, lang)
        meta = " · ".join(x for x in (country(s.get("cc"), lang), source_label(s, lang)) if x)
        rows.append(
            f'<tr><td valign="top" style="width:26px;font-family:{ty["font"]};font-size:{fs}px;line-height:{lh}px;'
            f'color:{ACCENT};font-weight:700;">{k}.</td>'
            f'<td style="font-family:{ty["font"]};font-size:{fs}px;line-height:{lh}px;color:{INK};padding-bottom:14px;word-break:keep-all;">'
            f'<a href="{esc(u)}" style="color:{INK};text-decoration:none;font-weight:700;">{esc(s[lang]["headline"])}</a>'
            f'<br><span style="font-family:{ty["label"]};font-size:13px;line-height:19px;color:{GRAY};">{esc(meta)}</span></td></tr>')
    today = (_label(t["today"], ty, lang) + '<div style="height:10px;"></div>'
             f'<table role="presentation" cellpadding="0" cellspacing="0" width="100%">{"".join(rows)}</table>')

    # 내가 팔로우한 나라 — 순위 한 줄 + 24시간 대표 소식
    yours = ""
    if follow:
        lines = []
        for cc in follow:
            entry = (data.get("countries") or {}).get(cc)
            line = f'<b style="color:{INK};">{esc(country(cc, lang))}</b>'
            rl = rank_line((data.get("ranks") or {}).get(cc), lang)
            if rl:
                line += f' <span style="color:{GRAY};font-size:13px;">({esc(rl)})</span>'
            if entry and entry.get("top"):
                top = entry["top"]
                u = daily_story_url(top["cluster_id"], date, lang)
                n_line = t["n_today"].format(n=entry["n"]) if entry["n"] > 1 else t["n_today1"]
                line += (f'<br><a href="{esc(u)}" style="color:{BODY};text-decoration:underline;">{esc(top[lang]["headline"])}</a>'
                         f' <span style="color:{GRAY};font-size:13px;">· {esc(source_label(top, lang))} · {esc(n_line)}</span>')
            else:
                line += f'<br><span style="color:{GRAY};">{esc(t["quiet"])}</span>'
            lines.append(line)
        yours = _label(t["yours"], ty, lang) + '<div style="height:10px;"></div>' + _bullets(lines, ty)

    corrections = (data.get("corrections") or {}).get(lang) or []
    corr = (_label(t["corr"], ty, lang) + '<div style="height:10px;"></div>'
            + _bullets([correction_line(c, lang) for c in corrections], ty)) if corrections else ""

    done = (f'<p style="margin:0;font-family:{ty["font"]};font-size:{fs + 1}px;line-height:{lh}px;color:{INK};font-weight:700;">'
            f'{esc(t["done"])}</p>'
            f'<p style="margin:4px 0 0;font-family:{ty["font"]};font-size:{fs}px;line-height:{lh}px;color:{BODY};">{esc(t["next"])}</p>')

    links = []
    if settings_url:
        links.append(f'<a href="{esc(settings_url)}" style="color:{GRAY};">{esc(t["settings"])}</a>')
    if unsubscribe_url:
        links.append(f'<a href="{esc(unsubscribe_url)}" style="color:{GRAY};">{esc(t["unsub"])}</a>')
    footer = (f'<div style="font-family:{sans};font-size:12px;line-height:19px;color:{GRAY};">'
              f'<b style="color:{BODY};">{esc(t["how"])}</b> {esc(t["how_body"])}<br><br>{esc(t["why_get"])} '
              f'{" · ".join(links)}<br>WeWantPeace · Seoul, South Korea</div>')

    first = stories[0][lang]["headline"] if stories else t["title"]
    subject = first if len(first) <= 70 else first[:69].rstrip() + "…"
    preheader = " · ".join(s[lang]["headline"] for s in stories[1:3]) or t["intro"]

    body_rows = [
        _row(mast, pad, 14),
        _row(intro, pad),
        _row(today, pad, 20, 12),
        _row(_hair() + '<div style="height:20px;"></div>' + yours, pad, 0, 20) if yours else "",
        _row(_hair() + '<div style="height:20px;"></div>' + corr, pad, 0, 20) if corr else "",
        _row(_hair() + '<div style="height:18px;"></div>' + done, pad, 0, 24),
        f'<tr><td style="padding:18px {pad}px 28px;background:#F4F4F4;">{footer}</td></tr>',
    ]
    html = f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>{esc(subject)}</title></head>
<body style="margin:0;padding:0;background:#FFFFFF;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{esc(preheader)}&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FFFFFF;">
<tr><td align="center">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;">
{''.join(r for r in body_rows if r)}
</table></td></tr></table></body></html>"""

    text = [f'{t["title"]} · {issue_date(date, lang)}', "", t["intro"], "", t["today"]]
    for k, s in enumerate(stories, 1):
        text += [f'{k}. {s[lang]["headline"]}', f'   {source_label(s, lang)}',
                 f'   {daily_story_url(s["cluster_id"], date, lang)}']
    if follow:
        text += ["", t["yours"]]
        for cc in follow:
            entry = (data.get("countries") or {}).get(cc)
            rl = rank_line((data.get("ranks") or {}).get(cc), lang)
            text.append(f'- {country(cc, lang)}' + (f' ({rl})' if rl else ""))
            text.append(f'  {entry["top"][lang]["headline"]}' if entry and entry.get("top") else f'  {t["quiet"]}')
    if corrections:
        text += ["", t["corr"]] + [f"- {correction_text(c, lang)}" for c in corrections]
    text += ["", t["done"], t["next"]]
    if unsubscribe_url:
        text += ["", f'{t["unsub"]}: {unsubscribe_url}']
    return {"subject": subject, "preheader": preheader, "html": html, "text": "\n".join(text)}


def unsubscribe_url(user_id, token: str) -> str:
    return f"{API}/newsletter/daily/unsubscribe?u={user_id}&t={token}"


def settings_url(lang: str) -> str:
    return f"{SITE}/settings?lang={lang}"
