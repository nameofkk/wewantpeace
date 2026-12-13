"""서비스가 다루는 언어 목록 — 서버 쪽 한 곳.

- SUPPORTED_LANGS: 사용자가 설정에 저장할 수 있는 언어. 지금 화면은 ko/en 만 고를 수 있지만,
  화면 쪽 다국어 작업(원래 세션 몫)이 끝나면 같은 목록을 쓴다.
  10개는 공개 통계로 만든 임시안(2026-12-12). GA4 언어·가입 국가로 확정 예정.
- 이슈 제목 기계 번역 대상은 환경 변수 TRANSLATION_TARGET_LANGS(쉼표 구분)로만 켠다.
  화면이 그 언어를 아직 못 보여 주는데 미리 번역하면 돈만 나가므로 기본값은 비어 있다(꺼짐).
"""
import os

SUPPORTED_LANGS: tuple[str, ...] = ("ko", "en", "zh", "es", "ar", "pt", "fr", "ja", "ru", "id")

# ko 는 issue_clusters.title_ko, en 은 title 에 이미 있으므로 번역 대상이 아니다
_BUILTIN = {"ko", "en"}


def normalize_lang(value: str | None) -> str | None:
    """'pt-BR', 'ZH' 같은 값을 두 글자 코드로. 지원하지 않으면 None."""
    if not value:
        return None
    code = value.strip().lower().replace("_", "-").split("-")[0]
    return code if code in SUPPORTED_LANGS else None


def translation_target_langs() -> list[str]:
    raw = os.getenv("TRANSLATION_TARGET_LANGS", "")
    out: list[str] = []
    for part in raw.split(","):
        code = normalize_lang(part)
        if code and code not in _BUILTIN and code not in out:
            out.append(code)
    return out
