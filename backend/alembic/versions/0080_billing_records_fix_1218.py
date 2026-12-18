"""결제 기록 바로잡기 (2026-12-18): 구글 환불 반영, Dodo 중복 결제 줄, 만료일 이상값, 끝난 프로모 구독

운영 결제 기록을 Play Console·Dodo 관리 화면과 맞춰 보니 세 군데가 실제와 달랐다. 표·칸은 바꾸지 않고
기록만 고친다. 바꾸거나 지우는 행은 먼저 billing_fix_backup_1218 표에 통째로(JSON) 복사해 둔다.

1. 구글 주문 GPA.3348-0252-5658-26346 (2026-12-03 Pro+ €9.99): 12-05 14:17:34 UTC 구글에서 환불됐는데
   결제 기록엔 '성공'만 있었다(당시 코드가 환불 알림을 버림). → 같은 금액의 '환불' 줄을 더하고,
   구독 만료일(2027-01-03 로 남아 있던 값)을 환불 시각으로 맞춘다. 상태는 이미 expired.
2. Dodo 구독 sub_0NctpQ5GL1kvM2wJz7f8R: Dodo 실제 결제는 2건(4/17 $10.99, 5/17 $10.98)인데 DB 엔
   5/17 $9.99 줄이 하나 더 있었다(옛 subscription.renewed 처리가 구독 id 로 결제 줄을 하나 더 만듦). → 지운다.
   같은 구독의 만료일이 2045-04-17(Dodo '구독 기간 19년' 값)로 들어가 있었다 → 실제 마지막 기간 끝
   2026-06-17 13:41:14 UTC 로 고친다(Dodo 해지 6/17). 상태 cancelled 는 그대로.
3. 프로모 코드(promo:WWPRANKED1·TESTERFORYOU)로 받은 무료 Pro+ 6건: 2026-04 에 끝났는데 active 로 남음.
   → expired. 회원 등급은 이미 전부 free 라 건드리지 않는다. 앞으로는 expire_subscriptions 가 정리한다.

되돌리기(downgrade): 더한 환불 줄을 지우고, 백업 표의 원래 값으로 되돌린 뒤 백업 표를 지운다.

번호 0080 은 코디네이터 배정. 앞 번호 0079(놓친 알림 외래 키).

Revision ID: 0080
Revises: 0079
"""
from datetime import datetime, timezone

from alembic import op
from sqlalchemy import text

revision = "0080"
down_revision = "0079"
branch_labels = None
depends_on = None

BACKUP = "billing_fix_backup_1218"
FIX_TAG = "0080"

GOOGLE_ORDER = "GPA.3348-0252-5658-26346"
GOOGLE_REFUNDED_AT = datetime(2026, 12, 5, 14, 17, 34, tzinfo=timezone.utc)  # Play Console 주문 기록
GOOGLE_SUB_ID = "ac9f36a3-cdb8-4b0e-936a-6202fa22f520"

DODO_DUP_PAYMENT_ID = "6f32a255-a901-4e2a-8279-b2703fcec7e8"
DODO_DUP_TX = "sub_0NctpQ5GL1kvM2wJz7f8R"
DODO_SUB_ID = "cdb5dd00-1465-4b00-b030-0311c5c37eca"
DODO_PERIOD_END = datetime(2026, 6, 17, 13, 41, 14, tzinfo=timezone.utc)  # Dodo 현재 기간 끝

PROMO_SUB_IDS = (
    "70e726d8-f743-4584-b8b9-fe07ab63495d",
    "d92f4299-9beb-43ea-96b2-ef162e6f6120",
    "91a895b5-71c6-4ac3-a6ae-eb6db7e3c1ed",
    "3cd523ed-fb7c-4c55-9b30-303a165f6639",
    "f02236de-c23c-4e6e-9ebe-682cbf0b58d8",
    "dfe16361-d437-4012-a636-eef9088bfecf",
)


def _backup(bind, table: str, where: str, params: dict, action: str, note: str) -> None:
    bind.execute(text(
        f"INSERT INTO {BACKUP} (table_name, row_id, action, row_data, note) "
        f"SELECT :t, x.id, :a, to_jsonb(x), :n FROM {table} x WHERE {where}"
    ), {"t": table, "a": action, "n": note, **params})


