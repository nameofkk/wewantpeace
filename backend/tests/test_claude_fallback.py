"""Claude 유료 폴백·번역 저장 관련 테스트 (실제 API 는 부르지 않는다)."""
from types import SimpleNamespace

import worker.ai_config as ai_config
import worker.claude_client as cc
import worker.processor.normalizer as nz
import worker.translate_tasks as tt
from backend.app.core.languages import normalize_lang, translation_target_langs


class _FakeRedis:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def set(self, k, v, ex=None, nx=False):
        self.d[k] = v
        return True

    def exists(self, k):
        return k in self.d

    def ttl(self, k):
        return -2

    def getset(self, k, v):
        old = self.d.get(k)
        self.d[k] = v
        return old


# ── 언어 목록 ────────────────────────────────────────────────────────────────

def test_normalize_lang():
    assert normalize_lang("pt-BR") == "pt"
    assert normalize_lang("ZH") == "zh"
    assert normalize_lang("ko") == "ko"
    assert normalize_lang("xx") is None
    assert normalize_lang("") is None


def test_translation_targets_default_off(monkeypatch):
    monkeypatch.delenv("TRANSLATION_TARGET_LANGS", raising=False)
    assert translation_target_langs() == []
    monkeypatch.setenv("TRANSLATION_TARGET_LANGS", "es, ja,ko,en,xx,es")
    assert translation_target_langs() == ["es", "ja"]  # ko/en 은 이미 있음, 모르는 값·중복 제외


# ── 제공자 순서: 무료 먼저, Claude 는 폴백 ───────────────────────────────────

def _providers(monkeypatch, groq=True, gemini=True, claude=True, groq_blocked=False, gemini_blocked=False,
               claude_blocked=False):
    monkeypatch.setitem(ai_config._PROVIDER_CONFIGURED, "groq", lambda: groq)
    monkeypatch.setitem(ai_config._PROVIDER_CONFIGURED, "gemini", lambda: gemini)
    monkeypatch.setitem(ai_config._PROVIDER_CONFIGURED, "claude", lambda: claude)
    monkeypatch.setitem(ai_config._PROVIDER_CONFIGURED, "openai", lambda: False)
    monkeypatch.setitem(ai_config._PROVIDER_BLOCKED, "groq", lambda: groq_blocked)
    monkeypatch.setitem(ai_config._PROVIDER_BLOCKED, "gemini", lambda: gemini_blocked)
    monkeypatch.setitem(ai_config._PROVIDER_BLOCKED, "claude", lambda: claude_blocked)


def test_free_providers_first(monkeypatch):
    _providers(monkeypatch)
    assert ai_config.get_current_provider() == "groq"
    _providers(monkeypatch, groq_blocked=True)
    assert ai_config.get_current_provider() == "gemini"
    _providers(monkeypatch, groq_blocked=True, gemini_blocked=True)
    assert ai_config.get_current_provider() == "claude"
    assert isinstance(ai_config.get_client(), cc.ClaudeChatAdapter)


def test_no_claude_key_keeps_old_behaviour(monkeypatch):
    _providers(monkeypatch, claude=False, groq_blocked=True, gemini_blocked=True)
    assert ai_config.get_current_provider() == "groq"  # 예전처럼 막힌 무료 제공자를 다시 시도


def test_batch_provider_falls_back_to_claude(monkeypatch):
    monkeypatch.setattr(ai_config, "USE_GEMINI", True)
    monkeypatch.setattr(ai_config, "is_gemini_rate_limited", lambda: True)
    monkeypatch.setattr(ai_config, "is_gemini_unavailable", lambda: False)
    monkeypatch.setattr(ai_config, "claude_ready", lambda: True)
    assert ai_config.get_batch_provider() == "claude"
    monkeypatch.setattr(ai_config, "claude_ready", lambda: False)
    assert ai_config.get_batch_provider() is None


def test_prefetch_uses_bigger_chunks_on_claude(monkeypatch):
    r = _FakeRedis()
    monkeypatch.setattr(ai_config, "_get_redis_sync", lambda: r)
    monkeypatch.setattr(ai_config, "get_batch_provider", lambda: "claude")
    monkeypatch.setattr(ai_config, "is_gemini_unavailable", lambda: True)
    monkeypatch.setattr(ai_config, "gemini_rate_block_remaining", lambda: 60.0)
    monkeypatch.setattr(cc, "claude_ready", lambda: True)
    monkeypatch.setattr(nz, "_ai_available", lambda: True)
    monkeypatch.setattr(nz, "_translate_to_english", lambda t, lang: t)
    calls = []

    def fake_batch(items):
        calls.append(len(items))
        return [("conflict", "airstrike", 70, "IL", "제목", "본문") for _ in items]

    monkeypatch.setattr(nz, "_classify_batch_with_ai", fake_batch)
    items = [(f"Israeli airstrike hits Gaza city number {i} killing several people", f"Airstrike hits Gaza {i}")
             for i in range(45)]
    # Gemini 가 하루 한도로 막혀 있어도 Claude 가 있으면 멈추지 않고, 20건씩 묶는다
    assert nz.prefetch_ai_classification(items) == 45
    assert calls == [20, 20, 5]


