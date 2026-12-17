"""남는 페이지 시안(design/prototype/pages.html) → 실제 주소(/terms, /privacy, 404 …)에서 그릴 파일.

scripts/sync_v2.py 가 끝에서 부른다. 따로 돌릴 일은 없다. 손으로 고치지 말 것 (다음 동기화 때 덮어써진다).

만드는 파일
  frontend/public/v2/pages.css  pages.html 의 <style> (텍스처 경로만 /v2/tex/ 로).
                                맨 앞에 사이트 기본 스타일(Tailwind preflight, app/globals.css)을 이 페이지 안에서만
                                브라우저 기본값으로 되돌리는 줄을 붙인다. 안 그러면 문단 간격·목록 점·카드 높이가 시안과 달라진다
                                (12-15 측정: 시안 화면 19개 × 2크기에서 240곳 차이).
  frontend/public/v2/pages.js   화면 뼈대 + 스크립트. window.__wwpPages(root) 를 부르면 root 안에 그리고 시작한다.
                                부르기 전에 window.WWP_PAGE (어느 페이지인지·약관 글·연락처, frontend/components/v2/V2Pages.tsx) 를 넣어 둔다.
                                시안 스크립트는 WWP_PAGE 가 있으면 운영 모드(표본·미리보기 상자·가짜 알림 없음)로 돈다.

시안이 바뀌어 치환 지점을 못 찾으면 멈춘다 — 조용히 잘못 만들지 않도록.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# V2Pages.tsx 의 바깥 상자 id 와 같아야 한다
ROOT_ID = "wwpPages"

# Tailwind v3 preflight 가 바꾸는 것만 브라우저 기본값으로 되돌린다.
# 우선순위: preflight(head, 요소 선택자) 보다 뒤 + 같은 세기, pages.css 의 규칙보다 앞 + 같거나 약한 세기.
# 그래서 :where(#…) 로 id 세기를 지우고, :is() 에는 세기가 같은 요소만 넣는다 (속성 선택자를 섞으면 세져서 시안 규칙을 이긴다).
UNDO_PREFLIGHT = """/* 사이트 기본 스타일(Tailwind preflight)을 이 페이지 안에서만 되돌림 — scripts/sync_v2_pages.py */
:where(#R) *,:where(#R) ::before,:where(#R) ::after{box-sizing:revert;border-width:revert;border-style:revert;border-color:revert}
:where(#R) :is(h1,h2,h3,h4,h5,h6){font-size:revert;font-weight:revert}
:where(#R) :is(blockquote,dl,dd,h1,h2,h3,h4,h5,h6,hr,figure,p,pre){margin:revert}
:where(#R) a{color:revert;text-decoration:revert}
:where(#R) :is(b,strong){font-weight:revert}
:where(#R) small{font-size:revert}
:where(#R) :is(code,kbd,samp,pre){font-family:revert;font-size:revert;font-feature-settings:revert;font-variation-settings:revert}
:where(#R) :is(sub,sup){font-size:revert;line-height:revert;position:revert;vertical-align:revert}
:where(#R) hr{height:revert;color:revert;border-top-width:revert}
:where(#R) abbr:where([title]){text-decoration:revert}
:where(#R) table{text-indent:revert;border-color:revert;border-collapse:revert}
:where(#R) :is(button,input,optgroup,select,textarea){font-family:revert;font-feature-settings:revert;font-variation-settings:revert;font-size:revert;font-weight:revert;line-height:revert;letter-spacing:revert;color:revert;margin:revert;padding:revert}
:where(#R) :is(button,select){text-transform:revert}
:where(#R) button,:where(#R) input:where([type=button],[type=reset],[type=submit]){-webkit-appearance:revert;appearance:revert;background-color:revert;background-image:revert}
:where(#R) button{cursor:revert}
:where(#R) :disabled{cursor:revert}
:where(#R) progress{vertical-align:revert}
:where(#R) summary{display:revert}
:where(#R) fieldset{margin:revert;padding:revert}
:where(#R) legend{padding:revert}
:where(#R) :is(ol,ul,menu){list-style:revert;margin:revert;padding:revert}
:where(#R) dialog{padding:revert}
:where(#R) textarea{resize:revert}
:where(#R) :is(input,textarea)::placeholder{opacity:revert;color:revert}
:where(#R) :is(img,svg,video,canvas,audio,iframe,embed,object){display:revert;vertical-align:revert}
:where(#R) :is(img,video){max-width:revert;height:revert}
html:has(#R){-webkit-tap-highlight-color:revert;tab-size:revert}
""".replace("#R", "#" + ROOT_ID)


def _sub(pattern: str, repl: str, text: str, count: int, label: str) -> str:
    new, n = re.subn(pattern, repl, text)
    if n != count:
        sys.exit(f"[sync_v2_pages] '{label}' 치환 지점이 {count}곳이어야 하는데 {n}곳입니다. pages.html 구조가 바뀌었는지 확인하세요.")
    return new


def build(pages: str, out: Path) -> None:
    head, body = pages[: pages.index("<body>")], pages[pages.index("<body>") + len("<body>") : pages.rindex("</body>")]

    # ── 스타일 ──
    css = "\n".join(re.findall(r"<style>(.*?)</style>", head, flags=re.S))
    if re.search(r"<style", body):
        sys.exit("[sync_v2_pages] 본문에도 <style> 이 있습니다. 이 스크립트가 head 의 스타일만 옮기므로 확인하세요.")
    # 종이 구김·테이프·손때 기본값 5곳 + 장소 지도 위성 사진 2곳
    css = _sub(r"url\(tex/", "url(/v2/tex/", css, 7, "CSS 텍스처 경로")
    # 본문 자리 <main id="pg"> 를 고르는 main{…} 5곳. 사이트 layout.tsx 에도 <main id="main-content"> 가 있어서
    # 그대로 두면 바깥 main 에도 여백·격자가 걸려 머리줄과 종이가 안쪽으로 밀린다 (12-15 캡처: 휴대폰 16px, PC 58px).
    # 뼈대의 main 은 div 로 바꾸고(main 안의 main 은 HTML 규칙 위반), 선택자는 같은 세기의 div:where(#pg) 로.
    css = _sub(r"(?<![\w.#-])main(?=\s*\{)", "div:where(#pg)", css, 5, "본문 자리 main 선택자")

    # ── 스크립트: data.js(표본)는 빼고, 인라인 두 개(캐빈 이야기 이어받기, 본 스크립트)를 순서대로 ──
    # 언어 사전 엔진(i18n/l10n.js)은 운영에서 V2Pages.tsx 가 언어 사전과 함께 먼저 읽으므로 뺀다
    srcs = re.findall(r'<script src="([^"]+)"></script>', body)
    if srcs != ["i18n/l10n.js", "data.js"]:
        sys.exit(f"[sync_v2_pages] 바깥 스크립트가 i18n/l10n.js, data.js 두 개여야 하는데 {srcs} 입니다.")
    inline = re.findall(r"<script>(.*?)</script>", body, flags=re.S)
    if len(inline) != 2:
        sys.exit(f"[sync_v2_pages] 인라인 스크립트가 2개여야 하는데 {len(inline)}개입니다.")
    js = "\n".join(inline)
    # 종이 장마다 고르는 구김·테이프·손때·접힘 그림 (wearOf) 6곳
    js = _sub(r"url\(tex/paper-", "url(/v2/tex/paper-", js, 6, "종이 무늬 그림")
    # 명판 두드림·표시등 소리 2곳, 장 넘기는 손 그림 1곳
    js = _sub(r"'tex/snd/", "'/v2/tex/snd/", js, 2, "명판·표시등 소리")
    js = _sub(r'src="tex/hand/', 'src="/v2/tex/hand/', js, 1, "장 넘기는 손 그림")
    # 종이 넘기는 소리: 캐빈 녹음(/v2/sound/sfx). 시안 폴더용 예비 경로(../../frontend/public/v2/…)도 같은 파일로
    js = _sub(r"'sound/sfx/", "'/v2/sound/sfx/", js, 2, "종이 넘기는 소리")
    js = _sub(r"'\.\./\.\./frontend/public/v2/sound/sfx/", "'/v2/sound/sfx/", js, 2, "종이 넘기는 소리 예비 경로")
    # 남은 상대 경로는 설명 주석 2곳(tex/snd/render.py, sound/sfx beside the page)뿐이어야 한다
    left = re.findall(r"(?<![\w/.])(?:tex|sound)/", js)
    if len(left) != 2:
        sys.exit(f"[sync_v2_pages] 처리하지 않은 tex/·sound/ 경로가 남아 있습니다 ({len(left)}곳, 주석 2곳만 있어야 함).")

    # ── 화면 뼈대: 머리줄, 본문 자리(#pg), 쿠키 줄, 미리보기 상자, 알림 ──
    markup = re.sub(r"<script[^>]*>.*?</script>", "", body, flags=re.S).strip()
    if markup.count('<main id="pg" aria-live="polite"></main>') != 1 or markup.count("<main") != 1:
        sys.exit("[sync_v2_pages] 본문 자리 <main id=\"pg\"> 가 하나여야 합니다.")
    markup = markup.replace('<main id="pg" aria-live="polite"></main>', '<div id="pg" aria-live="polite"></div>')
    if "tex/" in markup:
        sys.exit("[sync_v2_pages] 화면 뼈대에 tex/ 경로가 남아 있습니다.")
    if f'id="{ROOT_ID}"' in markup:
        sys.exit(f"[sync_v2_pages] 시안에 id=\"{ROOT_ID}\" 가 있습니다. 바깥 상자 id 와 겹칩니다.")

    fonts = re.findall(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)"', head)
    banner = (
        "/* 자동 생성 파일 — 손으로 고치지 마세요.\n"
        " * 원본: design/prototype/pages.html (남는 페이지 시안), 생성: scripts/sync_v2_pages.py (sync_v2.py 가 부름) */\n"
    )
    pages_js = (
        banner
        + "window.__WWP_PAGES_FONTS=" + json.dumps(fonts) + ";\n"
        + "window.__wwpPages=function(root){\n"
        + "root.innerHTML=" + json.dumps(markup, ensure_ascii=False) + ";\n"
        # 다른 언어: 사전(/v2/i18n/<언어>.js)을 읽어 두었으면 그린 화면의 영어를 바꾸고, 이후 그리는 글자도 따라간다
        + "if(window.WWPL10N)window.WWPL10N.run(root);\n"
        + js
        + "\n};\n"
    )
    (out / "pages.css").write_text(banner + UNDO_PREFLIGHT + css, encoding="utf-8")
    (out / "pages.js").write_text(pages_js, encoding="utf-8")
    print(f"[sync_v2_pages] pages.css {len(css):,}자, pages.js {len(pages_js):,}자")
