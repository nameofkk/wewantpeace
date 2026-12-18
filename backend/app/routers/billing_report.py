"""
/admin/billing/* 가입자·구독자 현황과 결제 상태 점검 (관리자 전용, 읽기만 함)

한 번 부르면 아래를 한 화면 분량의 JSON 으로 돌려준다.
- 가입자: 전체, 최근 7일·30일 신규
- 지금 구독자: 돈 낸 유료 / 무료 체험 / 프로모(무료 코드)로 나눠서, 사람 수(중복 없이) 기준
  - 유료는 결제 경로(web·android·ios)·플랜(pro·pro_plus)·결제 주기(월·연·평생)·상태(자동 갱신 중·해지 예약·결제 문제)별
- 최근 30일 흐름: 새 유료 전환, 끝난 유료 구독, 매출(통화별), 환불, 체험 → 유료 전환율
- 점검: 회원 등급과 구독 기록이 서로 안 맞는 경우(혜택만 있고 구독 없음 / 돈 냈는데 무료 / 만료일 지난 활성 구독)

기준은 /admin/stats 와 같다 (_active_not_expired, _IS_PROMO_SUB 재사용).
GET /summary 는 DB 를 바꾸지 않는다.

POST /sync-google-refunds 는 구글 환불 목록(최근 30일)을 받아 결제 기록에 '환불' 줄을 맞춰 넣고,
주문마다 누가(손님·개발자·구글) 왜 환불했는지 돌려준다. 같은 일을 worker 가 하루 한 번 한다.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db, require_admin
from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User
from backend.app.routers.admin import _IS_PROMO_SUB, _active_not_expired

router = APIRouter(prefix="/admin/billing", tags=["admin-billing"])

SAMPLE_LIMIT = 20  # 점검 항목마다 보여 줄 회원 id 개수


def _aware(dt: datetime | None) -> datetime | None:
    """SQLite(테스트)는 tz 없는 값을 돌려줄 때가 있어 UTC 로 맞춘다."""
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _is_promo(sub: Subscription) -> bool:
    return (sub.platform or "").startswith("promo:") and (sub.amount or 0) == 0


def _paid_state(sub: Subscription) -> str:
    """유료 구독의 지금 상태를 사람이 읽기 쉬운 세 갈래로."""
    if sub.status in ("grace_period", "billing_retry"):
        return "payment_problem"  # 결제 실패 후 유예·재시도 중
    if sub.status == "cancelled" or not sub.auto_renewing:
        return "cancel_scheduled"  # 자동 갱신 끔, 만료일까지 사용
    return "renewing"


@router.get("/summary")
async def billing_summary(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    d7, d30, d60 = now - timedelta(days=7), now - timedelta(days=30), now - timedelta(days=60)

    # ── 가입자 ────────────────────────────────────────────────────────────────
    not_deleted = User.status != "deleted"
    total_users = (await db.execute(select(func.count()).select_from(User).where(not_deleted))).scalar() or 0
    new_7d = (await db.execute(
        select(func.count()).select_from(User).where(not_deleted, User.created_at >= d7)
    )).scalar() or 0
    new_30d = (await db.execute(
        select(func.count()).select_from(User).where(not_deleted, User.created_at >= d30)
    )).scalar() or 0
    plan_rows = (await db.execute(
        select(User.plan, func.count()).where(not_deleted).group_by(User.plan)
    )).all()

    # ── 지금 유효한 구독 ─────────────────────────────────────────────────────
    paid_subs = (await db.execute(
        select(Subscription).where(_active_not_expired(now), ~_IS_PROMO_SUB)
    )).scalars().all()
    promo_subs = (await db.execute(
        select(Subscription).where(_active_not_expired(now), _IS_PROMO_SUB)
    )).scalars().all()
    trial_subs = (await db.execute(
        select(Subscription).where(
            Subscription.status == "trial",
            Subscription.expires_at.isnot(None),
            Subscription.expires_at > now,
        )
    )).scalars().all()

    # 한 사람이 행을 여러 개 가질 수 있어(갈아타기 등) 사람 기준으로는 가장 최근 행 하나만 센다.
    def latest_per_user(subs):
        best: dict = {}
        for s in subs:
            cur = best.get(s.user_id)
            if cur is None or _aware(s.created_at) > _aware(cur.created_at):
                best[s.user_id] = s
        return best

    paid_by_user = latest_per_user(paid_subs)
    trial_by_user = {u: s for u, s in latest_per_user(trial_subs).items() if u not in paid_by_user}
    promo_by_user = {
        u: s for u, s in latest_per_user(promo_subs).items()
        if u not in paid_by_user and u not in trial_by_user
    }

    by_platform, by_plan, by_interval, by_state = Counter(), Counter(), Counter(), Counter()
    matrix = defaultdict(int)
    for s in paid_by_user.values():
        state = _paid_state(s)
        by_platform[s.platform] += 1
        by_plan[s.plan] += 1
        by_interval[s.billing_interval or "monthly"] += 1
        by_state[state] += 1
        matrix[(s.platform, s.plan, s.billing_interval or "monthly", state)] += 1

    trial_by_platform = Counter(s.platform for s in trial_by_user.values())
    promo_by_code = Counter((s.platform or "").removeprefix("promo:") for s in promo_by_user.values())

    # ── 최근 30일 흐름 ───────────────────────────────────────────────────────
    # 새 유료 전환: 첫 성공 결제가 30일 안에 있는 사람
    first_paid_rows = (await db.execute(
        select(PaymentHistory.user_id, func.min(PaymentHistory.created_at))
        .where(PaymentHistory.status == "success", PaymentHistory.amount > 0)
        .group_by(PaymentHistory.user_id)
    )).all()
    first_paid_at = {uid: _aware(ts) for uid, ts in first_paid_rows}
    new_paid_30d = sum(1 for ts in first_paid_at.values() if ts and ts >= d30)

    ended_paid_30d = (await db.execute(
        select(func.count()).select_from(Subscription).where(
            Subscription.status == "expired",
            Subscription.updated_at >= d30,
            ~_IS_PROMO_SUB,
            Subscription.platform != "trial",
            Subscription.amount > 0,
        )
    )).scalar() or 0

    pay_rows = (await db.execute(
        select(PaymentHistory.platform, PaymentHistory.currency, PaymentHistory.status,
               func.count(), func.coalesce(func.sum(PaymentHistory.amount), 0))
        .where(PaymentHistory.created_at >= d30)
        .group_by(PaymentHistory.platform, PaymentHistory.currency, PaymentHistory.status)
    )).all()
    revenue_30d, refunds_30d, failed_30d = [], [], []
    for platform, currency, status, cnt, total in pay_rows:
        row = {"platform": platform, "currency": currency, "count": cnt, "amount_minor": int(total)}
        if status == "success":
            revenue_30d.append(row)
        elif status == "refunded":
            refunds_30d.append(row)
        elif status == "failed":
            failed_30d.append(row)

    # 체험 → 유료: 8~60일 전에 체험을 시작한 사람(체험 7일이 끝난 사람) 중, 체험 시작 뒤 성공 결제가 있는 비율
    trial_starts = (await db.execute(
        select(Subscription.user_id, func.min(Subscription.trial_start))
        .where(Subscription.trial_start.isnot(None))
        .group_by(Subscription.user_id)
    )).all()
    cohort = [(uid, _aware(ts)) for uid, ts in trial_starts
              if ts and d60 <= _aware(ts) <= now - timedelta(days=8)]
    converted = 0
    if cohort:
        cohort_ids = [uid for uid, _ in cohort]
        paid_after = (await db.execute(
            select(PaymentHistory.user_id, func.max(PaymentHistory.created_at))
            .where(PaymentHistory.user_id.in_(cohort_ids),
                   PaymentHistory.status == "success", PaymentHistory.amount > 0)
            .group_by(PaymentHistory.user_id)
        )).all()
        last_paid = {uid: _aware(ts) for uid, ts in paid_after}
        converted = sum(1 for uid, ts in cohort if last_paid.get(uid) and last_paid[uid] >= ts)

    # ── 점검: 등급과 구독 기록이 맞는가 ─────────────────────────────────────
    entitled_ids = set(paid_by_user) | set(trial_by_user) | set(promo_by_user)
    paying_users = (await db.execute(
        select(User.id, User.plan, User.admin_plan_override).where(not_deleted, User.plan != "free")
    )).all()
    plan_without_sub = [str(uid) for uid, _plan, override in paying_users
                        if not override and uid not in entitled_ids]

    free_ids = set()
    if paid_by_user:
        free_ids = {uid for (uid,) in (await db.execute(
            select(User.id).where(User.id.in_(list(paid_by_user)), User.plan == "free")
        )).all()}
    paid_but_free = [str(uid) for uid in paid_by_user if uid in free_ids]

    zombie_rows = (await db.execute(
        select(Subscription.id).where(
            Subscription.status.in_(["active", "trial"]),
            Subscription.expires_at.isnot(None),
            Subscription.expires_at < now,
        )
    )).all()

    return {
        "generated_at": now.isoformat(),
        "users": {
            "total": total_users,
            "new_7d": new_7d,
            "new_30d": new_30d,
            "by_plan_field": {plan: cnt for plan, cnt in plan_rows},
        },
        "subscribers_now": {
            "paid": len(paid_by_user),
            "trial": len(trial_by_user),
            "promo": len(promo_by_user),
            "paid_by_platform": dict(by_platform),
            "paid_by_plan": dict(by_plan),
            "paid_by_interval": dict(by_interval),
            "paid_by_state": dict(by_state),
            "paid_detail": [
                {"platform": p, "plan": pl, "interval": iv, "state": st, "count": c}
                for (p, pl, iv, st), c in sorted(matrix.items())
            ],
            "trial_by_platform": dict(trial_by_platform),
            "promo_by_code": dict(promo_by_code),
        },
        "last_30d": {
            "new_paid_users": new_paid_30d,
            "ended_paid_subscriptions": ended_paid_30d,
            "revenue": revenue_30d,
            "refunds": refunds_30d,
            "failed_payments": failed_30d,
            "trial_cohort_8_to_60d": {
                "started": len(cohort),
                "converted_to_paid": converted,
                "rate_pct": round(converted / len(cohort) * 100, 1) if cohort else None,
            },
        },
        "checks": {
            "plan_without_subscription": {
                "count": len(plan_without_sub), "sample_user_ids": plan_without_sub[:SAMPLE_LIMIT],
                "meaning": "회원 등급은 유료인데 지금 유효한 구독·체험·프로모가 없음 (관리자 수동 지정 제외)",
            },
            "paid_but_free": {
                "count": len(paid_but_free), "sample_user_ids": paid_but_free[:SAMPLE_LIMIT],
                "meaning": "유효한 유료 구독이 있는데 회원 등급이 free",
            },
            "expired_but_active": {
                "count": len(zombie_rows),
                "sample_subscription_ids": [str(r[0]) for r in zombie_rows[:SAMPLE_LIMIT]],
                "meaning": "만료일이 지났는데 상태가 active/trial 로 남은 구독 행",
            },
        },
        "notes": [
            "금액은 최소 단위(센트 등)이고 통화가 섞여 있어 통화별로 따로 더했어요.",
            "사람 수는 중복 없이 셌어요. 유료가 있으면 체험·프로모에서는 빼요.",
        ],
    }


@router.post("/sync-google-refunds")
async def sync_google_refunds_now(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """구글 플레이 환불 목록과 결제 기록을 지금 맞춘다. 여러 번 눌러도 같은 환불은 한 번만 남는다."""
    from backend.app.services.google_refunds import sync_google_refunds

    try:
        result = await sync_google_refunds(db)
    except Exception as e:  # 권한 없음(403)·키 없음 등: 무엇이 막혔는지 그대로 보여 준다
        raise HTTPException(502, detail=f"구글 환불 목록을 받지 못했어요: {str(e)[:300]}")
    return result
