"""요금제 개편 테스트 공용 도구: 사용자 만들기, 로그인한 테스트 클라이언트."""
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient

import backend.app.core.auth as auth_mod
from backend.app.core.limiter import limiter
from backend.app.main import app
from backend.app.models.user import User, UserPreference


async def make_user(db, plan: str = "free", *, email: Optional[str] = None, lang: Optional[str] = None,
                    tz: Optional[str] = None, display_name: Optional[str] = None, **pref) -> User:
    u = User(firebase_uid=f"t-{uuid.uuid4()}", plan=plan, email=email, display_name=display_name)
    db.add(u)
    await db.flush()
    p = UserPreference(user_id=u.id, **pref)
    if lang:
        p.language = lang
    if tz:
        p.timezone = tz
    db.add(p)
    await db.flush()
    return u


@asynccontextmanager
async def client(db, user: Optional[User] = None, redis=None):
    """user 가 None 이면 로그인 안 한 사람. redis 를 주면 get_redis 를 그것으로 바꾼다."""
    async def _db():
        yield db

    async def _user():
        if user is None:
            raise HTTPException(401, detail="인증이 필요합니다.")
        return user

    async def _optional():
        return user

    app.dependency_overrides[auth_mod.get_db] = _db
    app.dependency_overrides[auth_mod.get_current_user] = _user
    app.dependency_overrides[auth_mod.get_optional_user] = _optional
    patched = []
    if redis is not None:
        import backend.app.core.redis as redis_mod
        import backend.app.routers.business_tools as bt
        import backend.app.routers.sources as src
        for mod in (redis_mod, bt, src):
            if hasattr(mod, "get_redis"):
                patched.append((mod, mod.get_redis))
                mod.get_redis = lambda: redis
        app.dependency_overrides[redis_mod.get_redis] = lambda: redis
    was_enabled = limiter.enabled
    limiter.enabled = False
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield c
    finally:
        limiter.enabled = was_enabled
        for mod, fn in patched:
            mod.get_redis = fn
        app.dependency_overrides.clear()
