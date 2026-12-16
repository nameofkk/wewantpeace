"""cluster_change_logs — 정정 기록이 사건 묶음 삭제 뒤에도 남게

전에는 cluster_id 가 issue_clusters 에 ON DELETE CASCADE 로 묶여 있어서,
7일 지난 묶음 정리(main.py)·좀비 묶음 정리(worker)가 돌 때 정정 기록도 같이 지워졌다.
정정 기록 공개 목록(/corrections)이 오래 남도록:
  1. 제목·나라 스냅샷 칸 3개 추가 (cluster_title, cluster_title_ko, country_code)
  2. 지금 있는 기록은 묶음 표에서 값을 채움
  3. cluster_id 를 비워도 되게 바꾸고, 외래키를 ON DELETE SET NULL 로 교체

기존 행은 지우지 않는다. 표 크기가 작아(관리자 수정 기록뿐) 잠금 시간은 짧다.
주의: backend 컨테이너는 시작할 때 alembic upgrade head 를 돌리므로 main 에 들어가 배포되는 순간 운영 DB 에 반영된다.
0064(교전 이벤트, PR #17) 다음 번호라서 #17 이 main 에 들어간 뒤에 합쳐야 한다.

Revision ID: 0065
Revises: 0064
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0065"
down_revision = "0064"

TABLE = "cluster_change_logs"
NEW_FK = "fk_cluster_change_logs_cluster_id"


def _cluster_fk_names(conn) -> list[str]:
    return [
        fk["name"]
        for fk in inspect(conn).get_foreign_keys(TABLE)
        if fk.get("referred_table") == "issue_clusters" and fk.get("constrained_columns") == ["cluster_id"] and fk.get("name")
    ]


def upgrade() -> None:
    conn = op.get_bind()
    cols = {c["name"] for c in inspect(conn).get_columns(TABLE)}

    if "cluster_title" not in cols:
        op.add_column(TABLE, sa.Column("cluster_title", sa.String(), nullable=True))
    if "cluster_title_ko" not in cols:
        op.add_column(TABLE, sa.Column("cluster_title_ko", sa.String(), nullable=True))
    if "country_code" not in cols:
        op.add_column(TABLE, sa.Column("country_code", sa.String(4), nullable=True))

    op.execute(
        """
        UPDATE cluster_change_logs AS l
        SET cluster_title = c.title, cluster_title_ko = c.title_ko, country_code = c.country_code
        FROM issue_clusters AS c
        WHERE c.id = l.cluster_id AND l.cluster_title IS NULL
        """
    )

    op.alter_column(TABLE, "cluster_id", existing_type=sa.Uuid(as_uuid=True), nullable=True)
    for name in _cluster_fk_names(conn):
        op.drop_constraint(name, TABLE, type_="foreignkey")
    op.create_foreign_key(NEW_FK, TABLE, "issue_clusters", ["cluster_id"], ["id"], ondelete="SET NULL")


def downgrade() -> None:
    conn = op.get_bind()
    for name in _cluster_fk_names(conn):
        op.drop_constraint(name, TABLE, type_="foreignkey")
    # 묶음이 지워져 cluster_id 가 빈 기록은 예전 구조(NOT NULL)에 들어갈 수 없어 지운다
    op.execute("DELETE FROM cluster_change_logs WHERE cluster_id IS NULL")
    op.alter_column(TABLE, "cluster_id", existing_type=sa.Uuid(as_uuid=True), nullable=False)
    op.create_foreign_key(
        "cluster_change_logs_cluster_id_fkey", TABLE, "issue_clusters", ["cluster_id"], ["id"], ondelete="CASCADE"
    )
    op.drop_column(TABLE, "country_code")
    op.drop_column(TABLE, "cluster_title_ko")
    op.drop_column(TABLE, "cluster_title")
