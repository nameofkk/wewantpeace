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
  frontend/public/v2/i18n/     언어 사전 엔진(l10n.js)과 언어별 사전. 시안 원문은 영어, 사전이 화면 글자를 바꾼다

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
    css = must_sub(r"url\(tex/", "url(/v2/tex/", css, 2, "CSS 텍스처 경로")

    # ── 스크립트: 본문 안의 인라인 <script> 하나 ─────────────────────────────
    scripts = re.findall(r"<script>(.*?)</script>", body, flags=re.S)
    if len(scripts) != 1:
        sys.exit(f"[sync_v2] 인라인 스크립트는 1개여야 하는데 {len(scripts)}개입니다.")
    js = scripts[0]
    js = must_sub(r"L\.load\('tex/'\+f", "L.load('/v2/tex/'+f", js, 1, "지구 텍스처 로더")
    # 링크 미리보기 그림: 시안은 예시 og-<n>.jpg, 운영은 이슈별 /issues/{id}/og
    js = must_sub(r'src="tex/og-\$\{S\.indexOf\(s\)\}\.jpg"', 'src="${WWPH.og(s)}"', js, 1, "공유 카드 그림")
    js = must_sub(r'src="tex/og-\$\{SH\.i\}\.jpg"', 'src="${WWPH.og(S[SH.i])}"', js, 3, "폰 공유 미리보기 그림")
    # 신문 사진: 시안은 미리 만든 ph-<id>.png, 운영은 브라우저에서 만든 위성 하프톤
    js = must_sub(r'src="tex/ph-\$\{esc\(s\.id\.slice\(0,8\)\)\}\.png"', 'src="${esc(WWPH.ph(s))}"', js, 1, "신문 사진")
    if "tex/" in js.replace("/v2/tex/", ""):
        sys.exit("[sync_v2] 스크립트에 처리하지 않은 tex/ 경로가 남아 있습니다.")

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

    if TEX_SRC:
        (OUT / "tex").mkdir(exist_ok=True)
        for name in TEXTURES:
            shutil.copyfile(TEX_SRC / name, OUT / "tex" / name)

    print(f"[sync_v2] app.css {len(css):,}자, app.js {len(app_js):,}자, 화면 뼈대 {len(markup):,}자")
    print(f"[sync_v2] 언어 사전: {', '.join(langs) or '없음'}")


if __name__ == "__main__":
    main()
