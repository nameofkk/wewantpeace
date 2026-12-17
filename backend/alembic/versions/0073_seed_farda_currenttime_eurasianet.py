"""뉴스 피드 3개 추가: 라디오 파르다(이란), Current Time(러시아어권), Eurasianet(중앙아시아·캅카스)

경쟁 조사 2판 검증(2026-12-13)에서 고른, 무료이면서 상업 서비스에 쓸 수 있는 출처.
약관 조건은 backend/app/services/source_terms.py 에 있고, 수집기와 화면이 그 표를 따른다.
- RFE/RL(파르다·Current Time): 판매·광고·AI 학습 사용 금지, 발췌 표시 + 원문 링크, 사진 금지
- Eurasianet: CC BY-ND 4.0, 판매 금지, 저자·Eurasianet 표기 + 원문 링크, 사진 금지

이미 같은 사이트 피드가 있으면(운영 DB 에 Current Time 이 손으로 들어가 있을 수 있음) 넣지 않는다.
피드 주소는 2026-12-13 에 직접 받아 보고 확인했다(파르다 20건, Current Time 20건, Eurasianet 10건).

마이그레이션 번호는 코디네이터 배정(0073). main 에 합칠 때의 직전 번호는 0072(PR #32 번역 저장소)로 본다.
합치는 순서가 바뀌면 down_revision 을 그때의 마지막 번호로 맞출 것.

Revision ID: 0073
Revises: 0072
"""
from alembic import op
import sqlalchemy as sa

revision = "0073"
down_revision = "0072"
branch_labels = None
depends_on = None

FEEDS = [
    {
        "display_name": "Radio Farda (RFE/RL Persian)",
        "host": "radiofarda.com",
        "source_type": "rss", "tier": "A", "base_confidence": 0.85, "language": "fa",
        "feed_url": "https://www.radiofarda.com/api/zrttpol-vomx-tpeoogpi",
        "topics": ["conflict", "protest", "sanctions", "diplomacy"],
        "geo_focus": ["IR"],
    },
    {
        "display_name": "Current Time (RFE/RL)",
        "host": "currenttime.tv",
        "source_type": "rss", "tier": "A", "base_confidence": 0.85, "language": "ru",
        "feed_url": "https://www.currenttime.tv/api/zgbip_l-vomx-tpe-v_py",
        "topics": ["conflict", "protest", "sanctions", "diplomacy"],
        "geo_focus": ["RU", "UA", "BY", "MD", "KZ", "KG", "UZ", "TJ", "TM", "AM", "AZ", "GE"],
    },
    {
        "display_name": "Eurasianet",
        "host": "eurasianet.org",
        "source_type": "rss", "tier": "B", "base_confidence": 0.80, "language": "en",
        "feed_url": "https://eurasianet.org/rss",
        "topics": ["conflict", "protest", "diplomacy", "sanctions"],
        "geo_focus": ["KZ", "KG", "UZ", "TJ", "TM", "AM", "AZ", "GE", "AF", "MN"],
    },
]

_INSERT_SQL = sa.text("""
    INSERT INTO source_channels
      (display_name, source_type, tier, base_confidence, language,
       feed_url, topics, geo_focus, is_active, created_at, updated_at)
    SELECT
      :display_name, :source_type, :tier, :base_confidence, :language,
      :feed_url, :topics, :geo_focus, true, now(), now()
    WHERE NOT EXISTS (
      SELECT 1 FROM source_channels
      WHERE feed_url = :feed_url
         OR feed_url ILIKE :host_pattern_plain
         OR feed_url ILIKE :host_pattern_sub
    )
""").bindparams(
    sa.bindparam("topics", type_=sa.ARRAY(sa.Text())),
    sa.bindparam("geo_focus", type_=sa.ARRAY(sa.Text())),
)


def upgrade() -> None:
    conn = op.get_bind()
    for ch in FEEDS:
        conn.execute(_INSERT_SQL, {
            "display_name": ch["display_name"],
            "source_type": ch["source_type"],
            "tier": ch["tier"],
            "base_confidence": ch["base_confidence"],
            "language": ch["language"],
            "feed_url": ch["feed_url"],
            "topics": ch["topics"],
            "geo_focus": ch["geo_focus"],
            # https://radiofarda.com/... 와 https://www.radiofarda.com/... 둘 다 같은 사이트로 본다
            "host_pattern_plain": f"%://{ch['host']}/%",
            "host_pattern_sub": f"%.{ch['host']}/%",
        })


def downgrade() -> None:
    # 이 마이그레이션이 넣은 정확한 주소만 지운다(원래 있던 같은 사이트 피드는 그대로).
    conn = op.get_bind()
    for ch in FEEDS:
        conn.execute(
            sa.text("DELETE FROM source_channels WHERE feed_url = :feed_url"),
            {"feed_url": ch["feed_url"]},
        )
