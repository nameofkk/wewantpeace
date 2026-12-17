"""언어 출처(language_source): 기기 언어 자동 저장은 사용자가 직접 고른 언어를 덮지 않는다."""
import pytest

from backend.app.models.user import User, UserPreference
from backend.app.routers.me import PreferencesPatch, update_preferences


async def _user(db, uid: str) -> User:
    user = User(firebase_uid=uid, plan="free")
    db.add(user)
    await db.flush()
    return user


@pytest.mark.asyncio
async def test_device_language_saved_for_new_account(db):
    user = await _user(db, "lang-src-001")
    out = await update_preferences(PreferencesPatch(language="ja", language_source="device"), user, db)
    assert out.language == "ja"
    assert out.language_source == "device"


@pytest.mark.asyncio
async def test_device_does_not_overwrite_chosen(db):
    user = await _user(db, "lang-src-002")
    await update_preferences(PreferencesPatch(language="ko", language_source="chosen"), user, db)
    out = await update_preferences(PreferencesPatch(language="es", language_source="device"), user, db)
    assert out.language == "ko"
    assert out.language_source == "chosen"


@pytest.mark.asyncio
async def test_chosen_overwrites_device_and_chosen(db):
    user = await _user(db, "lang-src-003")
    await update_preferences(PreferencesPatch(language="fr", language_source="device"), user, db)
    out = await update_preferences(PreferencesPatch(language="ar", language_source="chosen"), user, db)
    assert (out.language, out.language_source) == ("ar", "chosen")
    out = await update_preferences(PreferencesPatch(language="en", language_source="chosen"), user, db)
    assert (out.language, out.language_source) == ("en", "chosen")


@pytest.mark.asyncio
async def test_language_without_source_keeps_source(db):
    """예전 화면처럼 language 만 보내면 바꾸되 출처는 그대로 둔다."""
    user = await _user(db, "lang-src-004")
    await update_preferences(PreferencesPatch(language="id", language_source="device"), user, db)
    out = await update_preferences(PreferencesPatch(language="pt"), user, db)
    assert (out.language, out.language_source) == ("pt", "device")


@pytest.mark.asyncio
async def test_new_preferences_default_to_english(db):
    user = await _user(db, "lang-src-005")
    pref = UserPreference(user_id=user.id)
    db.add(pref)
    await db.flush()
    assert pref.language == "en"
    assert pref.language_source is None
