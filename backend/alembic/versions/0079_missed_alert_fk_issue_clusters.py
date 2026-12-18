"""놓친 알림 요약: alert_cluster_id 외래 키를 spike_events → issue_clusters 로 바꾼다

0040 에서 spike_event_id 칸 이름만 alert_cluster_id 로 바꾸고 외래 키는 그대로 spike_events 를
가리키게 남겼다. 그런데 build_missed_alert_summary 는 이 칸에 알림 묶음(issue_clusters) id 를 넣어서,
30분마다 ForeignKeyViolationError 로 실패하고 "놓친 알림 요약"이 하나도 저장되지 않았다
(2026-12-17 운영 로그: user_missed_spike_summary_spike_event_id_fkey).

- 이 칸에 걸린 옛 외래 키를 지우고, issue_clusters(id) ON DELETE SET NULL 로 새로 건다.
- 옛 줄(0040 이전 spike 시절)에 남은 spike_events id 는 지우지 않는다(0040 의 "히스토리 보존"을 따름).
  그래서 새 외래 키는 NOT VALID 로 건다: 앞으로 들어오는 줄만 검사하고 옛 줄은 검사하지 않는다.
- 데이터는 바꾸지 않는다. 표·칸도 그대로라 코드만 되돌려도 옛 코드가 돈다.

번호 0079 는 코디네이터 배정. 앞 번호 0078(요금제 개편, PR #46).

Revision ID: 0079
Revises: 0078
"""
from alembic import op
from sqlalchemy import inspect

revision = "0079"
down_revision = "0078"
branch_labels = None
depends_on = None

TABLE = "user_missed_alert_summary"
COLUMN = "alert_cluster_id"
NEW_FK = "user_missed_alert_summary_alert_cluster_id_fkey"
OLD_FK = "user_missed_spike_summary_spike_event_id_fkey"


def _fks_on_column(bind) -> list[dict]:
    return [
        fk for fk in inspect(bind).get_foreign_keys(TABLE)
        if fk.get("constrained_columns") == [COLUMN] and fk.get("name")
    ]


def upgrade():
    bind = op.get_bind()
    if not inspect(bind).has_table(TABLE):
        return
    fks = _fks_on_column(bind)
    for fk in fks:
        if fk.get("referred_table") != "issue_clusters":
            op.drop_constraint(fk["name"], TABLE, type_="foreignkey")
    if any(fk.get("referred_table") == "issue_clusters" for fk in fks):
        return  # 이미 바뀌어 있음
    op.execute(
        f"ALTER TABLE {TABLE} ADD CONSTRAINT {NEW_FK} "
        f"FOREIGN KEY ({COLUMN}) REFERENCES issue_clusters(id) ON DELETE SET NULL NOT VALID"
    )


def downgrade():
    bind = op.get_bind()
    if not inspect(bind).has_table(TABLE):
        return
    for fk in _fks_on_column(bind):
        op.drop_constraint(fk["name"], TABLE, type_="foreignkey")
    # 되돌릴 때도 NOT VALID: 0079 뒤에 들어온 줄은 issue_clusters id 라 spike_events 검사를 통과하지 못한다.
    if inspect(bind).has_table("spike_events"):
        op.execute(
            f"ALTER TABLE {TABLE} ADD CONSTRAINT {OLD_FK} "
            f"FOREIGN KEY ({COLUMN}) REFERENCES spike_events(id) ON DELETE SET NULL NOT VALID"
        )
