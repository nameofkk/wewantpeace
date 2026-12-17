"""웹 결제(Dodo Payments) 정기 구독 해지.

웹 구독은 Dodo 가 매달·매년 카드에서 돈을 뺀다. 우리 DB 만 'cancelled' 로 바꾸면 Dodo 는 그대로 결제하고,
다음 갱신 웹훅이 구독을 되살렸다("해지했는데 돈이 나감", 2026-12 점검). 그래서 해지는 늘 Dodo API 로 먼저 하고,
Dodo 가 해지 상태를 돌려준 뒤에만 우리 DB 를 바꾼다.

쓰는 곳
- POST /subscriptions/cancel: 이번 결제 기간이 끝나면 해지 (이미 낸 기간은 그대로 쓴다)
- DELETE /auth/account: 바로 해지 (지운 계정은 쓸 사람이 없고, 지운 뒤엔 사용자가 해지할 길도 없다)
- subscription.renewed 웹훅: 해지한 구독이 그래도 갱신되면 해지를 다시 요청

Dodo API: PATCH /subscriptions/{id} (SDK client.subscriptions.update)
- cancel_at_next_billing_date=True: 결제 기간 끝에 해지
- status="cancelled": 바로 해지
두 인자 모두 requirements 최저 버전(dodopayments 1.87.0)부터 있다. 해지 전에 GET 으로 지금 상태를 먼저 본다.
이미 끝난 구독에 PATCH 를 보내 오류가 나지 않게 하고, 같은 요청을 여러 번 해도 결과가 같게 하려는 것이다.
Dodo 가 모르는 구독 id(404, 예: 시험 모드 때 남은 기록)는 이 환경에서 결제될 수 없으니 'not_found' 로 돌려준다.
404 를 오류로 보면 그런 기록이 하나만 있어도 그 사람은 영영 탈퇴를 못 한다.
"""
from __future__ import annotations

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from dodopayments import DodoPayments, NotFoundError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.models.subscription import Subscription

logger = logging.getLogger(__name__)

# Dodo 에서 더는 결제하지 않는 상태
ENDED = frozenset({"cancelled", "expired", "failed"})

# 우리 DB 에서 아직 끝나지 않은(쓸 수 있거나 결제가 걸려 있을 수 있는) 상태
_LIVE_IN_DB = ("active", "trial", "grace_period", "billing_retry", "cancelled")


class DodoCancelError(RuntimeError):
    """Dodo 가 해지를 확인해 주지 않았다 (API 오류, 키 없음, 응답이 해지 상태가 아님)."""


def _client() -> DodoPayments:
    if not settings.dodo_api_key:
        raise DodoCancelError("DODO_API_KEY 가 설정되지 않음")
    return DodoPayments(bearer_token=settings.dodo_api_key, environment=settings.dodo_environment)


async def _run(work):
    """SDK 는 동기 함수라 스레드에서 돌린다 (요청 처리 루프를 막지 않게). 모든 실패를 DodoCancelError 하나로 모은다."""
    try:
        return await asyncio.to_thread(work)
    except DodoCancelError:
        raise
    except Exception as e:  # noqa: BLE001 - 결제사 오류는 종류와 상관없이 '확인 못 받음'
        raise DodoCancelError(f"{type(e).__name__}: {e}") from e


async def fetch(dodo_subscription_id: str):
    """Dodo 에서 구독을 읽기만 한다 (아무것도 바꾸지 않음). Dodo 가 모르는 id(404)면 None.
    읽지 못하면 DodoCancelError. (scripts/fix_dodo_cancelled_subscriptions.py 미리보기용)"""
    def work():
        try:
            return _client().subscriptions.retrieve(dodo_subscription_id)
        except NotFoundError:
            return None

    return await _run(work)


