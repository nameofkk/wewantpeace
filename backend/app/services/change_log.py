"""정정 기록(cluster_change_logs) 한 줄을 만드는 도우미.

방법 화면 약속: "장소·숫자·표시를 고치면 그 시각과 함께 목록에 남긴다. 몰래 바꾸지 않는다."
관리자 수정(backend/app/routers/admin.py)과 자동 판정(worker/processor/clusterer.py)이 같은 모양으로 남기게
여기 한 곳에서 만든다. 공개 목록은 backend/app/routers/changes.py 가 보여 준다.
"""
from __future__ import annotations

from typing import Any, Optional

from backend.app.models.cluster_change_log import ClusterChangeLog

VERIFIED = "verified"
UNVERIFIED = "unverified"

# 공개 정정 목록(/corrections)·실시간 띠에 내보내는 칸. 영어 화면은 한국어 제목 수정을 뺀다
_COMMON = ("title", "topic", "severity", "country_code", "location", "independent_sources", "is_verified")
PUBLIC_CORRECTION_FIELDS = {"ko": ("title_ko", *_COMMON), "en": _COMMON}
# 고치기 전·후 값을 보여 줄 칸 (severity 는 0~100 점수라, location 은 좌표라 값은 숨긴다)
SHOW_VALUE_FIELDS = {"title", "title_ko", "topic", "country_code", "independent_sources", "is_verified"}
# 공개하는 기록: 사람이 검토해서 고친 것 + 자동 판정으로 확인 상태가 바뀐 것. 재처리(reprocess·system)는 뺀다
AUTO_CHECK = "auto_check"
PUBLIC_REASONS = ("admin_edit", AUTO_CHECK)


def change_log(cluster: Any, field: str, old: Optional[str], new: Optional[str], *,
               reason: str = "system", updated_by: str = "system") -> ClusterChangeLog:
    """고친 뒤 제목·나라를 같이 적는다(묶음이 지워져도 공개 목록에 남도록, 0065)."""
    return ClusterChangeLog(
        cluster_id=cluster.id,
        field=field,
        old_value=old,
        new_value=new,
        reason=reason,
        updated_by=updated_by,
        cluster_title=getattr(cluster, "title", None),
        cluster_title_ko=getattr(cluster, "title_ko", None),
        country_code=getattr(cluster, "country_code", None),
    )


def verification_change_log(cluster: Any, verified: bool, *, reason: str = AUTO_CHECK,
                            updated_by: str = "system") -> ClusterChangeLog:
    """확인됨 ↔ 확인 중 바뀜. 자동 해제는 reason=auto_check(공개 목록에 나온다)."""
    return change_log(
        cluster, "is_verified",
        UNVERIFIED if verified else VERIFIED,
        VERIFIED if verified else UNVERIFIED,
        reason=reason, updated_by=updated_by,
    )
