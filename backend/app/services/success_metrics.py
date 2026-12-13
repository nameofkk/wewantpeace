"""PRD 11장 '성공 지표'를 주(週) 단위로 계산한다. 읽기만 하고 DB 를 바꾸지 않는다.

북극성: 이번 주 "You're caught up"(오늘 브리핑 끝)까지 읽은 사람 수.

한 주 = 한국시간 월요일 0시 ~ 다음 월요일 0시 (admin.py·funnel.py 처럼 '하루' 경계를 KST 로 맞춘다).

지표마다 어디서 세는지:
- 화면 이벤트(app_events): caught_up, share_landing, watch_country_add, email_open
  → 화면은 이미 있는 POST /me/events 로 보내면 된다(로그인 안 한 사람도 session_id 로 셈).
- 원래 있는 표: users, user_areas, subscriptions, payment_history, issue_clusters,
  cluster_change_logs, reports, brief_subscribers, weekly_editions.

계산은 DB 종류(Postgres/SQLite 테스트)에 안 타도록 필요한 행만 가져와 파이썬에서 묶는다.
"""
from __future__ import annotations

import statistics
import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import and_, or_, select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.app_event import AppEvent
from backend.app.services.funnel import EV_DAILY_ACTIVE, KST

# ── 화면이 보내야 하는 이벤트 이름 (POST /me/events 의 name) ─────────────────
EV_CAUGHT_UP = "caught_up"            # "You're caught up" 이 화면에 보였을 때
EV_SHARE_LANDING = "share_landing"    # 공유 카드 링크(?ref=share...)로 들어왔을 때
EV_WATCH_COUNTRY_ADD = "watch_country_add"  # 이미 온보딩에서 보내는 이벤트
EV_EMAIL_OPEN = "email_open"          # 주간 메일 열람 픽셀(서버가 직접 적재)

_BACKFILL_SESSION = "backfill"
MAX_WEEKS = 26

# 정정 = 관리자가 손으로 고친 기록. PR #22(정정 기록 공개 목록)와 같은 기준.
CORRECTION_REASON = "admin_edit"
CORRECTION_FIELDS = ("title", "title_ko", "topic", "severity")


@dataclass(frozen=True)
class Week:
    start: datetime  # UTC aware (KST 월요일 0시)
    end: datetime    # UTC aware (다음 KST 월요일 0시, 포함 안 함)

    @property
    def label(self) -> str:
        return self.start.astimezone(KST).date().isoformat()

    @property
    def iso_week_key(self) -> str:
        y, w, _ = self.start.astimezone(KST).date().isocalendar()
        return f"{y}-W{w:02d}"


def _aware(dt: datetime | None) -> datetime | None:
    """SQLite(테스트)는 tz 없는 값을 돌려줘서 UTC 로 맞춘다."""
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _kst_day(dt: datetime) -> date:
    return _aware(dt).astimezone(KST).date()


