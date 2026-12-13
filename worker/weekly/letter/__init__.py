"""주간 편지 "우주에서 온 편지" (디자인: mail-revamp/시안, 지침 docs/DESIGN_GUIDE.md 9장).

compose.py 가 사실을 모으고, bake.py 가 그림 부품을 굽고, render.py 가 메일을 그린다.
data["letter"] 가 없는 옛 호는 worker/weekly/render.py 의 예전 메일로 그린다.
"""


def has_letter(data: dict) -> bool:
    L = data.get("letter") or {}
    return bool(L.get("no")) and bool((L.get("img") or {}).get("static"))


def render_mail(data: dict, lang: str, **kw) -> dict:
    """웹판·관리자 테스트 발송처럼 받는 사람 이름이 없는 곳에서 쓰는 공용 진입점."""
    if has_letter(data):
        from worker.weekly.letter.render import render_letter
        return render_letter(data, lang, unsubscribe_url=kw.get("unsubscribe_url"), switch_url=kw.get("switch_url"),
                             subscriber=kw.get("subscriber", False))
    from worker.weekly.render import render_email
    return render_email(data, lang, **kw)
