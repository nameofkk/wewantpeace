"""Claude(Anthropic) API 연결 — 무료 Groq/Gemini 가 한도에 걸렸을 때 이어받는 유료 폴백.

2026-12-12 실측(24시간): Gemini 성공 430 / 429 거절 9,526, Groq 성공 268 / 거절 1,795,
기사 묶음 분류 1,149회 중 71회만 성공(약 6%). 나머지 기사는 키워드 규칙으로 분류되고 있었다.

원칙
- 무료 제공자를 먼저 쓴다. Claude 는 무료가 막혔을 때만 불린다(ai_config 우선순위).
- ANTHROPIC_API_KEY 가 없으면 아무 것도 바뀌지 않는다(지금 동작 그대로).
- 모델은 CLAUDE_MODEL 로 바꿀 수 있고 기본은 가장 싼 Claude Haiku 5.5.
- 매번 똑같이 보내는 긴 안내문(system)은 프롬프트 캐싱으로 재사용한다(캐시 읽기는 입력가의 1/10).
- thinking 은 끈다(분류·번역에는 필요 없고 출력 토큰 = 비용).

기존 코드는 OpenAI 형식(client.chat.completions.create → resp.choices[0].message.content)을 쓰므로,
호출부를 고치지 않도록 같은 모양의 얇은 어댑터를 공식 anthropic SDK 위에 둔다.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from types import SimpleNamespace
from typing import Any, Optional

logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
USE_CLAUDE = bool(ANTHROPIC_API_KEY)

# ── 서킷 브레이커 (Groq/Gemini 와 같은 패턴, Redis 로 전 프로세스 공유) ──────────────
_RATE_BLOCK_KEY = "ai:claude_blocked"
_UNAVAILABLE_KEY = "ai:claude_unavailable"
_mem_rate_blocked_until = 0.0
_mem_unavailable_until = 0.0


def _redis():
    from worker.ai_config import _get_redis_sync
    return _get_redis_sync()


def mark_claude_rate_limited(seconds: float = 60.0) -> None:
    global _mem_rate_blocked_until
    _mem_rate_blocked_until = time.monotonic() + seconds
    try:
        _redis().set(_RATE_BLOCK_KEY, "1", ex=int(seconds) + 5)
    except Exception:
        pass
    logger.warning("Claude rate limit — %.0f초 차단", seconds)


def mark_claude_unavailable(seconds: float = 3600.0, reason: str = "") -> None:
    """키 오류·크레딧 소진처럼 재시도로 안 풀리는 상태."""
    global _mem_unavailable_until
    _mem_unavailable_until = time.monotonic() + seconds
    try:
        _redis().set(_UNAVAILABLE_KEY, "1", ex=int(seconds))
    except Exception:
        pass
    logger.warning("Claude 사용 불가로 표시 (%.0f분): %s", seconds / 60, reason[:160])


def is_claude_blocked() -> bool:
    now = time.monotonic()
    if now < _mem_rate_blocked_until or now < _mem_unavailable_until:
        return True
    try:
        r = _redis()
        return bool(r.exists(_RATE_BLOCK_KEY) or r.exists(_UNAVAILABLE_KEY))
    except Exception:
        return False


def claude_ready() -> bool:
    return USE_CLAUDE and not is_claude_blocked()


# ── 호출 ─────────────────────────────────────────────────────────────────────

_client = None


def _get_anthropic(timeout: float):
    global _client
    import anthropic
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY, max_retries=1)
    return _client.with_options(timeout=timeout)


_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


def _clean_json_text(text: str) -> str:
    """JSON 만 달라고 해도 ```json 울타리를 두를 때가 있어 벗겨 낸다."""
    t = _FENCE_RE.sub("", (text or "").strip()).strip()
    if t and t[0] not in "{[":
        start = t.find("{")
        end = t.rfind("}")
        if 0 <= start < end:
            t = t[start:end + 1]
    return t


def _handle_error(exc: Exception) -> None:
    """한도·키·크레딧 오류를 서킷 브레이커에 반영 (예외는 호출부로 다시 던진다)."""
    try:
        import anthropic
    except Exception:
        return
    if isinstance(exc, anthropic.RateLimitError):
        wait = 60.0
        try:
            ra = exc.response.headers.get("retry-after")
            if ra:
                wait = max(5.0, min(float(ra), 900.0))
        except Exception:
            pass
        mark_claude_rate_limited(wait)
    elif isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        mark_claude_unavailable(3600.0, str(exc))
    elif isinstance(exc, anthropic.BadRequestError) and "credit balance" in str(exc).lower():
        mark_claude_unavailable(3600.0, str(exc))


def _caller_name() -> str:
    """이 모듈·ai_config 밖에서 Claude 를 부른 첫 함수 이름 (사용량 로그용)."""
    import sys
    f = sys._getframe(1)
    while f is not None:
        fn = f.f_code.co_filename
        if not (fn.endswith("claude_client.py") or fn.endswith("ai_config.py")):
            return f.f_code.co_name
        f = f.f_back
    return "?"


def create_message(
    system: str,
    user: str,
    max_tokens: int,
    json_mode: bool = False,
    timeout: float = 30.0,
    model: Optional[str] = None,
) -> str:
    """Claude 한 번 호출해 텍스트를 돌려준다. 실패하면 예외."""
    sys_text = system
    if json_mode:
        sys_text = system + "\n\nReturn only the JSON object. No markdown fences, no extra text."
    system_blocks: list[dict[str, Any]] = [{"type": "text", "text": sys_text}]
    # 512토큰 미만이면 캐시가 안 걸릴 뿐 오류는 아니다. 짧은 번역 안내문에도 그대로 붙여 둔다.
    system_blocks[-1]["cache_control"] = {"type": "ephemeral"}
    try:
        msg = _get_anthropic(timeout).messages.create(
            model=model or CLAUDE_MODEL,
            max_tokens=max_tokens,
            system=system_blocks,
            thinking={"type": "disabled"},
            messages=[{"role": "user", "content": user}],
        )
    except Exception as exc:
        _handle_error(exc)
        raise
    if msg.stop_reason == "refusal":
        raise RuntimeError("Claude refusal")
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    try:
        u = msg.usage
        # 운영 로그로 하루 사용량·비용을 잴 수 있게 INFO 로 남긴다 (어느 기능이 불렀는지 함께)
        logger.info("Claude 사용: caller=%s in=%s cache_read=%s cache_write=%s out=%s",
                    _caller_name(), u.input_tokens, u.cache_read_input_tokens or 0,
                    u.cache_creation_input_tokens or 0, u.output_tokens)
    except Exception:
        pass
    return _clean_json_text(text) if json_mode else text.strip()


class _Completions:
    def __init__(self, timeout: float):
        self._timeout = timeout

    def create(self, model=None, messages=None, max_tokens: int = 1024, response_format=None, **_ignored):
        """OpenAI chat.completions.create 와 같은 모양. temperature·reasoning_effort 등은 무시한다
        (Claude Haiku 5.5 는 기본값이 아닌 temperature 를 받지 않는다)."""
        system = "\n\n".join(m["content"] for m in (messages or []) if m.get("role") == "system")
        user = "\n\n".join(m["content"] for m in (messages or []) if m.get("role") == "user")
        json_mode = bool(response_format and response_format.get("type") == "json_object")
        text = create_message(system, user, max_tokens=max_tokens, json_mode=json_mode,
                              timeout=self._timeout, model=CLAUDE_MODEL)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


class ClaudeChatAdapter:
    """ai_config.get_client() 가 provider == "claude" 일 때 돌려주는 객체."""

    def __init__(self, timeout: float = 30.0):
        self.chat = SimpleNamespace(completions=_Completions(timeout))


# ── 번역 ─────────────────────────────────────────────────────────────────────

_LANG_NAMES = {
    "en": "English", "ko": "Korean", "zh": "Simplified Chinese", "es": "Spanish", "ar": "Arabic",
    "pt": "Portuguese", "fr": "French", "ja": "Japanese", "ru": "Russian", "id": "Indonesian",
    "de": "German", "uk": "Ukrainian",
}

_TRANSLATE_SYSTEM = (
    "You translate conflict and world-news text for a news app. Translate the user's text into {target}. "
    "Keep numbers, dates, casualty counts and proper names exactly as in the source. "
    "Output only the translation, nothing else."
)


def claude_translate(text: str, target: str, timeout: float = 20.0) -> Optional[str]:
    """짧은 글 하나를 번역. 쓸 수 없거나 실패하면 None."""
    if not text or not claude_ready():
        return None
    target_name = _LANG_NAMES.get(target, target)
    try:
        out = create_message(_TRANSLATE_SYSTEM.format(target=target_name), text,
                             max_tokens=min(2000, 200 + len(text) * 2), timeout=timeout)
        return out or None
    except Exception as e:
        logger.warning("Claude 번역 실패(→%s): %s", target, str(e)[:120])
        return None


def parse_json(text: str) -> Any:
    return json.loads(_clean_json_text(text))
