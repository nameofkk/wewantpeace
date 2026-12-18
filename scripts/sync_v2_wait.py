"""첫 진입 덮개 시안(design/prototype/wait.html) → frontend/components/v2/waitCover.ts

scripts/sync_v2.py 가 끝에서 부른다. 따로 돌려도 된다: python3 scripts/sync_v2_wait.py
만든 파일은 손으로 고치지 말 것 (다음 동기화 때 덮어써진다). 지시문: docs/handoff-design-loading-1217.md

만드는 것
  WAIT_CSS_BASE  <style id="v2w-css"> 안. 주석과 줄바꿈을 걷어 내고(첫 화면 HTML 에 그대로 들어가므로 가볍게),
                 맨 끝 "운영에서는 waitLangCss 가 만든다" 묶음은 뺀다 (V2App 이 waitLangCss 를 뒤에 붙인다).
  WAIT_ART       <div class="v2-wait"> 안의 고정 그림: 창 묶음(.v2w-win)과 표시등 판(.v2w-pan). 사용자 데이터가 없다.
                 점검 중(.mt) 때 쓰는 손잡이·꼬리표·다섯째 칸도 들어 있고, 평소에는 CSS 로 숨어 있다.

시안 구조가 바뀌어 자를 곳을 못 찾으면 멈춘다 — 조용히 잘못 만들지 않도록.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design/prototype/wait.html"
OUT = ROOT / "frontend/components/v2/waitCover.ts"
LANG_TAIL = "/* ── 운영에서는 waitLangCss"


def build(src: Path = SRC, out: Path = OUT) -> dict:
    html = src.read_text(encoding="utf-8")
    # 맨 위 설명 주석 안에도 '<style id="v2w-css">' 글자가 있다: 실제 태그는 마지막 것
    i = html.rfind('<style id="v2w-css">')
    j = html.find("</style>", i)
    if i < 0 or j < 0:
        raise SystemExit("[sync_v2_wait] <style id=\"v2w-css\"> 를 찾지 못함")
    css = html[i + len('<style id="v2w-css">') : j]
    k = css.find(LANG_TAIL)
    if k < 0:
        raise SystemExit("[sync_v2_wait] waitLangCss 묶음 표시를 찾지 못함")
    css = css[:k]
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = "\n".join(line.strip() for line in css.splitlines() if line.strip())

    a = html.find('<div class="v2w-win"')
    b = html.find('<p class="v2w-t"', a)
    if a < 0 or b < 0 or html.find('<div class="v2w-pan"', a) > b:
        raise SystemExit("[sync_v2_wait] 창 묶음·표시등 판·문구 줄 순서를 찾지 못함")
    art = re.sub(r">\s+<", "><", html[a:b].strip())

    for name, s in (("CSS", css), ("그림", art)):
        if "`" in s or "${" in s or "\\" in s:
            raise SystemExit(f"[sync_v2_wait] {name}에 템플릿 문자열을 깨는 글자가 있음")

    out.write_text(
        "// 자동 생성: scripts/sync_v2_wait.py 가 design/prototype/wait.html 에서 만든다. 손으로 고치지 말 것.\n"
        "// 첫 진입 덮개(셔터가 닫힌 캐빈 창 + 준비 단계 표시등). 지시문: docs/handoff-design-loading-1217.md\n"
        "// 앱 CSS·웹 글꼴 없이 혼자 그려지고, 바깥 파일 요청이 없다. 움직임은 transform·opacity 만.\n\n"
        f"export const WAIT_CSS_BASE = {json.dumps(css, ensure_ascii=False)};\n\n"
        f"export const WAIT_ART = {json.dumps(art, ensure_ascii=False)};\n",
        encoding="utf-8",
    )
    return {"css": len(css.encode()), "art": len(art.encode())}


if __name__ == "__main__":
    r = build()
    print(f"[sync_v2_wait] waitCover.ts: CSS {r['css']:,}바이트, 그림 {r['art']:,}바이트")
