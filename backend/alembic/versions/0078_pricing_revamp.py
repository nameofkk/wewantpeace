"""요금제 개편: 업무용 요금제·문의, 도시+반경·여행 날짜 장소, 알림 빈도, 안부 연락처, 공유 링크, API 키, 웹훅, 일정 가져오기

요금제 개편 PRD(2026-12-14) 5장. 전부 새 표와 비어 있어도 되는 칸이라 코드만 되돌려도 옛 코드가 돈다.

1. users.plan·subscriptions.plan 제약에 'business' 추가 (Pro+ 는 팔지 않지만 값은 남김).
2. user_areas: lat, lon, radius_km, geonameid, starts_on, ends_on, source, feed_id, share_slug, share_show_dates.
3. user_preferences: alert_frequency, sectors.
4. paywall_events: meta.
5. 새 표: business_inquiries, user_contacts, safety_checkins, share_moments, api_keys, team_webhooks, calendar_feeds.

번호 0078 은 코디네이터 배정. 앞 번호 0077(화면·기능 맞추기 스레드, PR #45).

Revision ID: 0078
Revises: 0077
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision = "0078"
down_revision = "0077"
branch_labels = None
depends_on = None


def _has_column(bind, table: str, column: str) -> bool:
    return any(c["name"] == column for c in inspect(bind).get_columns(table))


def _has_table(bind, table: str) -> bool:
    return inspect(bind).has_table(table)


def _ts(name: str, nullable: bool = True, default_now: bool = False) -> sa.Column:
    return sa.Column(
        name, sa.TIMESTAMP(timezone=True), nullable=nullable,
        server_default=sa.text("now()") if default_now else None,
    )


def _uid(name: str = "user_id", nullable: bool = False, ondelete: str = "CASCADE") -> sa.Column:
    return sa.Column(name, sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete=ondelete), nullable=nullable)


def _swap_check(table: str, name: str, new_sql: str) -> None:
    """Postgres 에서만 CHECK 제약을 바꾼다 (SQLite 테스트 DB 는 모델로 만들어져 이미 새 제약)."""
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return
    op.execute(f"ALTER TABLE {table} DROP CONSTRAINT IF EXISTS {name}")
    op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {name} CHECK ({new_sql})")


def upgrade() -> None:
    bind = op.get_bind()

    # 1. 요금제 값
    _swap_check("users", "ck_users_plan", "plan IN ('free','pro','pro_plus','business')")
    _swap_check("subscriptions", "ck_subscriptions_plan", "plan IN ('pro','pro_plus','business')")
    # 여행 패스(30일, 한 번 결제) 구독 행은 billing_interval='pass_30d'. 0057 제약이 막아서 넓힌다.
    _swap_check("subscriptions", "ck_subscriptions_billing_interval",
                "billing_interval IN ('monthly','annual','lifetime','pass_30d')")

    # 5-1. calendar_feeds 먼저 (user_areas.feed_id 가 참조)
    if not _has_table(bind, "calendar_feeds"):
        op.create_table(
            "calendar_feeds",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _uid(),
            sa.Column("url", sa.String(1000), nullable=True),
            sa.Column("label", sa.String(80), nullable=True),
            _ts("last_synced_at"),
            sa.Column("last_status", sa.String(32), nullable=True),
            sa.Column("event_count", sa.SmallInteger, nullable=False, server_default="0"),
            _ts("created_at", nullable=False, default_now=True),
            sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        )
        op.create_index("ix_calendar_feeds_user", "calendar_feeds", ["user_id"])

    # 2. user_areas
    area_cols = [
        sa.Column("lat", sa.Float, nullable=True),
        sa.Column("lon", sa.Float, nullable=True),
        sa.Column("radius_km", sa.SmallInteger, nullable=True),
        sa.Column("geonameid", sa.Integer, nullable=True),
        sa.Column("starts_on", sa.Date, nullable=True),
        sa.Column("ends_on", sa.Date, nullable=True),
        sa.Column("source", sa.String(8), nullable=False, server_default="manual"),
        sa.Column("feed_id", sa.Integer, sa.ForeignKey("calendar_feeds.id", ondelete="CASCADE"), nullable=True),
        sa.Column("share_slug", sa.String(12), nullable=True),
        sa.Column("share_show_dates", sa.Boolean, nullable=False, server_default=sa.false()),
    ]
    for col in area_cols:
        if not _has_column(bind, "user_areas", col.name):
            op.add_column("user_areas", col)
    existing_idx = {i["name"] for i in inspect(bind).get_indexes("user_areas")}
    if "uq_user_areas_share_slug" not in existing_idx:
        op.create_index("uq_user_areas_share_slug", "user_areas", ["share_slug"], unique=True)
    if "ix_user_areas_type_active" not in existing_idx:
        op.create_index("ix_user_areas_type_active", "user_areas", ["area_type", "is_active"])
    if bind.dialect.name == "postgresql":
        op.execute("ALTER TABLE user_areas DROP CONSTRAINT IF EXISTS ck_user_areas_source")
        op.execute("ALTER TABLE user_areas ADD CONSTRAINT ck_user_areas_source CHECK (source IN ('manual','ics'))")

    # 3. user_preferences
    if not _has_column(bind, "user_preferences", "alert_frequency"):
        op.add_column("user_preferences", sa.Column("alert_frequency", sa.String(8), nullable=False, server_default="instant"))
    if not _has_column(bind, "user_preferences", "sectors"):
        op.add_column("user_preferences", sa.Column("sectors", sa.JSON, nullable=True))

    # 4. paywall_events
    if not _has_column(bind, "paywall_events", "meta"):
        op.add_column("paywall_events", sa.Column("meta", sa.JSON, nullable=True))

    # 5. 새 표
    if not _has_table(bind, "business_inquiries"):
        op.create_table(
            "business_inquiries",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _ts("created_at", nullable=False, default_now=True),
            sa.Column("name", sa.String(120), nullable=True),
            sa.Column("email", sa.String(256), nullable=False),
            sa.Column("company", sa.String(160), nullable=True),
            sa.Column("role", sa.String(120), nullable=True),
            sa.Column("team_size", sa.String(16), nullable=True),
            sa.Column("use_case", sa.Text, nullable=False),
            sa.Column("interests", sa.JSON, nullable=True),
            sa.Column("country", sa.String(4), nullable=True),
            sa.Column("lang", sa.String(8), nullable=True),
            sa.Column("source", sa.String(120), nullable=True),
            sa.Column("status", sa.String(16), nullable=False, server_default="new"),
            sa.Column("admin_note", sa.Text, nullable=True),
            sa.Column("ip_hash", sa.String(64), nullable=True),
            _uid(nullable=True, ondelete="SET NULL"),
            _ts("updated_at"),
            sa.CheckConstraint("status IN ('new','replied','trial','won','lost')", name="ck_business_inquiries_status"),
        )
        op.create_index("ix_business_inquiries_created", "business_inquiries", ["created_at"])

    if not _has_table(bind, "user_contacts"):
        op.create_table(
            "user_contacts",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _uid(),
            sa.Column("kind", sa.String(8), nullable=False),
            sa.Column("email", sa.String(256), nullable=False),
            sa.Column("name", sa.String(80), nullable=True),
            sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
            sa.Column("token", sa.String(48), nullable=False, unique=True),
            _ts("created_at", nullable=False, default_now=True),
            _ts("confirmed_at"),
            _ts("last_invited_at"),
            sa.CheckConstraint("kind IN ('safety','team')", name="ck_user_contacts_kind"),
            sa.CheckConstraint("status IN ('pending','confirmed','unsubscribed')", name="ck_user_contacts_status"),
            sa.UniqueConstraint("user_id", "kind", "email", name="uq_user_contacts_user_kind_email"),
        )

    if not _has_table(bind, "safety_checkins"):
        op.create_table(
            "safety_checkins",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _uid(),
            sa.Column("status", sa.String(12), nullable=False),
            sa.Column("note", sa.String(280), nullable=True),
            sa.Column("place_label", sa.String(80), nullable=True),
            sa.Column("sent_count", sa.Integer, nullable=False, server_default="0"),
            _ts("created_at", nullable=False, default_now=True),
            sa.CheckConstraint("status IN ('safe','need_help')", name="ck_safety_checkins_status"),
        )
        op.create_index("ix_safety_checkins_user_created", "safety_checkins", ["user_id", "created_at"])

    if not _has_table(bind, "share_moments"):
        op.create_table(
            "share_moments",
            sa.Column("slug", sa.String(12), primary_key=True),
            _uid(nullable=True, ondelete="SET NULL"),
            sa.Column("at", sa.TIMESTAMP(timezone=True), nullable=False),
            sa.Column("lat", sa.Float, nullable=True),
            sa.Column("lon", sa.Float, nullable=True),
            sa.Column("zoom", sa.Float, nullable=True),
            sa.Column("story_id", sa.String(64), nullable=True),
            sa.Column("note", sa.String(200), nullable=True),
            sa.Column("view_count", sa.Integer, nullable=False, server_default="0"),
            _ts("created_at", nullable=False, default_now=True),
        )
        op.create_index("ix_share_moments_user_created", "share_moments", ["user_id", "created_at"])

    if not _has_table(bind, "api_keys"):
        op.create_table(
            "api_keys",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _uid(),
            sa.Column("name", sa.String(80), nullable=True),
            sa.Column("prefix", sa.String(12), nullable=False),
            sa.Column("key_hash", sa.String(64), nullable=False, unique=True),
            _ts("created_at", nullable=False, default_now=True),
            _ts("last_used_at"),
            _ts("revoked_at"),
        )

    if not _has_table(bind, "team_webhooks"):
        op.create_table(
            "team_webhooks",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            _uid(),
            sa.Column("kind", sa.String(8), nullable=False),
            sa.Column("url", sa.String(600), nullable=False),
            sa.Column("label", sa.String(80), nullable=True),
            _ts("created_at", nullable=False, default_now=True),
            sa.Column("last_status", sa.String(32), nullable=True),
            sa.CheckConstraint("kind IN ('slack','teams','generic')", name="ck_team_webhooks_kind"),
        )


def downgrade() -> None:
    bind = op.get_bind()
    for t in ("team_webhooks", "api_keys", "share_moments", "safety_checkins", "user_contacts", "business_inquiries"):
        if _has_table(bind, t):
            op.drop_table(t)

    if _has_column(bind, "paywall_events", "meta"):
        op.drop_column("paywall_events", "meta")
    for c in ("sectors", "alert_frequency"):
        if _has_column(bind, "user_preferences", c):
            op.drop_column("user_preferences", c)

    if bind.dialect.name == "postgresql":
        op.execute("ALTER TABLE user_areas DROP CONSTRAINT IF EXISTS ck_user_areas_source")
    existing_idx = {i["name"] for i in inspect(bind).get_indexes("user_areas")}
    for idx in ("uq_user_areas_share_slug", "ix_user_areas_type_active"):
        if idx in existing_idx:
            op.drop_index(idx, table_name="user_areas")
    for c in ("share_show_dates", "share_slug", "feed_id", "source", "ends_on", "starts_on",
              "geonameid", "radius_km", "lon", "lat"):
        if _has_column(bind, "user_areas", c):
            op.drop_column("user_areas", c)
    if _has_table(bind, "calendar_feeds"):
        op.drop_table("calendar_feeds")

    # 요금제 값 되돌리기: business 를 쓰는 줄이 있으면 free 로 낮춘 뒤 제약을 되돌린다
    if bind.dialect.name == "postgresql":
        op.execute("UPDATE users SET plan='free' WHERE plan='business'")
        op.execute("DELETE FROM subscriptions WHERE plan='business'")
    _swap_check("users", "ck_users_plan", "plan IN ('free','pro','pro_plus')")
    _swap_check("subscriptions", "ck_subscriptions_plan", "plan IN ('pro','pro_plus')")
    # 여행 패스 행은 결제 기록을 남기려고 지우지 않고 자동 갱신 없는 monthly 로 바꾼 뒤 제약을 되돌린다
    if bind.dialect.name == "postgresql":
        op.execute("UPDATE subscriptions SET billing_interval='monthly', auto_renewing=false "
                   "WHERE billing_interval='pass_30d'")
    _swap_check("subscriptions", "ck_subscriptions_billing_interval",
                "billing_interval IN ('monthly', 'annual', 'lifetime')")