def week_windows(now: datetime, weeks: int) -> list[Week]:
    """이번 주(진행 중)를 포함해 최근 `weeks` 주. 오래된 주가 앞."""
    weeks = max(1, min(weeks, MAX_WEEKS))
    local = _aware(now).astimezone(KST)
    monday = (local - timedelta(days=local.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    out = []
    for i in range(weeks - 1, -1, -1):
        s = monday - timedelta(weeks=i)
        out.append(Week(s.astimezone(timezone.utc), (s + timedelta(weeks=1)).astimezone(timezone.utc)))
    return out


def _rate(num: int, den: int) -> float | None:
    """백분율(소수 1자리). 분모가 0이면 None — 0% 와 '잴 수 없음'을 구분한다."""
    return round(num / den * 100, 1) if den else None


def _median_hours(deltas: list[timedelta]) -> float | None:
    if not deltas:
        return None
    return round(statistics.median(d.total_seconds() for d in deltas) / 3600, 1)


def _week_index(weeks: list[Week], dt: datetime | None) -> int | None:
    if dt is None:
        return None
    dt = _aware(dt)
    for i, w in enumerate(weeks):
        if w.start <= dt < w.end:
            return i
    return None


# ── 북극성 ────────────────────────────────────────────────────────────────────

async def _north_star(db: AsyncSession, weeks: list[Week]) -> list[dict]:
    """주마다 caught_up 이벤트를 남긴 서로 다른 사람 수.

    사람 = 로그인했으면 user_id, 아니면 session_id(브라우저마다 고정, localStorage).
    같은 주에 로그인 전·후로 같은 session_id 를 쓴 경우는 한 사람으로 합친다.
    """
    lo, hi = weeks[0].start, weeks[-1].end
    rows = (await db.execute(
        select(AppEvent.user_id, AppEvent.session_id, AppEvent.created_at).where(
            AppEvent.name == EV_CAUGHT_UP,
            AppEvent.created_at >= lo, AppEvent.created_at < hi,
            or_(AppEvent.session_id.is_(None), AppEvent.session_id != _BACKFILL_SESSION),
        )
    )).all()

    # session_id → user_id (같은 기간에 둘 다 찍힌 이벤트가 있으면)
    anon_sessions = {s for u, s, _ in rows if u is None and s}
    sess_user: dict[str, uuid.UUID] = {}
    if anon_sessions:
        sess_list = list(anon_sessions)
        for i in range(0, len(sess_list), 500):
            for s, u in (await db.execute(
                select(AppEvent.session_id, AppEvent.user_id).where(
                    AppEvent.session_id.in_(sess_list[i:i + 500]),
                    AppEvent.user_id.isnot(None),
                    AppEvent.created_at >= lo, AppEvent.created_at < hi,
                ).distinct()
            )).all():
                sess_user.setdefault(s, u)

    people: list[set[str]] = [set() for _ in weeks]
    users: list[set[str]] = [set() for _ in weeks]
    for u, s, at in rows:
        i = _week_index(weeks, at)
        if i is None:
            continue
        uid = u or sess_user.get(s or "")
        if uid is not None:
            key = f"u:{uid}"
            users[i].add(key)
        elif s:
            key = f"s:{s}"
        else:
            continue  # 누군지 알 수 없는 이벤트는 사람 수에서 뺀다
        people[i].add(key)
    return [
        {"caught_up_people": len(people[i]), "logged_in": len(users[i]),
         "anonymous": len(people[i]) - len(users[i])}
        for i in range(len(weeks))
    ]


# ── 첫 경험 · 재방문 ──────────────────────────────────────────────────────────

async def _signups(db: AsyncSession, weeks: list[Week]):
    from backend.app.models.user import User
    return (await db.execute(
        select(User.id, User.created_at).where(
            User.status != "deleted",
            User.created_at >= weeks[0].start, User.created_at < weeks[-1].end,
        )
    )).all()


async def _first_experience(db: AsyncSession, weeks: list[Week], signups) -> list[dict]:
    """그 주 가입자 중 가입 후 24시간 안에 나라를 1개 이상 팔로우한 비율.

    user_areas(지금 남은 팔로우)와 watch_country_add 이벤트(나중에 지운 팔로우도 잡음)를 합친다.
    """
    from backend.app.models.user import UserArea

    created = {uid: _aware(at) for uid, at in signups}
    followed: set[uuid.UUID] = set()
    ids = list(created)
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        for uid, at in (await db.execute(
            select(UserArea.user_id, UserArea.created_at).where(
                UserArea.user_id.in_(chunk), UserArea.area_type == "country",
            )
        )).all():
            if _aware(at) - created[uid] <= timedelta(hours=24):
                followed.add(uid)
        for uid, at in (await db.execute(
            select(AppEvent.user_id, AppEvent.created_at).where(
                AppEvent.user_id.in_(chunk), AppEvent.name == EV_WATCH_COUNTRY_ADD,
            )
        )).all():
            if _aware(at) - created[uid] <= timedelta(hours=24):
                followed.add(uid)

    new = [0] * len(weeks)
    fol = [0] * len(weeks)
    for uid, at in created.items():
        i = _week_index(weeks, at)
        if i is None:
            continue
        new[i] += 1
        fol[i] += uid in followed
    return [{"new_users": new[i], "followed_country_24h": fol[i], "rate": _rate(fol[i], new[i])}
            for i in range(len(weeks))]


async def _retention(db: AsyncSession, weeks: list[Week], signups, now: datetime) -> list[dict]:
    """가입 주 코호트의 7일·30일 재방문율.

    - 7일 재방문 = 가입 다음 날부터 7일 안(1~7일째, 한국 날짜)에 한 번이라도 다시 들어옴.
    - 30일 재방문 = 1~30일째 안에 다시 들어옴.
    - 들어옴 = daily_active 이벤트(로그인한 사람의 그날 첫 요청에 하루 1건, auth.py).
    - 아직 7일(30일)이 다 안 지난 가입자는 분모에서 뺀다. 그래서 최근 주는 None 이 나올 수 있다.
    """
    today = _kst_day(now)
    sday = {uid: _kst_day(at) for uid, at in signups}
    active: dict[uuid.UUID, set[date]] = defaultdict(set)
    ids = list(sday)
    hi = weeks[-1].end + timedelta(days=31)
    for i in range(0, len(ids), 500):
        for uid, at in (await db.execute(
            select(AppEvent.user_id, AppEvent.created_at).where(
                AppEvent.user_id.in_(ids[i:i + 500]),
                AppEvent.name == EV_DAILY_ACTIVE,
                AppEvent.created_at >= weeks[0].start, AppEvent.created_at < hi,
            )
        )).all():
            active[uid].add(_kst_day(at))

    out = []
    for w in weeks:
        res = {}
        for n in (7, 30):
            cohort = back = 0
            for uid, at in signups:
                if not (w.start <= _aware(at) < w.end):
                    continue
                d0 = sday[uid]
                if d0 + timedelta(days=n) >= today:
                    continue  # n일째가 아직 안 끝남
                cohort += 1
                if any(d0 < d <= d0 + timedelta(days=n) for d in active.get(uid, ())):
                    back += 1
            res[f"d{n}"] = {"rate": _rate(back, cohort), "cohort": cohort, "returned": back}
        out.append(res)
    return out


async def _email(db: AsyncSession, weeks: list[Week]) -> list[dict]:
    """주간 메일 열람: 그 주 호(week_key)의 열람 픽셀을 연 서로 다른 받는 사람 수.

    분모(받은 사람)는 발송 기록이 따로 없어서 '지금' 받는 대상 수로 어림한다
    (마케팅 동의한 회원 + 확인 끝난 브리프 구독자, worker/weekly/send.py 의 collect_recipients 기준).
    Apple 메일은 열지 않아도 픽셀을 미리 불러와서 실제보다 높게 나올 수 있다.
    """
    from backend.app.models.user import User
    from backend.app.models.brief_subscriber import BriefSubscriber
    from backend.app.models.weekly_edition import WeeklyEdition

    members = (await db.execute(select(func.count()).select_from(User).where(
        User.marketing_agreed_at.isnot(None), User.status != "deleted", User.email.isnot(None),
    ))).scalar() or 0
    subs = (await db.execute(select(func.count()).select_from(BriefSubscriber).where(
        BriefSubscriber.status == "active",
    ))).scalar() or 0
    recipients = members + subs

    keys = {w.iso_week_key for w in weeks}
    sent = {k for (k,) in (await db.execute(
        select(WeeklyEdition.week_key).where(WeeklyEdition.week_key.in_(keys))
    )).all()}

    opened: dict[str, set[str]] = defaultdict(set)
    for props, at in (await db.execute(
        select(AppEvent.props, AppEvent.created_at).where(
            AppEvent.name == EV_EMAIL_OPEN,
            AppEvent.created_at >= weeks[0].start,
            AppEvent.created_at < weeks[-1].end + timedelta(days=14),
        )
    )).all():
        if isinstance(props, dict) and props.get("week") in keys and props.get("rid"):
            opened[props["week"]].add(str(props["rid"]))

    out = []
    for w in weeks:
        k = w.iso_week_key
        n = len(opened.get(k, ()))
        out.append({
            "week_key": k, "edition_exists": k in sent, "opens": n,
            "recipients_estimate": recipients,
            "open_rate": _rate(n, recipients) if k in sent else None,
        })
    return out


# ── 수익 ─────────────────────────────────────────────────────────────────────

def _is_promo(sub) -> bool:
    return (sub.platform or "").startswith("promo:") and (sub.amount or 0) == 0


def _paid_alive_at(sub, t: datetime) -> bool:
    """t 시각에 돈 낸 구독이 살아 있고 아직 해지(자동 갱신 끔) 전이었나."""
    started = _aware(sub.started_at)
    if started is None or started > t or sub.status == "trial" or _is_promo(sub):
        return False
    exp, can = _aware(sub.expires_at), _aware(sub.cancelled_at)
    if exp is not None and exp <= t:
        return False
    if can is not None and can <= t:
        return False
    return True


async def _revenue(db: AsyncSession, weeks: list[Week], new_users: list[int], now: datetime) -> list[dict]:
    """체험 시작률, 체험→유료 전환율, 연간 결제 비율, 해지율. 프로모(무료 코드) 구독은 뺀다.

    - 체험 시작률 = 그 주 체험 시작 수 / 그 주 신규 가입자 수 (같은 사람 기준이 아니라 어림값)
    - 체험→유료 = 그 주에 체험이 끝난 사람 중 체험 시작 뒤 성공한 결제가 있는 비율
    - 연간 비율 = 그 주 새로 시작한 유료 구독 중 연간(annual), 평생(lifetime) 비율
    - 해지율 = 주 시작에 살아 있던 유료 구독 중 그 주에 자동 갱신을 끈(cancelled_at) 비율
    """
    from backend.app.models.subscription import PaymentHistory, Subscription

    subs = [s for s in (await db.execute(select(Subscription))).scalars().all() if not _is_promo(s)]
    pays: dict[uuid.UUID, list[datetime]] = defaultdict(list)
    for uid, at in (await db.execute(
        select(PaymentHistory.user_id, PaymentHistory.created_at).where(
            PaymentHistory.status == "success", PaymentHistory.amount > 0,
        )
    )).all():
        pays[uid].append(_aware(at))

    out = []
    for i, w in enumerate(weeks):
        trial_starts = sum(1 for s in subs if s.trial_start and w.start <= _aware(s.trial_start) < w.end)
        ended = [s for s in subs if s.trial_start and s.trial_end
                 and w.start <= _aware(s.trial_end) < w.end and _aware(s.trial_end) <= now]
        converted = sum(1 for s in ended if any(p >= _aware(s.trial_start) for p in pays.get(s.user_id, ())))
        new_paid = [s for s in subs if s.status != "trial" and (s.amount or 0) > 0
                    and s.started_at and w.start <= _aware(s.started_at) < w.end]
        intervals = defaultdict(int)
        for s in new_paid:
            intervals[s.billing_interval or "monthly"] += 1
        base = [s for s in subs if _paid_alive_at(s, w.start)]
        cancelled = sum(1 for s in base if s.cancelled_at and _aware(s.cancelled_at) < w.end)
        out.append({
            "trial_starts": trial_starts,
            "trial_start_rate": _rate(trial_starts, new_users[i]),
            "trials_ended": len(ended), "trials_converted": converted,
            "trial_to_paid_rate": _rate(converted, len(ended)),
            "new_paid": len(new_paid),
            "new_paid_by_interval": dict(intervals),
            "annual_share": _rate(intervals.get("annual", 0), len(new_paid)),
            "lifetime_share": _rate(intervals.get("lifetime", 0), len(new_paid)),
            "paid_at_week_start": len(base), "cancelled": cancelled,
            "cancel_rate": _rate(cancelled, len(base)),
        })
    return out


async def _monthly_churn(db: AsyncSession, now: datetime) -> dict:
    """최근 30일 해지율 = 30일 전에 살아 있던 유료 구독 중 30일 안에 자동 갱신을 끈 비율."""
    from backend.app.models.subscription import Subscription

    t0 = _aware(now) - timedelta(days=30)
    subs = [s for s in (await db.execute(select(Subscription))).scalars().all() if not _is_promo(s)]
    base = [s for s in subs if _paid_alive_at(s, t0)]
    gone = sum(1 for s in base if s.cancelled_at and _aware(s.cancelled_at) <= _aware(now))
    return {"base": len(base), "cancelled": gone, "rate": _rate(gone, len(base))}


# ── 신뢰 ─────────────────────────────────────────────────────────────────────

async def _trust(db: AsyncSession, weeks: list[Week]) -> list[dict]:
    """정정 건수·정정까지 걸린 시간, 미확인 카드 비율, 신고 처리 시간.

    - 정정 1건 = 같은 사건 묶음을 같은 분(minute)에 고친 기록 묶음 (제목·한글 제목을 같이 고치면 1건)
    - 정정까지 걸린 시간 = 사건 묶음의 첫 사건 시각 → 정정 시각 (중앙값, 시간)
    - 미확인 비율 = 그 주에 새로 생긴 사건 묶음 중 is_verified 가 아닌 비율
    - 신고 처리 시간 = 그 주에 처리된 신고의 접수 → 처리 (중앙값, 시간)
    """
    from backend.app.models.cluster_change_log import ClusterChangeLog
    from backend.app.models.community import Report
    from backend.app.models.issue_cluster import IssueCluster

    lo, hi = weeks[0].start, weeks[-1].end
    n = len(weeks)

    corr_seen: list[set] = [set() for _ in range(n)]
    corr_delay: list[list[timedelta]] = [[] for _ in range(n)]
    for cid, at, first in (await db.execute(
        select(ClusterChangeLog.cluster_id, ClusterChangeLog.created_at, IssueCluster.first_event_at)
        .join(IssueCluster, IssueCluster.id == ClusterChangeLog.cluster_id, isouter=True)
        .where(
            ClusterChangeLog.reason == CORRECTION_REASON,
            ClusterChangeLog.field.in_(CORRECTION_FIELDS),
            ClusterChangeLog.created_at >= lo, ClusterChangeLog.created_at < hi,
        )
    )).all():
        i = _week_index(weeks, at)
        if i is None:
            continue
        key = (cid, _aware(at).replace(second=0, microsecond=0))
        if key in corr_seen[i]:
            continue
        corr_seen[i].add(key)
        if first is not None:
            corr_delay[i].append(_aware(at) - _aware(first))

    made = [0] * n
    unverified = [0] * n
    for at, ok in (await db.execute(
        select(IssueCluster.created_at, IssueCluster.is_verified).where(
            IssueCluster.created_at >= lo, IssueCluster.created_at < hi,
        )
    )).all():
        i = _week_index(weeks, at)
        if i is None:
            continue
        made[i] += 1
        unverified[i] += not ok

    reports = [0] * n
    handled: list[list[timedelta]] = [[] for _ in range(n)]
    for at, rev in (await db.execute(
        select(Report.created_at, Report.reviewed_at).where(
            or_(and_(Report.created_at >= lo, Report.created_at < hi),
                and_(Report.reviewed_at >= lo, Report.reviewed_at < hi)),
        )
    )).all():
        i = _week_index(weeks, at)
        if i is not None:
            reports[i] += 1
        j = _week_index(weeks, rev)
        if j is not None:
            handled[j].append(_aware(rev) - _aware(at))

    return [{
        "corrections": len(corr_seen[i]),
        "correction_median_hours": _median_hours(corr_delay[i]),
        "new_clusters": made[i], "unverified": unverified[i],
        "unverified_rate": _rate(unverified[i], made[i]),
        "reports": reports[i], "reports_handled": len(handled[i]),
        "report_median_hours": _median_hours(handled[i]),
    } for i in range(n)]


async def _pending_reports(db: AsyncSession) -> int:
    from backend.app.models.community import Report
    return (await db.execute(
        select(func.count()).select_from(Report).where(Report.status == "pending")
    )).scalar() or 0


# ── 유입 ─────────────────────────────────────────────────────────────────────

async def _acquisition(db: AsyncSession, weeks: list[Week]) -> list[dict]:
    """공유 카드에서 온 방문 = share_landing 이벤트를 남긴 서로 다른 사람(로그인 id 또는 session_id).

    검색 클릭은 Google Search Console 에만 있어 여기서 셀 수 없다(None).
    """
    people: list[set[str]] = [set() for _ in weeks]
    by_channel: list[dict[str, set[str]]] = [defaultdict(set) for _ in weeks]
    for u, s, props, at in (await db.execute(
        select(AppEvent.user_id, AppEvent.session_id, AppEvent.props, AppEvent.created_at).where(
            AppEvent.name == EV_SHARE_LANDING,
            AppEvent.created_at >= weeks[0].start, AppEvent.created_at < weeks[-1].end,
        )
    )).all():
        i = _week_index(weeks, at)
        key = f"u:{u}" if u else (f"s:{s}" if s else None)
        if i is None or key is None:
            continue
        people[i].add(key)
        ch = (props or {}).get("channel") if isinstance(props, dict) else None
        by_channel[i][str(ch or "unknown")[:32]].add(key)
    return [{
        "search_clicks": None,
        "share_card_visits": len(people[i]),
        "share_card_visits_by_channel": {k: len(v) for k, v in sorted(by_channel[i].items())},
    } for i in range(len(weeks))]


# ── 한 번에 ──────────────────────────────────────────────────────────────────

async def compute_success_metrics(db: AsyncSession, now: datetime, weeks: int = 8) -> dict:
    ws = week_windows(now, weeks)
    signups = await _signups(db, ws)
    north = await _north_star(db, ws)
    first = await _first_experience(db, ws, signups)
    ret = await _retention(db, ws, signups, now)
    mail = await _email(db, ws)
    rev = await _revenue(db, ws, [f["new_users"] for f in first], now)
    trust = await _trust(db, ws)
    acq = await _acquisition(db, ws)

    rows = []
    for i, w in enumerate(ws):
        rows.append({
            "week_start": w.label,
            "week_end": (w.end.astimezone(KST).date() - timedelta(days=1)).isoformat(),
            "in_progress": w.start <= _aware(now) < w.end,
            "north_star": north[i],
            "first_experience": first[i],
            "retention": ret[i],
            "email": mail[i],
            "revenue": rev[i],
            "trust": trust[i],
            "acquisition": acq[i],
        })
    return {
        "generated_at": _aware(now).isoformat(),
        "timezone": "Asia/Seoul",
        "week_starts_on": "monday",
        "weeks": rows,
        "current": {
            "monthly_churn": await _monthly_churn(db, now),
            "pending_reports": await _pending_reports(db),
        },
    }


# 화면·문서용 정의 (GET /admin/metrics/success/definitions 가 그대로 돌려준다)
DEFINITIONS = {
    "events_to_send": [
        {"name": EV_CAUGHT_UP, "when": "\"You're caught up\" 문구가 화면에 보였을 때 (하루 여러 번 보내도 한 사람으로 셈)",
         "props": {"cards": "그날 카드 수 (정수, 선택)", "edition_date": "YYYY-MM-DD (선택)"}},
        {"name": EV_SHARE_LANDING, "when": "주소에 ?ref=share(또는 share_로 시작)가 붙은 채 들어왔을 때 한 번",
         "props": {"channel": "x | reddit | telegram | threads | kakao | copy 등 (선택)"}},
        {"name": EV_WATCH_COUNTRY_ADD, "when": "나라 팔로우를 추가했을 때 (온보딩은 이미 보냄, 다른 화면도 같은 이름으로)",
         "props": {"code": "나라 코드"}},
    ],
    "send_with": "POST /me/events  {name, props, session_id, platform}. 로그인 안 해도 됨. session_id 는 localStorage wwp_session_id",
    "email_open_pixel": "GET /metrics/weekly/{week_key}/open.gif?t=<받는 사람 토큰> — 주간 메일 본문 끝에 1x1 이미지로",
    "metrics": {
        "north_star": "주간 caught_up 을 남긴 서로 다른 사람 수 (로그인 id, 없으면 session_id)",
        "first_experience": "그 주 가입자 중 가입 후 24시간 안에 나라 1개 이상 팔로우한 비율",
        "retention.d7 / d30": "가입 주 코호트 중 가입 다음 날부터 7일(30일) 안에 다시 들어온 비율 (daily_active 기준)",
        "email.open_rate": "그 주 호를 연 서로 다른 받는 사람 / 지금 받는 대상 수 (어림값, Apple 메일 미리 불러오기 때문에 높게 나올 수 있음)",
        "revenue.trial_start_rate": "그 주 체험 시작 수 / 그 주 신규 가입자 (어림값)",
        "revenue.trial_to_paid_rate": "그 주에 체험이 끝난 사람 중 체험 시작 뒤 결제 성공이 있는 비율",
        "revenue.annual_share": "그 주 새 유료 구독 중 연간 결제 비율 (lifetime_share 는 평생)",
        "revenue.cancel_rate / current.monthly_churn": "살아 있던 유료 구독 중 자동 갱신을 끈 비율 (주 / 최근 30일)",
        "trust.corrections": "관리자 정정(admin_edit, 제목·주제·심각도) 건수, 같은 분에 같은 사건 고친 건 1건",
        "trust.correction_median_hours": "사건 첫 보도 → 정정까지 걸린 시간 중앙값",
        "trust.unverified_rate": "그 주 새 사건 묶음 중 미확인 비율",
        "trust.report_median_hours": "그 주 처리된 신고의 접수 → 처리 시간 중앙값",
        "acquisition.share_card_visits": "share_landing 을 남긴 서로 다른 사람 수. 검색 클릭은 Search Console 에서",
    },
    "notes": [
        "rate 가 null 이면 분모가 0이라 잴 수 없다는 뜻 (0% 와 다름)",
        "목표값은 아직 없음. PRD 11장 권장대로 4주를 잰 뒤 정한다",
        "긴장도 0~100 점수는 지표에 쓰지 않는다(숨김 확정)",
    ],
}