async def cancel_at_period_end(dodo_subscription_id: str) -> str:
    """이번 결제 기간이 끝나면 해지한다. 그때까지는 이미 낸 기간을 쓴다.

    돌려주는 값 (모두 'Dodo 가 다음 결제를 하지 않음'이 확인된 경우)
    - "scheduled": 지금 해지 예약을 걸었다
    - "already_scheduled": 이미 해지 예약이 걸려 있었다
    - "already_ended": Dodo 에서 이미 끝난 구독이다
    - "not_found": Dodo 가 모르는 구독 id 다 (404)
    확인을 못 받으면 DodoCancelError.
    """
    def work() -> str:
        client = _client()
        try:
            current = client.subscriptions.retrieve(dodo_subscription_id)
        except NotFoundError:
            return "not_found"
        if current.status in ENDED:
            return "already_ended"
        if current.cancel_at_next_billing_date:
            return "already_scheduled"
        res = client.subscriptions.update(dodo_subscription_id, cancel_at_next_billing_date=True)
        if res.cancel_at_next_billing_date or res.status in ENDED:
            return "scheduled"
        raise DodoCancelError(
            f"Dodo 응답이 해지 예약 상태가 아님: status={res.status} "
            f"cancel_at_next_billing_date={res.cancel_at_next_billing_date}"
        )

    return await _run(work)


async def cancel_now(dodo_subscription_id: str) -> str:
    """지금 바로 해지한다. 남은 기간 환불은 하지 않는다 (환불은 Dodo 관리 화면에서 따로).

    돌려주는 값
    - "cancelled": 지금 해지했다
    - "already_ended": Dodo 에서 이미 끝난 구독이다
    - "not_found": Dodo 가 모르는 구독 id 다 (404)
    확인을 못 받으면 DodoCancelError.
    """
    def work() -> str:
        client = _client()
        try:
            current = client.subscriptions.retrieve(dodo_subscription_id)
        except NotFoundError:
            return "not_found"
        if current.status in ENDED:
            return "already_ended"
        res = client.subscriptions.update(dodo_subscription_id, status="cancelled")
        if res.status in ENDED:
            return "cancelled"
        raise DodoCancelError(f"Dodo 응답이 해지 상태가 아님: status={res.status}")

    return await _run(work)


def _aware(t: datetime) -> datetime:
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


async def end_web_subscriptions_for_deleted_account(user_id: uuid.UUID, db: AsyncSession) -> int:
    """계정을 지우기 전에, 이 계정의 웹(Dodo) 정기 구독을 Dodo 에서 바로 해지하고 우리 기록도 끝낸다.

    - 이 계정에 있었던 Dodo 구독 id 를 전부 Dodo 에 물어본다. 우리 DB 에선 끝났는데 Dodo 에선 아직 결제 중인 옛 기록
      (2026-12-12 전 DB 만 바꾼 해지, 요금제를 바꿀 때 DB 만 정리된 옛 구독)도 여기서 같이 끊긴다.
    - 하나라도 Dodo 확인을 못 받으면 DodoCancelError. 부르는 쪽은 계정을 지우지 말아야 한다.
      다시 시도하면 이미 해지된 구독은 'already_ended' 로 건너뛴다. Dodo 가 모르는 id(404)는 막지 않는다.
    - 스토어(Google Play·App Store) 구독은 건드리지 않는다. 화면이 스토어에서 해지하라고 먼저 안내한다.

    돌려주는 값: Dodo 에서 지금 해지한 구독 수.
    """
    rows = (await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.platform == "dodopayments",
            Subscription.dodo_subscription_id.isnot(None),
        )
    )).scalars().all()
    if not rows:
        return 0

    outcomes: dict[str, str] = {}
    for sub in rows:
        sid = sub.dodo_subscription_id
        if sid not in outcomes:
            outcomes[sid] = await cancel_now(sid)
            log = logger.warning if outcomes[sid] == "not_found" else logger.info
            log("계정 삭제: Dodo 구독 해지 user=%s dodo_sub=%s 결과=%s", user_id, sid, outcomes[sid])

    # Dodo 가 모두 확인해 준 뒤에만 우리 기록을 바꾼다. 지운 계정이라 남은 기간도 지금 끝낸다.
    end_rows_now(rows)
    await db.flush()
    return sum(1 for v in outcomes.values() if v == "cancelled")


def end_rows_now(rows) -> None:
    """우리 DB 의 구독 행을 지금 끝낸다 (Dodo 는 건드리지 않음). 이미 끝난 행(expired 등)은 그대로 둔다.
    Dodo 에서 결제가 멈춘 것을 확인한 뒤에만 부를 것."""
    now = datetime.now(timezone.utc)
    for sub in rows:
        if sub.status not in _LIVE_IN_DB:
            continue
        sub.status = "cancelled"
        sub.auto_renewing = False
        if not sub.cancelled_at:
            sub.cancelled_at = now
        if sub.expires_at is None or _aware(sub.expires_at) > now:
            sub.expires_at = now
        sub.next_billing_at = None
        sub.updated_at = now
