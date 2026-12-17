"""웹(Dodo) 구독 기록 한 번 정리 (2026-12-17, PR #56 후속).

왜 필요한가
- 결제 확정 웹훅(subscription.active)이 새 구독을 스스로 cancelled 로 정리하던 버그가 있었다(PR #56 에서 고침).
  그래서 결제 중인 정상 구독이 DB 에 cancelled 로 남아 있고, 그동안 해지 버튼이 404 다. → 되살린다.
- 2026-12-12 전 해지, 요금제를 바꿀 때 정리된 옛 구독, 관리자 free 전환은 우리 DB 만 cancelled 로 바꾸고
  Dodo 는 계속 결제 중일 수 있다. → 목록으로 보여 주고, 원하면 Dodo 에서 '기간 끝 해지'를 건다.
- 12-17 전 탈퇴는 Dodo 구독을 해지하지 않았다. → 원하면 Dodo 에서 바로 해지한다.

대상: platform='dodopayments' 이고 Dodo 구독 id 가 있는 행 중
  (가) status='cancelled' 이면서 auto_renewing=true (Dodo 확인을 받은 해지가 아님), 또는
  (나) 계정이 지워진 사용자(users.status='deleted')의 행

어떻게 판단하나: 행마다 Dodo 에 지금 상태를 물어본다(GET, 읽기만). Dodo 가 기준이다.
  분류
  - 활성화 버그: cancelled_at 과 started_at 이 같은 순간 (버그가 같은 시각 값을 둘 다 넣었다)
  - DB만 해지: 그 밖의 (가)
  - 지운 계정: (나)
  할 일
  - 되살림        활성화 버그 + Dodo 가 active·해지 예약 없음 → status=active, cancelled_at 비움, 자동 갱신 켬,
                  만료일·다음 결제일을 Dodo 의 다음 결제일로. 사용자 등급이 free 로 떨어져 있으면 되돌림
  - 해지 확인 표시 Dodo 에서 이미 끝났거나 해지 예약됨 → auto_renewing=false (이제 웹훅이 되살리지 않음)
  - Dodo 기간끝 해지 DB만 해지 + Dodo 가 아직 자동 결제 중 → Dodo 에 cancel_at_next_billing_date=true
  - Dodo 바로 해지  지운 계정 + Dodo 가 아직 결제 중 → Dodo 에 status=cancelled, 우리 기록도 지금 끝냄
  - 지운 계정 기록 끝냄 지운 계정 + Dodo 에선 이미 끝남 → 우리 기록만 끝냄
  - 직접 확인     Dodo 가 모르는 id(404), Dodo 상태가 on_hold·paused·past_due 등, Dodo 오류
  - 할 일 없음

환불은 하지 않는다. 'DB만 해지' 행은 해지일 뒤에 들어온 결제 수·금액을 보여 준다(환불 검토용).

사용법 (운영 DB 는 Railway 내부망 전용이라 backend 컨테이너 안에서 돌린다)
  railway ssh -s backend
  cd /app
  python scripts/fix_dodo_cancelled_subscriptions.py                     # 1) 미리보기: 아무것도 안 바꿈
  python scripts/fix_dodo_cancelled_subscriptions.py --sub sub_XXXX --apply   # 2) 한 건만 먼저 해 보기
  python scripts/fix_dodo_cancelled_subscriptions.py --apply             # 3) 우리 DB 만 고침 (Dodo 안 바꿈)
  python scripts/fix_dodo_cancelled_subscriptions.py --apply --cancel-at-dodo  # 4) Dodo 해지까지
여러 번 돌려도 된다. 고친 행은 다음 실행 때 대상에서 빠지고, Dodo 해지는 먼저 상태를 보고 필요할 때만 보낸다.
API 키·DB 주소는 컨테이너의 환경변수(DODO_API_KEY, DODO_ENVIRONMENT, DATABASE_URL)를 그대로 쓴다.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import and_, func, or_, select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from backend.app.models.subscription import PaymentHistory, Subscription  # noqa: E402
from backend.app.models.user import User  # noqa: E402
from backend.app.services import dodo_cancel  # noqa: E402

# 분류
SELF_CANCELLED = "활성화 버그"
DB_ONLY_CANCEL = "DB만 해지"
DELETED_ACCOUNT = "지운 계정"

# 할 일
RESTORE = "되살림"
CONFIRM = "해지 확인 표시"
DODO_PERIOD_END = "Dodo 기간끝 해지"
DODO_NOW = "Dodo 바로 해지"
END_DELETED = "지운 계정 기록 끝냄"
MANUAL = "직접 확인"
NOTHING = "할 일 없음"

# 할 일마다 필요한 실행 모드
_NEEDS_DODO_WRITE = {DODO_PERIOD_END, DODO_NOW}
_DB_FIX = {RESTORE, CONFIRM, END_DELETED}


@dataclass
class Finding:
    sub_id: str
    user_id: str
    dodo_id: str
    kind: str
    dodo_state: str = ""
    action: str = NOTHING
    result: str = "미리보기"
    notes: list[str] = field(default_factory=list)
    charges_after_cancel: int = 0
    charged_amount_after_cancel: int = 0
    currency: str = ""

    def line(self) -> str:
        extra = ""
        if self.charges_after_cancel:
            extra = (f" | 해지 뒤 결제 {self.charges_after_cancel}건 "
                     f"{self.charged_amount_after_cancel / 100:.2f} {self.currency} (환불 검토)")
        notes = f" | {'; '.join(self.notes)}" if self.notes else ""
        return (f"[{self.kind}] sub={self.sub_id} user={self.user_id} dodo={self.dodo_id}"
                f" | Dodo: {self.dodo_state} | 할 일: {self.action} | 결과: {self.result}{extra}{notes}")


def _aware(t: datetime | None) -> datetime | None:
    if t is None:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _fmt(t) -> str:
    t = _aware(t) if isinstance(t, datetime) else t
    return t.strftime("%Y-%m-%d") if isinstance(t, datetime) else "-"


def _is_self_cancelled(sub: Subscription) -> bool:
    return sub.cancelled_at is not None and sub.started_at is not None and sub.cancelled_at == sub.started_at


async def _candidates(db: AsyncSession, only: list[str] | None):
    q = (
        select(Subscription, User)
        .join(User, User.id == Subscription.user_id)
        .where(
            Subscription.platform == "dodopayments",
            Subscription.dodo_subscription_id.isnot(None),
            or_(
                and_(Subscription.status == "cancelled", Subscription.auto_renewing.is_(True)),
                User.status == "deleted",
            ),
        )
        .order_by(Subscription.created_at)
    )
    if only:
        q = q.where(Subscription.dodo_subscription_id.in_(only))
    return (await db.execute(q)).all()


async def _charges_after(db: AsyncSession, sub: Subscription) -> tuple[int, int, str]:
    if sub.cancelled_at is None:
        return 0, 0, ""
    row = (await db.execute(
        select(func.count(), func.coalesce(func.sum(PaymentHistory.amount), 0), func.max(PaymentHistory.currency))
        .where(
            PaymentHistory.subscription_id == sub.id,
            PaymentHistory.status == "success",
            PaymentHistory.created_at > sub.cancelled_at,
        )
    )).one()
    return int(row[0] or 0), int(row[1] or 0), str(row[2] or "")


async def _other_live_dodo_subs(db: AsyncSession, sub: Subscription) -> int:
    return (await db.execute(
        select(func.count()).select_from(Subscription).where(
            Subscription.user_id == sub.user_id,
            Subscription.id != sub.id,
            Subscription.platform == "dodopayments",
            Subscription.status.in_(["active", "grace_period", "billing_retry"]),
        )
    )).scalar_one()


def _db_row_ended(sub: Subscription) -> bool:
    """우리 DB 에서 이미 끝난 행인가 (지운 계정 정리 때 할 일이 없는 행)."""
    if sub.status == "expired":
        return True
    exp = _aware(sub.expires_at)
    return (sub.status == "cancelled" and not sub.auto_renewing
            and exp is not None and exp <= datetime.now(timezone.utc))


def _decide(kind: str, dodo, sub: Subscription) -> tuple[str, str]:
    """(Dodo 상태 설명, 할 일). dodo 는 SDK Subscription 또는 None(404)."""
    if dodo is None:
        state = "모르는 id (404)"
        if kind == DELETED_ACCOUNT:  # 지운 계정: Dodo 가 모르는 id 는 결제될 수 없으니 우리 기록만 끝낸다
            return state, (NOTHING if _db_row_ended(sub) else END_DELETED)
        return state, MANUAL
    status = dodo.status
    flag = bool(getattr(dodo, "cancel_at_next_billing_date", False))
    state = f"{status}" + (", 해지 예약됨" if flag else "") + f", 다음 결제 {_fmt(getattr(dodo, 'next_billing_date', None))}"
    ended = status in dodo_cancel.ENDED

    if kind == DELETED_ACCOUNT:
        if ended:
            return state, (NOTHING if _db_row_ended(sub) else END_DELETED)
        return state, DODO_NOW
    if ended or flag:
        return state, CONFIRM
    if status != "active":  # on_hold·paused·past_due·pending: 결제 상태가 애매하다
        return state, MANUAL
    return state, (RESTORE if kind == SELF_CANCELLED else DODO_PERIOD_END)


async def _restore(db: AsyncSession, sub: Subscription, user: User, dodo, now: datetime) -> list[str]:
    notes = []
    sub.status = "active"
    sub.cancelled_at = None
    sub.auto_renewing = True
    sub.updated_at = now
    nb = getattr(dodo, "next_billing_date", None)
    if nb and sub.billing_interval in ("monthly", "annual"):
        sub.next_billing_at = nb
        if sub.expires_at is None or _aware(nb) > _aware(sub.expires_at):
            sub.expires_at = nb
    if user.plan == "free" and not user.admin_plan_override:
        from backend.app.services.area_activation import sync_area_activation
        user.plan = sub.plan
        await sync_area_activation(user.id, sub.plan, db)
        notes.append(f"등급 free → {sub.plan} 되돌림")
    return notes


def _confirm(sub: Subscription, now: datetime) -> None:
    sub.auto_renewing = False
    if sub.status not in ("cancelled", "expired"):
        sub.status = "cancelled"
        if not sub.cancelled_at:
            sub.cancelled_at = now
    sub.updated_at = now


async def run(db: AsyncSession, *, apply: bool = False, cancel_at_dodo: bool = False,
              only: list[str] | None = None) -> list[Finding]:
    """정리 본체. apply=False 면 아무것도 바꾸지 않는다. cancel_at_dodo 는 apply 와 같이만 쓴다."""
    if cancel_at_dodo and not apply:
        raise ValueError("--cancel-at-dodo 는 --apply 와 같이 써야 합니다")

    findings: list[Finding] = []
    dodo_cache: dict[str, object] = {}
    deleted_users_done: set = set()

    for sub, user in await _candidates(db, only):
        if user.status == "deleted":
            kind = DELETED_ACCOUNT
        elif _is_self_cancelled(sub):
            kind = SELF_CANCELLED
        else:
            kind = DB_ONLY_CANCEL
        f = Finding(sub_id=str(sub.id), user_id=str(sub.user_id), dodo_id=sub.dodo_subscription_id, kind=kind)
        findings.append(f)

        sid = sub.dodo_subscription_id
        try:
            if sid not in dodo_cache:
                dodo_cache[sid] = await dodo_cancel.fetch(sid)
        except dodo_cancel.DodoCancelError as e:
            f.dodo_state, f.action, f.result = f"읽기 실패: {e}", MANUAL, "건너뜀"
            continue
        dodo = dodo_cache[sid]
        f.dodo_state, f.action = _decide(kind, dodo, sub)

        if kind == DB_ONLY_CANCEL:
            f.charges_after_cancel, f.charged_amount_after_cancel, f.currency = await _charges_after(db, sub)
            if sub.cancelled_at is None:
                f.notes.append("해지일 기록 없음(관리자 free 전환 등): 결제 내역은 Dodo 에서 확인")
        if kind == SELF_CANCELLED and f.action == RESTORE and await _other_live_dodo_subs(db, sub):
            f.notes.append("이 사용자에게 다른 활성 웹 구독도 있음: 이중 결제인지 확인")
        if kind == DELETED_ACCOUNT and f.action == DODO_NOW:
            f.notes.append("환불 여부는 Dodo 결제 내역에서 확인")

        if f.action in (MANUAL, NOTHING):
            f.result = "건너뜀" if f.action == MANUAL else "-"
            continue
        if not apply:
            continue
        if f.action in _NEEDS_DODO_WRITE and not cancel_at_dodo:
            f.result = "대기 (--cancel-at-dodo 필요)"
            continue

        # Dodo 를 바꾸는 할 일은 Dodo 가 확인해 준 뒤에만 DB 를 바꾼다. 그래서 실패하면 바뀐 것이 없고 되돌릴 것도 없다.
        now = datetime.now(timezone.utc)
        try:
            if f.action == RESTORE:
                f.notes += await _restore(db, sub, user, dodo, now)
            elif f.action == CONFIRM:
                _confirm(sub, now)
            elif f.action == END_DELETED:
                dodo_cancel.end_rows_now([sub])
            elif f.action == DODO_PERIOD_END:
                outcome = await dodo_cancel.cancel_at_period_end(sid)
                _confirm(sub, now)
                f.notes.append(f"Dodo 결과: {outcome}")
            elif f.action == DODO_NOW:
                if sub.user_id not in deleted_users_done:  # 이 사용자의 Dodo 구독을 한 번에 모두 해지하고 기록도 끝낸다
                    n = await dodo_cancel.end_web_subscriptions_for_deleted_account(sub.user_id, db)
                    deleted_users_done.add(sub.user_id)
                    f.notes.append(f"이 계정의 Dodo 구독 {n}개 해지")
        except dodo_cancel.DodoCancelError as e:
            f.result = f"실패: {e}"
            continue
        await db.commit()
        f.result = "적용함"

    return findings


def _summary(findings: list[Finding]) -> str:
    by_action: dict[str, int] = {}
    for f in findings:
        by_action[f.action] = by_action.get(f.action, 0) + 1
    refund = [f for f in findings if f.charges_after_cancel]
    lines = [f"대상 {len(findings)}건"]
    lines += [f"  {k}: {v}건" for k, v in sorted(by_action.items())]
    lines.append(f"  환불 검토(해지 뒤 결제 있음): {len(refund)}건")
    return "\n".join(lines)


def _parse(argv=None):
    p = argparse.ArgumentParser(description="웹(Dodo) 구독 기록 한 번 정리. 아무 옵션 없이 돌리면 미리보기만 한다.")
    p.add_argument("--apply", action="store_true", help="우리 DB 를 실제로 고친다 (Dodo 는 안 바꿈)")
    p.add_argument("--cancel-at-dodo", action="store_true",
                   help="--apply 와 같이: Dodo 에 해지 요청까지 보낸다 (DB만 해지 → 기간 끝 해지, 지운 계정 → 바로 해지)")
    p.add_argument("--sub", action="append", metavar="DODO_SUB_ID", help="이 Dodo 구독 id 만 (여러 번 줄 수 있음)")
    p.add_argument("--all", action="store_true", help="'할 일 없음' 행도 출력")
    args = p.parse_args(argv)
    if args.cancel_at_dodo and not args.apply:
        p.error("--cancel-at-dodo 는 --apply 와 같이 써야 합니다")
    return args


async def main(argv=None) -> None:
    args = _parse(argv)
    from backend.app.core.config import settings
    from backend.app.core.database import AsyncSessionLocal

    mode = "미리보기 (아무것도 안 바꿈)"
    if args.apply:
        mode = "DB 고침 + Dodo 해지 요청" if args.cancel_at_dodo else "DB 고침 (Dodo 안 바꿈)"
    db_host = str(settings.database_url).split("@")[-1].split("/")[0]
    print(f"모드: {mode} | Dodo 환경: {settings.dodo_environment} | DB: {db_host}")

    async with AsyncSessionLocal() as db:
        findings = await run(db, apply=args.apply, cancel_at_dodo=args.cancel_at_dodo, only=args.sub)
    for f in findings:
        if f.action != NOTHING or args.all:
            print(f.line())
    print(_summary(findings))


if __name__ == "__main__":
    asyncio.run(main())
