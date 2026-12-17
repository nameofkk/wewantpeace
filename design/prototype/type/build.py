#!/usr/bin/env python3
"""언어별 글씨체 묶음 만들기 (한국어·일본어·중국어·아랍어·러시아어)

시안(index.html, pages.html)은 영어 글꼴로만 짜여 있습니다 (제목 Newsreader, 글 Inter, 숫자 JetBrains Mono,
전광판 Doto, 손글씨 Caveat, 타자기 Courier Prime …). 이 글꼴들에는 한글·가나·한자·아랍 글자가 없어서
지금까지는 기기가 아무 글꼴로나 대신 그렸습니다 (Windows 한국어: 제목은 바탕, 숫자 칸은 굴림체).
이 도구는 언어마다 "영어 글꼴과 느낌이 같은 그 언어 글꼴"을 정해, 영어 글꼴 바로 뒤에 이어 붙이는 CSS 를 만듭니다.
영어 글자는 그대로 영어 글꼴로, 그 언어 글자만 짝 글꼴로 그려집니다.

  짝 (영어 → 한국어): Inter → Pretendard (Inter 를 바탕으로 만든 한글 글꼴), Newsreader·PT Serif → Noto Serif KR(명조),
                      JetBrains Mono → Pretendard, Doto(점 전광판) → 갈무리9(점 글꼴), Caveat(손글씨) → 나눔손글씨 펜
  일본어·중국어·아랍어는 아래 LANGS 참고. 러시아어는 Newsreader 에만 키릴 글자가 없어 Source Serif 4 를 잇습니다.
  스페인어·포르투갈어·프랑스어·인도네시아어·영어는 영어 글꼴이 그대로 다 그려서 손댈 것이 없습니다.

글자 사이(자간)·줄 사이(행간)도 함께 맞춥니다.
  - 한중일: 영어 대문자 라벨에 준 넓은 자간(.06~.26em)은 한글·한자에서는 글자가 흩어져 보여 줄입니다.
  - 한중일·아랍어: 두 줄짜리 큰 제목의 행간(1.0~1.15)은 한글·한자·아랍 글자가 위아래로 맞붙어 넓힙니다.
  - 기울임(italic): 한글·한자에는 기울임 글꼴이 없어 브라우저가 억지로 기울이므로 막습니다 (영어만 기울임).

규칙이 덮어쓰는 방식: 시안 CSS 에서 글꼴·행간·자간을 정한 규칙을 전부 골라, 선택자 앞에 :root:lang(ko) 을 붙여
같은 순서로 다시 씁니다. 모든 규칙이 똑같이 한 단계 더 강해지므로 시안 안의 우선순위는 그대로이고, 값만 바뀝니다.

만드는 파일 (design/prototype/type/):
  <언어>.css        캐빈 화면(index.html)용      <언어>.pages.css   남는 페이지(pages.html)용
  type.js           시안 단독으로 볼 때 ?lang= 에 맞춰 위 CSS 와 구글 글꼴을 읽는 작은 로더
  manifest.json     운영(V2App·V2Pages)이 읽는 목록: 언어별 구글 글꼴 주소, 미리 받을 글꼴 조각
운영에는 scripts/sync_v2.py 가 이 도구를 부르고 결과를 frontend/public/v2/type/ 으로 복사합니다.

사용법 (저장소 맨 위에서):  python3 design/prototype/type/build.py
글꼴 파일(fonts/)은 저장소에 들어 있습니다. 갈무리 부분 글꼴을 다시 만들 때만:
  python3 design/prototype/type/build.py --galmuri <galmuri 2.40.3 npm 패키지의 dist/Galmuri9.ttf>
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parent
PRETENDARD = "fonts/pretendard-1.3.9"
GALMURI = "fonts/galmuri-2.40.3/galmuri9-ksx1001.woff2"

# ── 언어별 짝 글꼴 ─────────────────────────────────────────────────────────────
# 역할: sans(글·라벨·숫자 칸), serif(제목·신문), hand(손글씨), led(점 전광판)
# 순서 원칙: 그 기기에 이미 있는 좋은 글꼴을 먼저 (받을 것 없음), 없으면 웹 글꼴, 그다음 덜 어울리는 기본 글꼴.
#   예) 일본어 Mac 은 Hiragino 로 바로 그리고, Windows 는 Noto Sans JP 를 받아 그린다 (Yu Gothic 은 Windows 에서 흐리고 가늘다)
LANGS: dict[str, dict] = {
    "ko": {
        "google": "family=Noto+Serif+KR:wght@200..900&family=Nanum+Pen+Script",
        "self": ["pretendard", "galmuri"],
        "sans": ['"Pretendard Variable"', "Pretendard", '"Apple SD Gothic Neo"', '"Malgun Gothic"', '"Noto Sans KR"'],
        "serif": ['"Noto Serif CJK KR"', '"Noto Serif KR"', "AppleMyungjo", "Batang"],
        "hand": ['"Nanum Pen Script"'],
        "led": ['"WWP LED KO"'],
        "cjk": True,
    },
    "ja": {
        "google": "family=Noto+Sans+JP:wght@100..900&family=Noto+Serif+JP:wght@200..900&family=Klee+One:wght@400;600&family=DotGothic16",
        "self": [],
        "sans": ['"Hiragino Sans"', '"Hiragino Kaku Gothic ProN"', '"Noto Sans CJK JP"', '"Noto Sans JP"', '"Yu Gothic UI"', "Meiryo"],
        "serif": ['"Hiragino Mincho ProN"', '"Noto Serif CJK JP"', '"Noto Serif JP"', '"Yu Mincho"'],
        "hand": ['"Klee One"'],
        "led": ['"DotGothic16"'],
        "cjk": True,
    },
    "zh": {
        "google": "family=Noto+Sans+SC:wght@100..900&family=Noto+Serif+SC:wght@200..900&family=Long+Cang",
        "self": [],
        "sans": ['"PingFang SC"', '"Hiragino Sans GB"', '"Noto Sans CJK SC"', '"Microsoft YaHei UI"', '"Microsoft YaHei"', '"Noto Sans SC"'],
        "serif": ['"Songti SC"', '"Noto Serif CJK SC"', '"Noto Serif SC"', "SimSun"],
        "hand": ['"Long Cang"'],
        # 점 글꼴에는 간체 한자가 다 없어 한 줄 안에서 점·매끈한 글자가 섞인다. 전광판도 산세리프로
        "led": None,
        "cjk": True,
    },
    "ar": {
        "google": "family=Noto+Sans+Arabic:wght@100..900&family=Noto+Naskh+Arabic:wght@400..700&family=Aref+Ruqaa:wght@400;700",
        "self": [],
        "sans": ['"Noto Sans Arabic"', '"Segoe UI"', '"Geeza Pro"', "Tahoma"],
        "serif": ['"Noto Naskh Arabic"', '"Geeza Pro"', '"Times New Roman"'],
        "hand": ['"Aref Ruqaa"'],
        "led": None,
        "cjk": False,
        "rtl": True,
    },
    "ru": {
        # 광학 크기를 제목용(60)으로 고정: 본문용 크기로 자동으로 바뀌면 키릴 제목이 예전(Georgia)보다 12% 넓어져 짧은 휴대폰에서 두 줄이 됨.
        # 60 이면 Newsreader 제목과 너비·대비가 비슷하다 (같은 문장 34px: 예전 Georgia 480, 자동 523, 고정 488)
        "google": "family=Source+Serif+4:ital,opsz,wght@0,60,200..900;1,60,200..900",
        "self": [],
        # Inter·JetBrains Mono·Caveat·Oswald·PT Serif·Old Standard TT 는 키릴 글자가 있다. 없는 것만 잇는다
        "only": {"Newsreader": ['"Source Serif 4"'], "Libre Franklin": ["Inter"]},
    },
}

# 영어 글꼴 → 그 언어에서 이어 붙일 역할
ROLE = {
    "Inter": "sans", "Libre Franklin": "sans", "JetBrains Mono": "sans", "Courier Prime": "sans", "Oswald": "sans",
    "B612": "sans", "B612 Mono": "sans", "Share Tech Mono": "sans", "Google Sans": "sans", "SF Pro Text": "sans",
    "Newsreader": "serif", "PT Serif": "serif", "Old Standard TT": "serif", "Georgia": "serif",
    "Caveat": "hand", "Doto": "led",
}
# 같은 글꼴 목록을 담는 변수 (시안 :root·.paper 에 정의)
FONT_VARS = ("--ui", "--num", "--head", "--nhead", "--nbody", "--nsans")

# 큰 제목 행간: 이보다 좁으면 넓힌다 (한중일·아랍어). 제목 판단에서 빼는 것: 신문 제호(영어 고딕 글자), 점 전광판
# (28px 이상 큰 제목의 행간, 그보다 작은 제목의 행간, 이 값보다 좁을 때만 고침)
LEAD_CJK = (1.2, 1.22, 1.16)
LEAD_AR = (1.25, 1.3, 1.2)
# 제목으로 치는 것: h1~h4, 요금제 이름(.pnm). 빼는 것: 벽 이름표 알약(.whead, 높이가 정해진 한 줄), 편지(#lf, 손글씨 자리가 정해짐),
# 신문 제호(.nname, 영어 고딕 글자), 소리 안내 작은 창(.sndpop)
LEAD_HEAD = re.compile(r"^h[1-4](?![\w-])|\.pnm(?![\w-])")
LEAD_SKIP = re.compile(r"\.whead|#lf\b|\.nname|\.sndpop")


# ── 아주 작은 CSS 읽개 (시안 CSS 만 읽으면 되므로 중첩 블록·문자열·주석만 다룬다) ─────────────
def strip_comments(css: str) -> str:
    out, i, n = [], 0, len(css)
    while i < n:
        c = css[i]
        if c in "\"'":
            j = i + 1
            while j < n and css[j] != c:
                j += 2 if css[j] == "\\" else 1
            out.append(css[i:j + 1]); i = j + 1
        elif css.startswith("/*", i):
            j = css.find("*/", i + 2); i = n if j < 0 else j + 2
        else:
            out.append(c); i += 1
    return "".join(out)


def parse(css: str):
    """[(prelude, body)] — body 는 문자열(선언) 또는 하위 목록(@media 등)"""
    def block(i: int):
        items, start, n = [], i, len(css)
        while i < n:
            c = css[i]
            if c in "\"'":
                j = i + 1
                while j < n and css[j] != c:
                    j += 2 if css[j] == "\\" else 1
                i = j + 1
            elif c == "{":
                pre = css[start:i].strip()
                if pre.startswith("@") and not pre.startswith(("@font-face", "@page")):
                    kids, i = block(i + 1)
                    items.append((pre, kids))
                else:
                    depth, j = 1, i + 1
                    while j < n and depth:
                        if css[j] == "{": depth += 1
                        elif css[j] == "}": depth -= 1
                        j += 1
                    items.append((pre, css[i + 1:j - 1]))
                    i = j
                start = i
            elif c == "}":
                return items, i + 1
            elif c == ";" and css[start:i].strip().startswith("@"):
                start = i + 1; i += 1  # @import 같은 한 줄 규칙
            else:
                i += 1
        return items, i
    return block(0)[0]


def split_top(s: str, sep: str) -> list[str]:
    out, depth, cur, q = [], 0, [], None
    for ch in s:
        if q:
            cur.append(ch)
            if ch == q: q = None
            continue
        if ch in "\"'": q = ch
        elif ch in "([": depth += 1
        elif ch in ")]": depth -= 1
        if ch == sep and depth == 0:
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def decls(body: str) -> list[tuple[str, str, bool]]:
    out = []
    for d in split_top(body, ";"):
        if ":" not in d: continue
        k, v = d.split(":", 1)
        k, v = k.strip().lower() if not k.strip().startswith("--") else k.strip(), v.strip()
        imp = bool(re.search(r"!\s*important\s*$", v))
        v = re.sub(r"!\s*important\s*$", "", v).strip()
        out.append((k, v, imp))
    return out


SIZE_TOK = re.compile(r"^(?:[\d.]+(?:px|em|rem|%|vw|vh|vmin|vmax|ch|ex|pt|cqw|cqi)|0|(?:clamp|max|min|calc)\(.*\)|xx-small|x-small|small|medium|large|x-large|xx-large|larger|smaller)$", re.S)


def font_shorthand(v: str):
    """font: 단축형 → (크기, 행간 또는 None, 글꼴 목록). 시스템 글꼴 낱말(caption 등)·inherit 는 None"""
    if v in ("inherit", "initial", "unset", "revert"):
        return None
    toks = [t for t in split_top(re.sub(r"\s*/\s*", "/", v), " ") if t]
    for i, t in enumerate(toks):
        size, lh = (split_top(t, "/") + [None])[:2] if "/" in t else (t, None)
        if SIZE_TOK.match(size.strip()):
            fam = " ".join(toks[i + 1:]).strip()
            return (size.strip(), lh.strip() if lh else "normal", fam) if fam else None
    return None


def size_px(size: str) -> float | None:
    """제목 크기 어림 (px). clamp/max 는 가장 큰 px 값"""
    nums = [float(x) for x in re.findall(r"([\d.]+)px", size)]
    if nums: return max(nums)
    m = re.match(r"([\d.]+)(em|rem)$", size)
    return float(m.group(1)) * 16 if m else None


def fam_names(fam: str) -> list[str]:
    return [x.strip() for x in split_top(fam, ",")]


def bare(name: str) -> str:
    return name.strip().strip("\"'")


def extend_family(fam: str, cfg: dict) -> str:
    """영어 글꼴 바로 뒤에 그 언어 짝 글꼴을 잇는다. 고칠 것이 없으면 그대로"""
    names = fam_names(fam)
    for i, n in enumerate(names):
        b = bare(n)
        if "only" in cfg:
            add = cfg["only"].get(b)
        else:
            role = ROLE.get(b)
            add = cfg.get(role) if role else None
        if add:
            add = [a for a in add if bare(a) not in {bare(x) for x in names}]
            if not add: return fam
            return ",".join(names[:i + 1] + add + names[i + 1:])
    return fam


def track(v: str) -> str:
    """한중일 자간: 넓은 영어 대문자 자간을 줄인다"""
    m = re.fullmatch(r"(-?)(\d*\.?\d+)em", v.strip())
    if not m: return v
    x = float(m.group(2)) * (-1 if m.group(1) else 1)
    if x > 0.04: x = min(0.08, 0.02 + (x - 0.02) * 0.25)
    elif x < -0.025: x = -0.02
    else: return v
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return (s.replace("0.", ".", 1) if s.startswith(("0.", "-0.")) else s).replace("-0.", "-.") + "em"


def heading_like(sel: str) -> bool:
    if LEAD_SKIP.search(sel): return False
    return any(LEAD_HEAD.search(re.split(r"[\s>+~]+", s.strip())[-1]) for s in split_top(sel, ","))


def lead(lh: str, size: str | None, sel: str, steps: tuple[float, float, float]) -> str:
    """두 줄로 갈 수 있는 제목의 좁은 행간을 넓힌다. 숫자만 쓴 행간(1.05 같은)만 다룬다"""
    if not re.fullmatch(r"\d*\.?\d+", lh or "") or not heading_like(sel): return lh
    x, px = float(lh), (size_px(size) if size else None) or 0
    if x >= steps[2]: return lh
    return f"{steps[0] if px >= 28 else steps[1]:g}"


def prefix_selector(sel: str, lang: str) -> str:
    out = []
    for s in split_top(sel, ","):
        s = s.strip()
        if not s: continue
        if s.startswith(":root"):
            out.append(f":root:lang({lang}){s}")      # :root:lang(ko):root …  (한 단계 강하게, 같은 요소)
        elif re.match(r"html(?![\w-])", s):
            out.append(f"html:root:lang({lang}){s[4:]}")
        else:
            out.append(f":root:lang({lang}) {s}")
    return ",".join(out)


def rules_for(items, lang: str, cfg: dict, props: set[str]) -> list[str]:
    out = []
    for pre, body in items:
        if isinstance(body, list):
            if re.match(r"@(media|container|supports|layer)\b", pre):
                inner = rules_for(body, lang, cfg, props)
                if inner: out.append(pre + "{" + "".join(inner) + "}")
            continue
        if pre.startswith("@") or not pre: continue
        new = []
        for k, v, imp in decls(body):
            bang = "!important" if imp else ""
            if k in FONT_VARS and "family" in props:
                new.append(f"{k}:{extend_family(v, cfg)}{bang}")
            elif k == "font-family" and "family" in props:
                new.append(f"font-family:{extend_family(v, cfg)}{bang}")
            elif k == "font":
                fs = font_shorthand(v)
                if not fs: continue
                size, lh, fam = fs
                if "family" in props:
                    new.append(f"font-family:{extend_family(fam, cfg)}{bang}")
                if "lead" in props:
                    new.append(f"line-height:{lead(lh, size, pre, cfg['lead'])}{bang}")
            elif k == "line-height" and "lead" in props:
                size = next((dv for dk, dv, _ in decls(body) if dk == "font-size"), None)
                new.append(f"line-height:{lead(v, size, pre, cfg['lead'])}{bang}")
            elif k == "letter-spacing" and "track" in props:
                new.append(f"letter-spacing:{track(v)}{bang}")
        if new:
            out.append(prefix_selector(pre, lang) + "{" + ";".join(new) + "}")
    return out


# ── 글꼴 파일 선언 ─────────────────────────────────────────────────────────────
def pretendard_faces() -> list[tuple[str, str]]:
    """공식 CSS(pretendard.css)에서 조각마다 (파일, unicode-range)"""
    css = (HERE / PRETENDARD / "pretendard.css").read_text(encoding="utf-8")
    faces = re.findall(r"url\(\./woff2-dynamic-subset/([^)]+)\).*?unicode-range:\s*([^;]+);", css, flags=re.S)
    if len(faces) != 92:
        sys.exit(f"[type] Pretendard 조각이 92개여야 하는데 {len(faces)}개입니다")
    return faces


def face_css(lang: str, cfg: dict) -> str:
    out = []
    if "pretendard" in cfg.get("self", []):
        for f, ur in pretendard_faces():
            out.append(
                "@font-face{font-family:\"Pretendard Variable\";font-style:normal;font-display:swap;font-weight:45 920;"
                f"src:url({PRETENDARD}/{f}) format(\"woff2-variations\"),url({PRETENDARD}/{f}) format(\"woff2\");unicode-range:{ur.strip()}}}"
            )
    if "galmuri" in cfg.get("self", []):
        # 갈무리9 는 9px 격자 점 글꼴. Doto 대문자 높이에 맞추려고 90% 로 그리고, 굵기 하나뿐이라 어떤 굵기에도 같은 파일 (억지 굵게 막음)
        out.append(
            "@font-face{font-family:\"WWP LED KO\";font-style:normal;font-display:swap;font-weight:100 900;size-adjust:90%;"
            f"src:url({GALMURI}) format(\"woff2\");unicode-range:U+3131-318E,U+AC00-D7A3}}"
        )
    return "\n".join(out)


def global_css(lang: str, cfg: dict) -> str:
    r = f":root:lang({lang})"
    out = []
    if cfg.get("cjk") or cfg.get("rtl"):
        # 한글·한자·아랍 글자에는 기울임 글꼴이 없다. 억지로 기울이지 않게 (영어 글자는 그대로 기울임 글꼴).
        # 기울임만 막는다: 작은 대문자(신문 날짜줄 all-small-caps)까지 막으면 큰 대문자로 그려져 신문이 넘친다 (12-17 검사)
        out.append(f"{r}{{font-synthesis:weight small-caps}}")
        # 안드로이드 위젯 요일(큰 글자 한 줄, 행간 1.1): 한중일·아랍 글꼴은 글자 몸통이 영어보다 커서 아래 날짜 줄과 겹친다
        out.append(f"{r} .wag b{{line-height:1.3}}")
    if lang in ("ja", "zh"):
        # 한자·가나와 영어·숫자 사이에 1/8 칸 띄움 (지원하는 브라우저만)
        out.append(f"{r}{{text-autospace:normal}}")
    if lang == "ja":
        # 일본어 제목은 글자 단위가 아니라 말마디(文節)에서 줄을 바꾼다 ("変 / わり" 처럼 낱말 가운데서 갈라지지 않게, Chrome 119+)
        out.append(f"{r} :is(h1,h2,h3,h4,.pnm){{word-break:auto-phrase}}")
    if lang == "ko":
        # 어절 단위 줄바꿈(keep-all)에서 칸보다 긴 한 낱말(주소·긴 고유명사)은 칸 안에서 끊는다
        out.append(f"{r} #v2root,{r} body{{overflow-wrap:break-word}}")
    return "\n".join(out)


def page_css(doc: str) -> tuple[str, list[str]]:
    html = (PROTO / doc).read_text(encoding="utf-8")
    m = re.search(r"<body[^>]*>", html)
    head, body = (html[:m.start()], html[m.end():]) if m else (html, "")
    css = "\n".join(re.findall(r"<style>(.*?)</style>", head, flags=re.S) + re.findall(r"<style>(.*?)</style>", body, flags=re.S))
    fonts = re.findall(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)"', html)
    return strip_comments(css), fonts


def preload_slices(lang: str, n: int = 6) -> list[str]:
    """사전에 나오는 글자 빈도로, 거의 모든 화면에 쓰이는 Pretendard 조각 몇 개를 고른다 (운영이 미리 받는다)"""
    p = PROTO / "i18n" / f"{lang}.js"
    t = p.read_text(encoding="utf-8")
    d = json.loads(t[t.index("{", t.index("WWPL10N.add(")): t.rindex("}") + 1])
    cnt = Counter(ch for v in d.get("text", {}).values() for ch in v if "\uac00" <= ch <= "\ud7a3")
    ranges = []
    for f, ur in pretendard_faces():
        rs = []
        for part in ur.split(","):
            a, _, b = part.strip()[2:].partition("-")
            rs.append((int(a, 16), int(b or a, 16)))
        ranges.append((f, rs))
    score = Counter()
    for ch, c in cnt.items():
        o = ord(ch)
        for f, rs in ranges:
            if any(a <= o <= b for a, b in rs):
                score[f] += c; break
    total = sum(cnt.values()) or 1
    picked, acc = [], 0
    for f, c in score.most_common():
        if len(picked) >= n or acc / total >= 0.8: break
        picked.append(f"{PRETENDARD}/{f}"); acc += c
    return picked


def subset_galmuri(src: str) -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    cps = set(range(0x3131, 0x318F))
    for hi in range(0xB0, 0xC9):           # KS X 1001 완성형 한글 2,350자 (EUC-KR B0A1~C8FE)
        for lo in range(0xA1, 0xFF):
            try: cps.add(ord(bytes([hi, lo]).decode("euc-kr")))
            except UnicodeDecodeError: pass
    f = TTFont(src)
    have = [c for c in cps if c in f.getBestCmap()]
    opt = subset.Options(); opt.flavor = "woff2"; opt.layout_features = ["*"]; opt.name_IDs = ["*"]; opt.notdef_outline = True
    s = subset.Subsetter(opt); s.populate(unicodes=have); s.subset(f)
    f.flavor = "woff2"; f.save(HERE / GALMURI)
    print(f"[type] 갈무리9 부분 글꼴 {len(have)}자 → {GALMURI}")


def build() -> dict:
    docs = {"": page_css("index.html"), ".pages": page_css("pages.html")}
    parsed = {k: parse(css) for k, (css, _) in docs.items()}
    manifest = {"app": docs[""][1], "pages": docs[".pages"][1], "langs": {}}
    banner = ("/* 자동 생성 파일, 손으로 고치지 마세요. 원본: design/prototype/type/build.py (시안 CSS 를 읽어 만듦)\n"
              " * 글꼴: Pretendard (c) Kil Hyung-jin, 갈무리 (c) Lee Minseo, SIL Open Font License 1.1 (fonts/ 의 LICENSE.txt) */\n")
    for lang, cfg in LANGS.items():
        props = {"family"}
        if cfg.get("cjk"):
            props |= {"track", "lead"}; cfg["lead"] = LEAD_CJK
        elif cfg.get("rtl"):
            props |= {"lead"}; cfg["lead"] = LEAD_AR
        g = f"https://fonts.googleapis.com/css2?{cfg['google']}&display=swap"
        for suffix, items in parsed.items():
            # 언어 전체 규칙(global_css)은 맨 뒤: 같은 세기의 시안 규칙 복사본(.wag b 행간 등)보다 나중이어야 이긴다
            parts = [banner, face_css(lang, cfg), "\n".join(rules_for(items, lang, cfg, props)), global_css(lang, cfg)]
            (HERE / f"{lang}{suffix}.css").write_text("\n".join(p for p in parts if p) + "\n", encoding="utf-8")
        manifest["langs"][lang] = {"google": g, "preload": preload_slices(lang) if "pretendard" in cfg.get("self", []) else []}
    (HERE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    loader = {k: v["google"] for k, v in manifest["langs"].items()}
    (HERE / "type.js").write_text(
        "/* 자동 생성 파일 (design/prototype/type/build.py). 시안을 단독으로 볼 때 ?lang= 언어의 글씨체 묶음을 읽습니다.\n"
        " * 운영 /v2 는 V2App·V2Pages 가 manifest.json 을 보고 같은 파일을 읽어서 이 로더를 쓰지 않습니다 */\n"
        "(function(){var q=/[?&]lang=([a-zA-Z]{2})/.exec(location.search),l=String(window.WWP_LANG||(q&&q[1])||'en').toLowerCase(),"
        f"G={json.dumps(loader)};"
        "if(!G[l]||!document.currentScript)return;document.documentElement.lang=l;"
        "var b=document.currentScript.src.replace(/[^/]*$/,''),p=/pages\\.html$/.test(location.pathname)?'.pages':'';"
        "document.write('<link rel=\"stylesheet\" href=\"'+G[l]+'\"><link rel=\"stylesheet\" href=\"'+b+l+p+'.css\">')})();\n",
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    if "--galmuri" in sys.argv:
        subset_galmuri(sys.argv[sys.argv.index("--galmuri") + 1])
    m = build()
    for lang in LANGS:
        sizes = [(HERE / f"{lang}{s}.css").stat().st_size for s in ("", ".pages")]
        print(f"[type] {lang}: {sizes[0] // 1024}KB + pages {sizes[1] // 1024}KB, 미리 받기 {len(m['langs'][lang]['preload'])}조각")
