"""Pro+ 후원 혜택 (/supporters) 테스트.

- 명단은 본인이 켰을 때만, 돈 낸 Pro+ 만, 관리자가 가리면 빠짐
- 체험·프로모·무료·만료 구독은 명단에 못 올림
- 이름·한마디 길이·주소 금지
- 운영 노트: 제목은 누구나, 본문은 Pro+
- 새 기능 먼저 보기: Pro+ 만, preview 상태만
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.app.core.auth import get_current_user, get_db, get_optional_user
from backend.app.core.database import Base
from backend.app.main import app
from backend.app.models.subscription import Subscription
from backend.app.models.supporter import EarlyAccessFeature, OperatorNote, SupporterProfile  # noqa: F401
from backend.app.models.user import User

NOW = datetime.now(timezone.utc)


@pytest.fixture(scope="module")
async def engine():
    eng = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest.fixture
async def db(engine) -> AsyncSession:
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as session:
        async with session.begin():
            yield session
            await session.rollback()


async def make_user(db, plan="free", role="user", status="active") -> User:
    u = User(firebase_uid=f"uid-{uuid.uuid4()}", plan=plan, role=role, status=status)
    db.add(u)
    await db.flush()
    return u


async def add_sub(db, user, *, plan="pro_plus", status="active", platform="dodopayments", amount=999,
                  expires_at=None, started_at=None):
    s = Subscription(
        user_id=user.id, plan=plan, status=status, platform=platform, amount=amount,
        expires_at=expires_at, started_at=started_at or NOW - timedelta(days=40),
    )
    db.add(s)
    await db.flush()
    return s


class as_user:
    """with as_user(db, user) as c: — 그 사람으로 로그인한 클라이언트 (user=None 이면 비로그인)."""

    def __init__(self, db, user):
        self.db, self.user = db, user

    async def __aenter__(self):
        async def _db():
            yield self.db

        async def _user():
            if self.user is None:
                from fastapi import HTTPException
                raise HTTPException(401)
            return self.user

        async def _opt():
            return self.user

        app.dependency_overrides[get_db] = _db
        app.dependency_overrides[get_current_user] = _user
        app.dependency_overrides[get_optional_user] = _opt
        self.c = AsyncClient(transport=ASGITransport(app=app), base_url="http://t")
        return self.c

    async def __aexit__(self, *exc):
        await self.c.aclose()
        app.dependency_overrides.clear()


# ── 후원자 명단 ─────────────────────────────────────────────────────────────

async def test_wall_is_opt_in_and_paid_only(db):
    paid = await make_user(db, "pro_plus")
    await add_sub(db, paid, expires_at=NOW + timedelta(days=20))
    quiet = await make_user(db, "pro_plus")  # 돈 냈지만 명단에 안 올림
    await add_sub(db, quiet)

    async with as_user(db, None) as c:
        r = await c.get("/supporters")
        assert r.status_code == 200
        assert r.json()["total"] == 0  # 아무도 켜지 않았으면 비어 있음

    async with as_user(db, paid) as c:
        r = await c.get("/supporters/me")
        assert r.json()["eligible"] is True
        assert r.json()["visible_on_wall"] is False
        r = await c.put("/supporters/me", json={"listed": True, "display_name": "  Mina  ", "message": "평화를 응원해요"})
        assert r.status_code == 200, r.text
        assert r.json()["visible_on_wall"] is True
        assert r.json()["profile"]["display_name"] == "Mina"

    async with as_user(db, None) as c:
        body = (await c.get("/supporters")).json()
        assert body["total"] == 1
        s = body["supporters"][0]
        assert s["display_name"] == "Mina" and s["message"] == "평화를 응원해요"
        assert s["since"] == (NOW - timedelta(days=40)).strftime("%Y-%m")
        # 이메일·회원 id 같은 건 나가지 않음
        assert set(s) == {"display_name", "anonymous", "message", "since"}


# 요금제 개편(2026-12-14): Pro+ 를 없애고 후원 혜택을 돈을 낸 Pro·업무용 전체로 넓혔다.
# 그래서 유료 Pro 는 이제 벽에 오를 수 있다(아래 test_paid_pro_can_list).
@pytest.mark.parametrize("kind", ["free", "trial", "promo", "expired", "admin_override"])
async def test_not_paid_pro_plus_cannot_list(db, kind):
    if kind == "free":
        u = await make_user(db, "free")
    elif kind == "trial":
        u = await make_user(db, "pro_plus")
        await add_sub(db, u, status="trial", platform="trial", amount=0, expires_at=NOW + timedelta(days=5))
    elif kind == "promo":
        u = await make_user(db, "pro_plus")
        await add_sub(db, u, platform="promo:THREADS", amount=0, expires_at=NOW + timedelta(days=5))
    elif kind == "expired":
        u = await make_user(db, "pro_plus")
        await add_sub(db, u, expires_at=NOW - timedelta(days=1))
    else:  # 관리자가 손으로 Pro+ 로 바꾼 사람(구독 기록 없음)
        u = await make_user(db, "pro_plus")

    async with as_user(db, u) as c:
        assert (await c.get("/supporters/me")).json()["eligible"] is False
        r = await c.put("/supporters/me", json={"listed": True, "display_name": "X"})
        assert r.status_code == 403
        assert r.json()["detail"]["code"] == "PAID_PRO_PLUS_REQUIRED"
        # 내리기·지우기는 언제나 됨
        assert (await c.put("/supporters/me", json={"listed": False})).status_code == 200
        assert (await c.delete("/supporters/me")).status_code == 200


async def test_cancelled_but_not_expired_still_counts(db):
    u = await make_user(db, "pro_plus")
    await add_sub(db, u, status="cancelled", expires_at=NOW + timedelta(days=10))
    async with as_user(db, u) as c:
        assert (await c.put("/supporters/me", json={"listed": True})).status_code == 200
    async with as_user(db, None) as c:
        body = (await c.get("/supporters")).json()
        assert body["total"] == 1
        assert body["supporters"][0]["anonymous"] is True  # 이름 비우면 익명


async def test_wall_drops_when_subscription_ends_and_returns(db):
    u = await make_user(db, "pro_plus")
    sub = await add_sub(db, u, expires_at=NOW + timedelta(days=3))
    async with as_user(db, u) as c:
        await c.put("/supporters/me", json={"listed": True, "display_name": "Kim"})
    sub.expires_at = NOW - timedelta(minutes=1)
    await db.flush()
    async with as_user(db, None) as c:
        assert (await c.get("/supporters")).json()["total"] == 0
    # 설정은 남아 있다가 다시 구독하면 다시 보임
    await add_sub(db, u, expires_at=NOW + timedelta(days=30))
    async with as_user(db, None) as c:
        assert (await c.get("/supporters")).json()["total"] == 1


async def test_deleted_account_not_on_wall(db):
    u = await make_user(db, "pro_plus")
    await add_sub(db, u)
    async with as_user(db, u) as c:
        await c.put("/supporters/me", json={"listed": True, "display_name": "Bye"})
    u.status = "deleted"
    await db.flush()
    async with as_user(db, None) as c:
        assert (await c.get("/supporters")).json()["total"] == 0


@pytest.mark.parametrize("name,message,code", [
    ("x" * 41, None, "TOO_LONG"),
    ("ok", "y" * 141, "TOO_LONG"),
    ("ok", "visit https://spam.example", "NO_LINKS"),
    ("buy at shop.com", None, "NO_LINKS"),
    ("ok", "follow @someone", "NO_LINKS"),
])
async def test_text_rules(db, name, message, code):
    u = await make_user(db, "pro_plus")
    await add_sub(db, u)
    async with as_user(db, u) as c:
        r = await c.put("/supporters/me", json={"listed": True, "display_name": name, "message": message})
        assert r.status_code == 422
        assert r.json()["detail"]["code"] == code


async def test_control_chars_stripped(db):
    u = await make_user(db, "pro_plus")
    await add_sub(db, u)
    async with as_user(db, u) as c:
        r = await c.put("/supporters/me", json={"listed": True, "display_name": "Le​o\n  Park"})
        assert r.json()["profile"]["display_name"] == "Leo Park"


async def test_admin_can_hide(db):
    admin = await make_user(db, "free", role="admin")
    u = await make_user(db, "pro_plus")
    await add_sub(db, u)
    async with as_user(db, u) as c:
        await c.put("/supporters/me", json={"listed": True, "display_name": "Rude"})
    async with as_user(db, u) as c:
        assert (await c.post(f"/supporters/admin/wall/{u.id}/hide", json={"hidden": True})).status_code == 403
    async with as_user(db, admin) as c:
        wall = (await c.get("/supporters/admin/wall")).json()["profiles"]
        assert any(p["user_id"] == str(u.id) and p["paid_pro_plus"] for p in wall)
        assert (await c.post(f"/supporters/admin/wall/{u.id}/hide", json={"hidden": True})).status_code == 200
    async with as_user(db, None) as c:
        assert (await c.get("/supporters")).json()["total"] == 0
    async with as_user(db, u) as c:
        me = (await c.get("/supporters/me")).json()
        assert me["profile"]["hidden_by_admin"] is True and me["visible_on_wall"] is False


async def test_paid_pro_can_list(db):
    u = await make_user(db, "pro")
    await add_sub(db, u, plan="pro", amount=699)
    async with as_user(db, u) as c:
        assert (await c.get("/supporters/me")).json()["eligible"] is True
        r = await c.put("/supporters/me", json={"listed": True, "display_name": "X"})
        assert r.status_code == 200, r.text


async def test_perks_text(db):
    async with as_user(db, None) as c:
        body = (await c.get("/supporters/perks")).json()
        assert body["plan"] == "pro"
        assert [p["key"] for p in body["perks"]] == ["supporter_wall", "operator_notes", "early_access"]


# ── 운영 노트 ───────────────────────────────────────────────────────────────

async def test_operator_notes_flow(db):
    admin = await make_user(db, "free", role="admin")
    free = await make_user(db, "free")
    plus = await make_user(db, "pro_plus")  # 체험·프로모여도 Pro+ 면 읽을 수 있음

    async with as_user(db, admin) as c:
        r = await c.post("/supporters/admin/notes", json={
            "month": "2026-12", "title_ko": "12월 운영 노트", "title_en": "December note",
            "body_ko": "본문", "body_en": "Body",
        })
        assert r.status_code == 201, r.text
        draft_id = r.json()["id"]
        assert r.json()["status"] == "draft"
        assert (await c.post("/supporters/admin/notes", json={
            "month": "2026-13", "title_ko": "a", "title_en": "a", "body_ko": "a", "body_en": "a",
        })).status_code == 422

    async with as_user(db, None) as c:
        assert (await c.get("/supporters/notes")).json()["notes"] == []  # 초안은 안 보임

    async with as_user(db, admin) as c:
        r = await c.patch(f"/supporters/admin/notes/{draft_id}", json={"publish": True})
        assert r.json()["status"] == "published" and r.json()["published_at"]

    async with as_user(db, free) as c:
        listing = (await c.get("/supporters/notes")).json()
        assert listing["can_read"] is False
        assert listing["notes"][0]["title_en"] == "December note"
        assert "body_en" not in listing["notes"][0]
        r = await c.get(f"/supporters/notes/{draft_id}")
        assert r.status_code == 403 and r.json()["detail"]["code"] == "PLAN_REQUIRED"

    async with as_user(db, plus) as c:
        assert (await c.get("/supporters/notes")).json()["can_read"] is True
        r = await c.get(f"/supporters/notes/{draft_id}")
        assert r.status_code == 200 and r.json()["body_ko"] == "본문"

    async with as_user(db, admin) as c:
        await c.patch(f"/supporters/admin/notes/{draft_id}", json={"publish": False})
    async with as_user(db, plus) as c:
        assert (await c.get(f"/supporters/notes/{draft_id}")).status_code == 404


# ── 새 기능 먼저 보기 ────────────────────────────────────────────────────────

async def test_early_access(db):
    admin = await make_user(db, "free", role="admin")
    pro = await make_user(db, "pro")
    plus = await make_user(db, "pro_plus")

    async with as_user(db, admin) as c:
        r = await c.post("/supporters/admin/early-access", json={
            "key": "globe_time_machine", "name_ko": "지구본 타임머신", "name_en": "Globe time machine",
            "link": "/v2", "status": "preview",
        })
        assert r.status_code == 201, r.text
        fid = r.json()["id"]
        await c.post("/supporters/admin/early-access", json={
            "key": "secret_thing", "name_ko": "준비 중", "name_en": "WIP",
        })
        assert (await c.post("/supporters/admin/early-access", json={
            "key": "globe_time_machine", "name_ko": "a", "name_en": "a",
        })).status_code == 409
        assert (await c.post("/supporters/admin/early-access", json={
            "key": "Bad Key", "name_ko": "a", "name_en": "a",
        })).status_code == 422
        assert (await c.post("/supporters/admin/early-access", json={
            "key": "evil", "name_ko": "a", "name_en": "a", "link": "javascript:alert(1)",
        })).status_code == 422

    free = await make_user(db, "free")
    async with as_user(db, free) as c:
        assert (await c.get("/supporters/early-access")).status_code == 403
    async with as_user(db, pro) as c:
        assert (await c.get("/supporters/early-access")).status_code == 200

    async with as_user(db, plus) as c:
        feats = (await c.get("/supporters/early-access")).json()["features"]
        assert [f["key"] for f in feats] == ["globe_time_machine"]  # hidden 은 안 보임

    async with as_user(db, admin) as c:
        await c.patch(f"/supporters/admin/early-access/{fid}", json={"status": "released"})
    async with as_user(db, plus) as c:
        assert (await c.get("/supporters/early-access")).json()["features"] == []


async def test_admin_routes_need_admin(db):
    u = await make_user(db, "pro_plus")
    async with as_user(db, u) as c:
        assert (await c.get("/supporters/admin/notes")).status_code == 403
        assert (await c.get("/supporters/admin/early-access")).status_code == 403
        assert (await c.get("/supporters/admin/wall")).status_code == 403