def upgrade():
    bind = op.get_bind()
    bind.execute(text(f"""
        CREATE TABLE IF NOT EXISTS {BACKUP} (
            id BIGSERIAL PRIMARY KEY,
            table_name TEXT NOT NULL,
            row_id UUID NOT NULL,
            action TEXT NOT NULL,
            row_data JSONB,
            note TEXT,
            backed_up_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """))

    # ── 1. 구글 환불 ─────────────────────────────────────────────────────────
    # 원래 성공 줄의 금액·통화·구독·응답(청구 통화)을 그대로 쓰고, 환불 정보만 덧붙인다. 이미 있으면 안 넣는다.
    inserted = bind.execute(text("""
        INSERT INTO payment_history
            (id, user_id, subscription_id, amount, currency, status, platform, pg_transaction_id, pg_response, created_at)
        SELECT gen_random_uuid(), p.user_id, p.subscription_id, p.amount, p.currency, 'refunded', 'android',
               p.pg_transaction_id,
               COALESCE(p.pg_response, '{}'::jsonb) || jsonb_build_object(
                   'voided', jsonb_build_object('via', 'play_console', 'fix', CAST(:tag AS text),
                                                'refunded_at', '2026-12-05T14:17:34Z')),
               CAST(:refunded_at AS timestamptz)
        FROM payment_history p
        WHERE p.platform = 'android' AND p.pg_transaction_id = :order AND p.status = 'success'
          AND NOT EXISTS (
              SELECT 1 FROM payment_history r
              WHERE r.platform = 'android' AND r.pg_transaction_id = :order AND r.status = 'refunded'
          )
        RETURNING id
    """), {"order": GOOGLE_ORDER, "refunded_at": GOOGLE_REFUNDED_AT, "tag": FIX_TAG}).fetchall()
    for (new_id,) in inserted:
        bind.execute(text(
            f"INSERT INTO {BACKUP} (table_name, row_id, action, row_data, note) "
            "VALUES ('payment_history', :id, 'inserted', NULL, :n)"
        ), {"id": new_id, "n": f"{GOOGLE_ORDER} 환불 줄 추가"})

    where = "id = CAST(:id AS uuid) AND (expires_at IS NULL OR expires_at > CAST(:at AS timestamptz))"
    params = {"id": GOOGLE_SUB_ID, "at": GOOGLE_REFUNDED_AT}
    _backup(bind, "subscriptions", where, params, "updated", f"{GOOGLE_ORDER} 구독 만료일 → 환불 시각")
    bind.execute(text(
        "UPDATE subscriptions SET expires_at = CAST(:at AS timestamptz), next_billing_at = NULL, "
        "auto_renewing = false, updated_at = now() WHERE " + where
    ), params)

    # ── 2. Dodo 중복 결제 줄·만료일 이상값 ─────────────────────────────────────
    where = ("id = CAST(:id AS uuid) AND platform = 'dodopayments' AND pg_transaction_id = :tx "
             "AND status = 'success'")
    params = {"id": DODO_DUP_PAYMENT_ID, "tx": DODO_DUP_TX}
    _backup(bind, "payment_history", where, params, "deleted", "Dodo 실제 결제에 없는 중복 줄(구독 id 로 기록됨)")
    bind.execute(text("DELETE FROM payment_history WHERE " + where), params)

    where = "id = CAST(:id AS uuid) AND expires_at > TIMESTAMPTZ '2030-01-01 00:00:00+00'"
    params = {"id": DODO_SUB_ID}
    _backup(bind, "subscriptions", where, params, "updated", "만료일 2045 → 마지막 기간 끝 2026-06-17")
    bind.execute(text(
        "UPDATE subscriptions SET expires_at = CAST(:end AS timestamptz), "
        "next_billing_at = CASE WHEN next_billing_at > TIMESTAMPTZ '2030-01-01 00:00:00+00' "
        "THEN NULL ELSE next_billing_at END, updated_at = now() WHERE " + where
    ), {**params, "end": DODO_PERIOD_END})

    # ── 3. 끝난 프로모 구독 ───────────────────────────────────────────────────
    where = ("id = ANY(CAST(:ids AS uuid[])) AND status IN ('active', 'trial') "
             "AND expires_at < now() AND platform LIKE 'promo:%'")
    params = {"ids": list(PROMO_SUB_IDS)}
    _backup(bind, "subscriptions", where, params, "updated", "끝난 프로모 구독 active → expired")
    bind.execute(text(
        "UPDATE subscriptions SET status = 'expired', auto_renewing = false, updated_at = now() WHERE " + where
    ), params)


def downgrade():
    bind = op.get_bind()
    exists = bind.execute(text("SELECT to_regclass(:t)"), {"t": BACKUP}).scalar()
    if not exists:
        return
    # 더한 환불 줄 지우기
    bind.execute(text(f"""
        DELETE FROM payment_history
        WHERE id IN (SELECT row_id FROM {BACKUP} WHERE table_name = 'payment_history' AND action = 'inserted')
    """))
    # 지운 결제 줄 되살리기
    bind.execute(text(f"""
        INSERT INTO payment_history
        SELECT (jsonb_populate_record(NULL::payment_history, b.row_data)).*
        FROM {BACKUP} b
        WHERE b.table_name = 'payment_history' AND b.action = 'deleted'
          AND NOT EXISTS (SELECT 1 FROM payment_history p WHERE p.id = b.row_id)
    """))
    # 바꾼 구독 값 되돌리기
    bind.execute(text(f"""
        UPDATE subscriptions s SET
            status = o.status, auto_renewing = o.auto_renewing, expires_at = o.expires_at,
            next_billing_at = o.next_billing_at, updated_at = o.updated_at
        FROM {BACKUP} b, jsonb_populate_record(NULL::subscriptions, b.row_data) o
        WHERE b.table_name = 'subscriptions' AND b.action = 'updated' AND s.id = b.row_id
    """))
    bind.execute(text(f"DROP TABLE {BACKUP}"))
