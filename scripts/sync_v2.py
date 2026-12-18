#!/usr/bin/env python3
"""개편 시안(design/prototype/index.html) → 운영 미리보기(/v2) 파일로 옮기는 스크립트.

디자인 수정은 개편 시안에서만 한다. 시안을 고친 뒤 이 스크립트를 한 번 돌리면
운영 쪽 파일이 다시 만들어진다. 손으로 고치지 말 것 (다음 동기화 때 덮어써진다).

만드는 파일
  frontend/public/v2/app.css   시안의 <style> 전부 (텍스처 경로만 /v2/tex/ 로)
  frontend/public/v2/app.js    시안의 화면 뼈대 + 동작 스크립트.
                               window.__wwpBoot(root) 를 부르면 root 안에 화면을 그리고 시작한다.
                               데이터는 부르기 전에 window.WWP 에 넣어 둔다 (frontend/lib/v2/brief.ts).
  frontend/public/v2/tex/      지구 텍스처 (시안이 실제로 쓰는 것만)
  frontend/public/v2/type/     언어별 글씨체 묶음 (design/prototype/type/build.py 가 만든 CSS·글꼴)
  frontend/public/v2/i18n/     언어 사전 엔진(l10n.js)과 언어별 사전. 시안 원문은 영어, 사전이 화면 글자를 바꾼다
  frontend/public/v2/pages.html 캐빈 밖 페이지 시안(design/prototype/pages.html) 그대로 — 이슈·나라·설정·알림함·약관 등.
                               캐빈에서 넘어오면 그 화면의 데이터(sessionStorage wwp-brief)를 쓰고,
                               주소로 바로 열면 예시 데이터(data.js = data.sample.js)를 쓴다.

시안이 바뀌어 아래 치환 지점을 못 찾으면 멈춘다 — 조용히 잘못 만들지 않도록.

사용: python3 scripts/sync_v2.py [시안 경로] [텍스처 폴더]
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "design/prototype/index.html"
TEX_SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else None
OUT = ROOT / "frontend/public/v2"

# 지구 장면이 쓰는 텍스처. og-*, ph-* 는 시안용 예시 이미지라 운영에서는
# 이슈별 링크 미리보기(/issues/{id}/og)와 브라우저에서 만드는 위성 하프톤으로 바꾼다.
TEXTURES = [
    "earth-blue-marble.jpg", "earth-night.jpg", "earth-topology.png", "earth-water.png",
    "clouds-4096.jpg", "clouds-2048.jpg", "earth_atmos_2048.jpg", "earth_lights_2048.png",
]


def must_sub(pattern: str, repl: str, text: str, count: int, label: str, flags: int = 0) -> str:
    new, n = re.subn(pattern, repl, text, flags=flags)
    if n != count:
        sys.exit(f"[sync_v2] '{label}' 치환 지점이 {count}곳이어야 하는데 {n}곳입니다. 시안 구조가 바뀌었는지 확인하세요.")
    return new


def main() -> None:
    html = SRC.read_text(encoding="utf-8")
    body_start = html.index("<body>") + len("<body>")
    body_end = html.rindex("</body>")
    head, body = html[:body_start], html[body_start:body_end]

    # ── 스타일: <head> 의 바탕 스타일 + 본문의 <style> 블록 ──────────────────
    styles = re.findall(r"<style>(.*?)</style>", head, flags=re.S) + re.findall(r"<style>(.*?)</style>", body, flags=re.S)
    css = "\n".join(styles)
    # 지구 텍스처 1곳(.mglobe) + 홈 6단계 편지(종이·봉투·우표 그림, frontend/public/v2/tex/letter/) 12곳
    # (잠금화면 배경 지구 2곳은 밤하늘로 바꿨고, 위젯 지구본은 스크립트의 WTX 로 그린다)
    # + 알림함 프린터 출력지의 구김·손때 기본값 2곳 (2026-12-14) + 문서 바인더 종이의 구김·손때 기본값 2곳 (2026-12-14)
    css = must_sub(r"url\(tex/", "url(/v2/tex/", css, 17, "CSS 텍스처 경로")

    # ── 스크립트: 본문 안의 인라인 <script> 하나 ─────────────────────────────
    scripts = re.findall(r"<script>(.*?)</script>", body, flags=re.S)
    if len(scripts) != 1:
        sys.exit(f"[sync_v2] 인라인 스크립트는 1개여야 하는데 {len(scripts)}개입니다.")
    js = scripts[0]
    js = must_sub(r"L\.load\('tex/'\+f", "L.load('/v2/tex/'+f", js, 1, "지구 텍스처 로더")
    js = must_sub(r"fetch\('tex/'\+f\)", "fetch('/v2/tex/'+f)", js, 1, "지구 텍스처 미리 풀기(createImageBitmap)")
    # 링크 미리보기 그림: 시안은 예시 og-<n>.jpg, 운영은 이슈별 /issues/{id}/og
    js = must_sub(r'src="tex/og-\$\{S\.indexOf\(s\)\}\.jpg"', 'src="${WWPH.og(s)}"', js, 1, "공유 카드 그림")
    js = must_sub(r'src="tex/og-\$\{SH\.i\}\.jpg"', 'src="${WWPH.og(S[SH.i])}"', js, 3, "폰 공유 미리보기 그림")
    # 신문 사진: 시안은 미리 만든 ph-<id>.png, 운영은 브라우저에서 만든 위성 하프톤
    js = must_sub(r'src="tex/ph-\$\{esc\(s\.id\.slice\(0,8\)\)\}\.png"', 'src="${esc(WWPH.ph(s))}"', js, 1, "신문 사진")
    # 신문 장 넘기는 손 그림 45장: pages.html 과 같은 파일(frontend/public/v2/tex/hand/)을 함께 쓴다
    js = must_sub(r'src="tex/hand/', 'src="/v2/tex/hand/', js, 1, "신문 넘기는 손 그림")
    # 홈 6단계 편지의 로고·구김·봉투 구김 그림 (frontend/public/v2/tex/letter/)
    js = must_sub(r'src="tex/letter/', 'src="/v2/tex/letter/', js, 5, "편지 그림")
    # 캐빈 창 아래 명판을 누르면 나는 소리 (frontend/public/v2/tex/snd/placard-tap.mp3, 설명 주석 1곳 + 불러오기 1곳)
    js = must_sub(r"tex/snd/placard-tap\.mp3", "/v2/tex/snd/placard-tap.mp3", js, 2, "명판 소리")
    # 위젯·다이내믹 아일랜드 지구본: 낮·밤 지도 두 장(earth_atmos_2048.jpg, earth_lights_2048.png)을 픽셀로 읽어 그린다
    js = must_sub(r"const WTX='tex/'", "const WTX='/v2/tex/'", js, 1, "위젯 지구본 텍스처")
    # 알림함 프린터 출력지: 장마다 다른 구김(paper-crease-0~3)과 손때(paper-grip-0~2)를 골라 붙인다
    # 문서 바인더(약관·개인정보·환불·탈퇴)도 장마다 같은 방식으로 고른다 (2곳)
    js = must_sub(r"`url\(tex/paper-", "`url(/v2/tex/paper-", js, 4, "알림함 출력지·문서 바인더 구김·손때")
    # 창문 화면 아래로 보이는 콘솔 앞면 그림 (frontend/public/v2/tex/cons-face.webp, 2026-12-14 신혁님 요청: 스크롤바 대신 입체감 있는 그림)
    js = must_sub(r"'tex/cons-face\.webp'", "'/v2/tex/cons-face.webp'", js, 1, "콘솔 앞면 그림")
    # 다른 언어는 그 언어로 찍은 콘솔 앞면 그림 (cons-face-<언어>.webp, design/prototype/check/cons-face.js 로 찍음, 2026-12-17)
    js = must_sub(r"'tex/cons-face-'", "'/v2/tex/cons-face-'", js, 1, "언어별 콘솔 앞면 그림")
    # 위 막대 알림 표시등을 누르면 네온관이 켜지듯 지지직하는 소리 (frontend/public/v2/tex/snd/lamp-strike.mp3, 2026-12-14 로그인했을 때만 보이는 ALERTS 표시등)
    js = must_sub(r"'tex/snd/lamp-strike\.mp3'", "'/v2/tex/snd/lamp-strike.mp3'", js, 1, "알림 표시등 소리")
    if "tex/" in js.replace("/v2/tex/", ""):
        sys.exit("[sync_v2] 스크립트에 처리하지 않은 tex/ 경로가 남아 있습니다.")
    # 캐빈 밖 페이지(이슈·나라·설정·알림함·약관): 시안은 옆의 pages.html, 운영 미리보기는 /v2/pages.html
    # 업무용(Business) 안내는 요금제 창 안에서 펼친다 (#business-history 등). 운영에는 /business 페이지가 없어서 밖으로 보내면 404 (2026-12-14)
    if re.search(r"pages\.html#business|/business\?", js):
        sys.exit("[sync_v2] 업무용 안내가 다시 다른 페이지로 나갑니다. 요금제 창의 Business 칸(#business-…)을 쓰세요.")
    # 설정(#settings)·알림함(#inbox)은 캐빈 안 태블릿·프린터로 옮겨서 2곳 줄었다 (2026-12-14)
    # + 문서 바인더 끝의 "이전 판"·"웹 페이지로 열기" 2곳 (바인더가 가로채지 않는 링크)
    # + 주간 리포트 프린터의 "Read past weekly emails"(pages.html#archive) 1곳 (2026-12-16, #162)
    js = must_sub(r"pages\.html#", "/v2/pages.html#", js, 15, "페이지 시안 링크(스크립트)")

    # ── 화면 뼈대: 본문에서 title·meta·link·style·script 를 뺀 나머지 ────────
    markup = body
    markup = re.sub(r"<title>.*?</title>", "", markup, flags=re.S)
    markup = re.sub(r"<meta[^>]*>", "", markup)
    markup = re.sub(r"<link[^>]*>", "", markup)
    markup = re.sub(r"<style>.*?</style>", "", markup, flags=re.S)
    markup = re.sub(r"<script[^>]*>.*?</script>", "", markup, flags=re.S)
    markup = markup.strip()
    if "tex/" in markup:
        sys.exit("[sync_v2] 화면 뼈대에 tex/ 경로가 남아 있습니다.")
    markup = must_sub(r'href="pages\.html#', 'href="/v2/pages.html#', markup, 5, "페이지 시안 링크(화면 뼈대)")

    fonts = re.findall(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)"', html)

    banner = (
        "/* 자동 생성 파일 — 손으로 고치지 마세요.\n"
        " * 원본: design/prototype/index.html (개편 시안), 생성: scripts/sync_v2.py */\n"
    )
    app_js = (
        banner
        + "window.__WWP_FONTS=" + json.dumps(fonts) + ";\n"
        + "window.__wwpBoot=function(root){\n"
        + "root.innerHTML=" + json.dumps(markup, ensure_ascii=False) + ";\n"
        # 다른 언어: 사전(i18n/<언어>.js)이 있으면 그린 화면의 영어를 시안 스크립트가 돌기 전에 바꾼다
        + "if(window.WWPL10N)window.WWPL10N.run(root);\n"
        + "var WWPH=window.WWPH||{og:function(){return''},ph:function(){return''}};\n"
        + js
        + "\n};\n"
    )

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "app.css").write_text(banner + css, encoding="utf-8")
    (OUT / "app.js").write_text(app_js, encoding="utf-8")

    # ── 언어 사전: design/prototype/i18n/ 의 엔진(l10n.js)과 언어별 사전(<언어>.js)을 그대로 복사 ──
    i18n_src, i18n_out = SRC.parent / "i18n", OUT / "i18n"
    i18n_out.mkdir(exist_ok=True)
    for old in i18n_out.glob("*.js"):
        old.unlink()
    langs = []
    for f in sorted(i18n_src.glob("*.js")):
        text = f.read_text(encoding="utf-8")
        if f.name != "l10n.js":
            # 사전은 WWPL10N.add("<언어>", {JSON}); 한 줄이어야 한다 (다른 도구가 JSON 으로 읽을 수 있게)
            body = text[text.index("WWPL10N.add("):]
            try:
                d = json.loads(body[body.index("{"): body.rindex("}") + 1])
            except ValueError as e:
                sys.exit(f"[sync_v2] {f.name} 의 사전이 JSON 이 아닙니다: {e}")
            for p, _ in d.get("patterns", []):
                if not (p.startswith("^") and p.endswith("$")):
                    sys.exit(f"[sync_v2] {f.name} 패턴은 ^…$ 로 문장 전체를 잡아야 합니다: {p}")
            langs.append(f"{f.stem}({len(d.get('text', {}))}+{len(d.get('patterns', []))})")
        shutil.copyfile(f, i18n_out / f.name)
    # 캐빈 밖 페이지 시안: 검색에 나오지 않게 하고, 텍스처는 같은 /v2/tex/ 를 함께 쓴다 (상대 경로 tex/ 그대로)
    pages = (SRC.parent / "pages.html").read_text(encoding="utf-8")
    # 문서 바인더(캐빈 안 약관·개인정보·환불·탈퇴)와 pages.html 은 같은 약관 글을 따로 들고 있다. 한쪽만 고치면 멈춘다
    lg = [re.search(r"const LEGAL=/\*LEGAL\*/(.*?)/\*END\*/", t, flags=re.S) for t in (html, pages)]
    if not all(lg) or lg[0].group(1) != lg[1].group(1):
        sys.exit("[sync_v2] 시안 index.html 과 pages.html 의 약관 글(LEGAL)이 다릅니다. 두 곳을 똑같이 고치세요.")
    pages = must_sub(r'<meta name="viewport"', '<meta name="robots" content="noindex,nofollow">\n<meta name="viewport"', pages, 1, "페이지 시안 검색 제외")
    (OUT / "pages.html").write_text(pages, encoding="utf-8")
    shutil.copyfile(SRC.parent / "data.sample.js", OUT / "data.js")
    # 같은 시안을 실제 주소(/terms, /privacy, 404 …)에서 그릴 pages.js·pages.css (지시문 5-1, scripts/sync_v2_pages.py)
    from sync_v2_pages import build as build_pages
    build_pages(pages, OUT)

    # 언어별 글씨체 묶음 (한국어·일본어·중국어·아랍어·러시아어): 시안 CSS 를 읽어 다시 만들고 글꼴 파일과 함께 복사한다
    # (design/prototype/type/build.py 설명 참고). 운영 V2App·V2Pages 는 type/manifest.json 을 보고 언어에 맞는 파일을 읽는다
    sys.path.insert(0, str(SRC.parent / "type"))
    from build import build as build_type
    tm = build_type()
    type_src, type_out = SRC.parent / "type", OUT / "type"
    if type_out.exists():
        shutil.rmtree(type_out)
    shutil.copytree(type_src / "fonts", type_out / "fonts")
    for f in [*sorted(type_src.glob("*.css")), type_src / "manifest.json", type_src / "type.js"]:  # type.js: /v2/pages.html 미리보기용
        shutil.copyfile(f, type_out / f.name)
    print(f"[sync_v2] 글씨체 묶음: {', '.join(tm['langs'])}")

    # 첫 진입 덮개(셔터 닫힌 캐빈 창): design/prototype/wait.html → frontend/components/v2/waitCover.ts (scripts/sync_v2_wait.py)
    from sync_v2_wait import build as build_wait
    wr = build_wait()
    print(f"[sync_v2] 첫 진입 덮개: CSS {wr['css']:,}바이트, 그림 {wr['art']:,}바이트")

    if TEX_SRC:
        (OUT / "tex").mkdir(exist_ok=True)
        for name in TEXTURES:
            shutil.copyfile(TEX_SRC / name, OUT / "tex" / name)

    print(f"[sync_v2] app.css {len(css):,}자, app.js {len(app_js):,}자, 화면 뼈대 {len(markup):,}자")
    print(f"[sync_v2] 언어 사전: {', '.join(langs) or '없음'}")


if __name__ == "__main__":
    main()