# ── 어댑터 ───────────────────────────────────────────────────────────────────

def test_adapter_returns_openai_shape(monkeypatch):
    seen = {}

    class _Msgs:
        def create(self, **kw):
            seen.update(kw)
            return SimpleNamespace(
                stop_reason="end_turn",
                content=[SimpleNamespace(type="text", text='```json\n{"same": true}\n```')],
                usage=SimpleNamespace(input_tokens=1, cache_read_input_tokens=0,
                                      cache_creation_input_tokens=0, output_tokens=1),
            )

    monkeypatch.setattr(cc, "_get_anthropic", lambda timeout: SimpleNamespace(messages=_Msgs()))
    resp = cc.ClaudeChatAdapter().chat.completions.create(
        model="ignored",
        messages=[{"role": "system", "content": "SYS"}, {"role": "user", "content": "U"}],
        temperature=0.3, max_tokens=50, response_format={"type": "json_object"}, reasoning_effort="minimal",
    )
    assert resp.choices[0].message.content == '{"same": true}'
    assert seen["model"] == cc.CLAUDE_MODEL
    assert seen["thinking"] == {"type": "disabled"}
    assert "temperature" not in seen
    assert seen["system"][-1]["cache_control"] == {"type": "ephemeral"}
    assert seen["system"][0]["text"].startswith("SYS")


def test_translation_falls_back_to_claude_when_gtx_blocked(monkeypatch):
    r = _FakeRedis()
    monkeypatch.setattr(nz, "_get_translate_redis", lambda: r)
    monkeypatch.setattr(nz, "_is_translate_blocked", lambda: True)
    monkeypatch.setattr(nz, "_google_translate", lambda *a: (_ for _ in ()).throw(AssertionError("gtx 호출됨")))
    monkeypatch.setattr(nz, "_claude_translate", lambda text, target: "Missile strike on Kharkiv")
    assert nz._translate_to_english("Ракетный удар по Харькову", "ru") == "Missile strike on Kharkiv"
    # 캐시에 들어가 두 번째는 아무 것도 부르지 않는다
    monkeypatch.setattr(nz, "_claude_translate", lambda *a: (_ for _ in ()).throw(AssertionError("다시 호출됨")))
    assert nz._translate_to_english("Ракетный удар по Харькову", "ru") == "Missile strike on Kharkiv"


def test_translation_without_claude_returns_original(monkeypatch):
    r = _FakeRedis()
    monkeypatch.setattr(nz, "_get_translate_redis", lambda: r)
    monkeypatch.setattr(nz, "_is_translate_blocked", lambda: True)
    monkeypatch.setattr(cc, "USE_CLAUDE", False)
    assert nz._translate_to_english("Ракетный удар", "ru") == "Ракетный удар"


# ── 배치 번역 결과 처리 ──────────────────────────────────────────────────────

def test_parse_translation_output_keeps_requested_only():
    out = tt.parse_translation_output('```json\n{"es": "Ataque", "ja": "", "fr": "x"}\n```', ["es", "ja"])
    assert out == {"es": "Ataque"}
    assert tt.parse_translation_output("not json", ["es"]) == {}


def test_numbers_must_match():
    src = "Strike kills 2,000 near Kharkiv on 12 December"
    assert tt.numbers_match(src, "El ataque mata a 2.000 cerca de Járkov el 12 de diciembre")
    assert tt.numbers_match(src, "12月12日、ハルキウ近郊で2000人死亡")
    assert tt.numbers_match(src, "مقتل ٢٠٠٠ قرب خاركيف في ١٢ ديسمبر")
    assert not tt.numbers_match(src, "El ataque mata a 200 cerca de Járkov el 12 de diciembre")
    assert tt.numbers_match("No numbers here", "Sin números")


def test_custom_id_fits_batch_limit():
    cid = tt.custom_id_for("0b5f3c1e-8d2a-4c7e-9f10-1234567890ab", tt.source_hash("x"))
    assert len(cid) <= 64


def test_custom_id_matches_batch_api_pattern():
    """Claude 묶음 API 는 custom_id 로 ^[a-zA-Z0-9_-]{1,64}$ 만 받는다 (":" 가 들어가면 묶음 전체 400)."""
    import re
    cid = tt.custom_id_for("0b5f3c1e-8d2a-4c7e-9f10-1234567890ab", tt.source_hash("Strike near Kharkiv"))
    assert re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", cid)


def test_split_custom_id_round_trip():
    h = tt.source_hash("Strike near Kharkiv")
    cid = tt.custom_id_for("0b5f3c1e-8d2a-4c7e-9f10-1234567890ab", h)
    issue_id, short_hash = tt.split_custom_id(cid)
    assert issue_id == "0b5f3c1e-8d2a-4c7e-9f10-1234567890ab"
    assert h.startswith(short_hash) and len(short_hash) == 12
