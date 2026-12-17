"""
요금제별 권한과 한도를 한 곳에 모은 표 (2026-12-14 요금제 개편).

유료는 Pro 하나와 문의로 계약하는 업무용(business) 두 가지다. Pro+ 는 팔지 않는다.
pro_plus 값은 DB 제약과 옛 기록 때문에 남겨 두지만 Pro 로 취급한다(가진 사람 없음, 12/14 사용자 확인).

여기 숫자를 바꾸면 서버 판단(장소 개수, 알림 상한, 되감기 기간, 안부 연락처 수 등)과
GET /plans 가 내려 주는 요금제 표가 같이 바뀐다. 가격 숫자는 근거 없는 값이라 바꾸기 쉽게 여기 둔다.
자세한 기준: 요금제 개편 PRD(Claude Doc) 2장.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

FREE = "free"
PRO = "pro"
PRO_PLUS = "pro_plus"  # 옛 값. 팔지 않고 Pro 로 취급
BUSINESS = "business"

PLAN_ORDER: dict[str, int] = {FREE: 0, PRO: 1, PRO_PLUS: 1, BUSINESS: 2}
PAID_PLANS: tuple[str, ...] = (PRO, PRO_PLUS, BUSINESS)


@dataclass(frozen=True)
class Limits:
    places: int                 # 관심 장소(나라·도시+반경) 개수
    daily_push: int             # 하루 알림 상한
    critical_bypass: bool       # 심각도 80 이상은 상한·요약과 상관없이 바로
    alert_frequencies: tuple[str, ...]  # 고를 수 있는 알림 빈도
    history_days: int           # 기록 되감기 기간
    share_moments: bool         # 그 순간 공유 링크 만들기
    share_moments_per_day: int
    travel_dates: bool          # 장소에 여행 날짜 달기
    trip_cards: bool            # 여행 카드 공유 링크 만들기
    calendar_feeds: int         # 일정(ICS) 가져오기 개수
    safety_contacts: int        # 안부 연락처
    daily_edition: bool         # 매일판 메일
    pro_extras: bool            # 여행경보·영향 상위 10개 등 지금 Pro 혜택
    supporter_listing: bool     # 후원자 명단에 이름 올리기
    sectors: int                # 관심 업종 (업무용)
    sector_analysis: bool       # 업종별 영향 분석, 주간 리포트 PDF
    team_recipients: int        # 팀 받는 사람 (메일)
    team_webhooks: int          # Slack·Teams 웹훅
    export_days: int            # CSV 내보내기 기간 (0 = 못 씀)
    export_rows: int
    api_keys: int               # 상업용 API 키 개수
    api_daily_requests: int
    business_license: bool      # 업무 사용 허락(약관)
    min_kscore: float           # 알림 민감도 하한 (지금 규칙 유지)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["alert_frequencies"] = list(self.alert_frequencies)
        return d


_FREE = Limits(
    places=2, daily_push=5, critical_bypass=False, alert_frequencies=("instant",),
    history_days=7, share_moments=False, share_moments_per_day=0, travel_dates=False,
    trip_cards=False, calendar_feeds=0, safety_contacts=1, daily_edition=False,
    pro_extras=False, supporter_listing=False, sectors=0, sector_analysis=False,
    team_recipients=0, team_webhooks=0, export_days=0, export_rows=0, api_keys=0,
    api_daily_requests=0, business_license=False, min_kscore=4.0,
)
_PRO = Limits(
    places=10, daily_push=50, critical_bypass=True, alert_frequencies=("instant", "daily", "weekly"),
    history_days=30, share_moments=True, share_moments_per_day=30, travel_dates=True,
    trip_cards=True, calendar_feeds=3, safety_contacts=5, daily_edition=True,
    pro_extras=True, supporter_listing=True, sectors=0, sector_analysis=False,
    team_recipients=0, team_webhooks=0, export_days=0, export_rows=0, api_keys=0,
    api_daily_requests=0, business_license=False, min_kscore=3.0,
)
_BUSINESS = Limits(
    places=50, daily_push=200, critical_bypass=True, alert_frequencies=("instant", "daily", "weekly"),
    history_days=90, share_moments=True, share_moments_per_day=100, travel_dates=True,
    trip_cards=True, calendar_feeds=10, safety_contacts=20, daily_edition=True,
    pro_extras=True, supporter_listing=True, sectors=8, sector_analysis=True,
    team_recipients=50, team_webhooks=5, export_days=90, export_rows=5000, api_keys=3,
    api_daily_requests=2000, business_license=True, min_kscore=1.5,
)

_BY_PLAN: dict[str, Limits] = {FREE: _FREE, PRO: _PRO, PRO_PLUS: _PRO, BUSINESS: _BUSINESS}


def normalize_plan(plan: str | None) -> str:
    """알 수 없는 값·빈 값은 free. pro_plus 는 그대로 돌려주되 권한은 Pro 와 같다."""
    p = (plan or FREE).strip().lower()
    return p if p in PLAN_ORDER else FREE


def limits_for(plan: str | None) -> Limits:
    return _BY_PLAN[normalize_plan(plan)]


def plan_level(plan: str | None) -> int:
    return PLAN_ORDER[normalize_plan(plan)]


def at_least(plan: str | None, need: str) -> bool:
    return plan_level(plan) >= PLAN_ORDER[need]


def is_paid(plan: str | None) -> bool:
    return plan_level(plan) >= PLAN_ORDER[PRO]


def is_business(plan: str | None) -> bool:
    return normalize_plan(plan) == BUSINESS


def required_plan_for_days(days: int) -> str:
    """되감기 기간에 필요한 가장 낮은 요금제."""
    for p in (FREE, PRO, BUSINESS):
        if days <= _BY_PLAN[p].history_days:
            return p
    return BUSINESS


def plan_required_detail(need: str, current: str | None, message: str = "") -> dict:
    """403 응답 본문 (화면이 required 로 어느 요금제를 보여 줄지 고른다)."""
    return {
        "code": "PLAN_REQUIRED",
        "required": need,
        "current": normalize_plan(current),
        "message": message or f"이 기능은 {need} 이상 요금제가 필요합니다.",
        "upgrade_url": "/business" if need == BUSINESS else "/upgrade",
    }


def limit_detail(what: str, limit: int, current_plan: str | None) -> dict:
    """개수 한도 403 응답 본문."""
    p = normalize_plan(current_plan)
    nxt = PRO if plan_level(p) < PLAN_ORDER[PRO] else (BUSINESS if p != BUSINESS else None)
    return {
        "code": "LIMIT_REACHED",
        "what": what,
        "limit": limit,
        "current": p,
        "next_plan": nxt,
        "message": f"{what} 한도({limit})에 도달했습니다.",
    }


# ── 요금제 표 (GET /plans) ──────────────────────────────────────────────────
# 가격은 달러, 센트 단위 정수. 근거 없는 숫자(PRD 2장)라 여기서만 바꾼다.
TRAVEL_PASS_DAYS = 30
TRIAL_DAYS = 7

CATALOG: dict = {
    "currency": "USD",
    "plans": [
        {
            "id": FREE,
            "prices": {},
            "sold": True,
        },
        {
            "id": PRO,
            "prices": {"monthly": 699, "annual": 6299, "lifetime": 14999},
            "trial_days": TRIAL_DAYS,
            "trial_needs_card": False,
            "auto_renew": {"monthly": True, "annual": True, "lifetime": False},
            "sold": True,
        },
        {
            "id": BUSINESS,
            "prices": {"monthly_from": 4900},
            "seats_included": 3,
            "contact_only": True,
            "contact_url": "/business",
            "price_note": "from_price_unproven",
            "sold": False,
        },
    ],
    "passes": [
        {
            "id": "travel_pass",
            "grants": PRO,
            "days": TRAVEL_PASS_DAYS,
            "price": 599,
            "auto_renew": False,
            # 서버 규칙(dodopayments._check_sellable): 업무용이거나, 자동 갱신되는 유료 Pro
            # (체험·여행 패스 아님)이면 409 ALREADY_PRO. 무료·체험 중·여행 패스 중이면 살 수 있고,
            # 여행 패스 중에 사면 남은 날짜 뒤로 30일이 이어 붙는다.
            "blocked_if": ["business", "paid_pro_subscription"],
            "stacks": True,
        },
    ],
    "retired": [PRO_PLUS],
    "cancel": {
        "web": "manage_link",          # Dodo 결제 관리 (bridge manage())
        "android": "play_subscriptions",
        "ios": "app_store_subscriptions",
    },
    "restore": {"note_key": "plans.restore_note"},
}


def catalog() -> dict:
    """요금제 표 + 요금제별 한도. 화면은 이 값으로 가격을 먼저 보여 준다."""
    import copy
    from backend.app.core.config import settings

    out = copy.deepcopy(CATALOG)
    # 상품 id 가 없으면 결제가 안 되므로 화면이 "준비 중" 으로 보이게 한다.
    for p in out.get("passes", []):
        if p.get("id") == "travel_pass":
            p["available"] = bool(settings.dodo_product_travel_pass)
    out["limits"] = {p: _BY_PLAN[p].to_dict() for p in (FREE, PRO, BUSINESS)}
    return out
