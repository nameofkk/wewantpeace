"""
발사 지역(공격 경로 재료): 기사 속 우크라이나 공군·이스라엘군 발표에서 발사 지역 뽑기, 교전 점에 붙이기, API 로 내보내기.
"""
import json
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from backend.app.models.conflict_event import ConflictEvent
from backend.app.models.raw_event import RawEvent
from backend.app.models.source_channel import SourceChannel
from worker.collector import launch_origin_collector as LO
from worker.collector import launch_sites as LS

# 인터팩스-우크라이나가 옮긴 공군 발표 (2026-11-26)
IFX = (
    "Ukrainian air defense forces neutralized 87 of 113 Russian attack drones overnight on Thursday, the Ukrainian Air "
    "Force has reported. The Air Force noted that the enemy also attacked with Iskander-M, Zircon and S-400 ballistic "
    "missiles launched from Russia's Bryansk and Kursk regions. The number of missiles launched and information on how "
    "many were intercepted were not provided. Shahed drones (76 of them jet-powered), Gerbera drones and Parodiya-type "
    "decoy drones were launched from the directions of Oryol, Bryansk, Primorsko-Akhtarsk and Millerovo in Russia, as "
    "well as from occupied Donetsk and Hvardiiske in Crimea. Strikes were recorded at 20 locations."
)
# 공군 텔레그램 원문 꼴 (우크라이나어)
UK = ("У ніч на 1 вересня (з 18:00 31 серпня) противник атакував 86 ударними БпЛА типу Shahed, Гербера та дронами-імітаторами "
      "з напрямків: Курськ, Орел, Брянськ, Міллерово, Приморсько-Ахтарськ – РФ, Гвардійське – ТОТ АР Крим.")


def ids(text):
    return [s.id for s in LO.extract_sites(text)]


def test_extract_air_force_statements():
    assert ids(IFX) == ["bryansk", "kursk", "oryol", "primorsko", "millerovo", "donetsk", "hvardiiske"]
    assert ids(UK) == ["kursk", "oryol", "bryansk", "millerovo", "primorsko", "hvardiiske"]
    # 드론 낱말이 다음 문장에 있는 꼴 (NV 가 옮긴 발표)
    assert ids("Launches were carried out from Kursk, Oryol and Millerovo in Russia and Hvardiiske in occupied Crimea. "
               "Russia attacked with 86 drones.") == ["kursk", "oryol", "millerovo", "hvardiiske"]
    # 폭격기·배에서 쏜 순항 미사일: "over the Caspian Sea" 의 over 는 과녁 낱말로 자르지 않는다
    assert ids("Four Kh-101 cruise missiles were launched from Tu-95MS aircraft over the Caspian Sea, "
               "and Kalibr missiles were fired from the Black Sea.") == ["caspian", "black_sea"]
    # 크림 안의 좁은 곳이 있으면 넓은 이름(크림)은 뺀다
    assert ids("Drones were launched from Crimea and from Hvardiiske.") == ["hvardiiske"]
    assert ids("Drones were launched from occupied Crimea overnight.") == ["crimea"]


def test_extract_ignores_targets_and_other_launches():
    # 우크라이나 드론이 브랸스크를 공격: at 뒤는 과녁이라 발사 지역이 아니다
    assert ids("Ukrainian drones launched from Sumy oblast at Bryansk and Kursk overnight, Russia's ministry said.") == []
    assert ids("Russia launched its full-scale invasion in February 2022.") == []
    assert ids("Russia launched 152 drones overnight, 105 of which were intercepted, and missiles hit Kharkiv.") == []
    assert ids("The president returned from Kursk. Talks were launched from Rostov. The weather was fine.") == []
    assert ids("Friedrich Engels wrote from London.") == []
    assert ids("Hezbollah fired dozens of rockets from Lebanon at Kiryat Shmona.") == ["lebanon"]


def test_middle_east_and_basis():
    t = "Sirens sounded in central Israel after a ballistic missile was launched from Yemen toward Tel Aviv, the IDF said."
    assert ids(t) == ["yemen"] and LO.basis_of(t) == "idf"
    assert LO.basis_of(IFX) == "ua_af" and LO.basis_of(UK) == "news"
    assert LO.basis_of("Повітряні сили повідомили") == "ua_af"


def _ev(ext, cc, lat, lon, etype="battle", hours=0.0, now=None, **kw):
    now = now or datetime.now(timezone.utc)
    return ConflictEvent(source="gdelt", external_id=ext, event_type=etype, occurred_at=now + timedelta(hours=hours),
                         country_code=cc, lat=lat, lon=lon, is_estimated=True, source_count=3, **kw)


def _rep(rid, sites, now, hours=0.0, basis="ua_af"):
    return LO.Report(rid, now + timedelta(hours=hours), sites, basis, "Interfax-Ukraine", "https://example.org/af")


UA_SITES = ["oryol", "bryansk", "primorsko", "millerovo", "donetsk", "hvardiiske"]


def test_pick_origin_rules():
    now = datetime.now(timezone.utc)
    reps = [_rep("r1", UA_SITES, now), _rep("r2", ["yemen"], now, basis="idf")]
    pick = lambda ev: (lambda g: g and (g[0].rid, g[1].id))(LO.pick_origin(ev, reps))
    assert pick(_ev("kyiv", "UA", 50.45, 30.52, hours=4)) == ("r1", "bryansk")     # 키이우에서 가장 가까운 발사 지역
    assert pick(_ev("kharkiv", "UA", 49.99, 36.23, hours=-3)) == ("r1", "donetsk")
    assert pick(_ev("kyiv-air", "UA", 50.5, 30.6, etype="air_strike")) == ("r1", "bryansk")
    assert pick(_ev("pokrovsk", "UA", 48.28, 37.18)) is None                         # 전선 지상전엔 안 붙인다
    assert pick(_ev("kyiv-shell", "UA", 50.45, 30.52, etype="shelling")) is None     # 포격은 발사 지역과 무관
    assert pick(_ev("kyiv-old", "UA", 50.45, 30.52, hours=-20)) is None              # 발표 16시간 전보다 앞
    assert pick(_ev("kyiv-late", "UA", 50.45, 30.52, hours=9)) is None               # 발표 8시간 뒤보다 늦음
    assert pick(_ev("kyiv-has", "UA", 50.45, 30.52, origin_lat=1.0, origin_lon=1.0)) is None  # 이미 있으면 그대로
    assert pick(_ev("tlv", "IL", 32.08, 34.78, etype="air_strike")) == ("r2", "yemen")
    assert pick(_ev("jazan", "SA", 16.89, 42.55)) == ("r2", "yemen")
    assert pick(_ev("jerusalem", "IL", 31.77, 35.23)) is None  # 수도는 정치 기사 좌표가 많아 뺐다
    assert pick(_ev("moscow", "RU", 55.75, 37.62)) is None     # 러시아를 겨냥한 발표는 없다
    # 두 발표가 모두 창 안이면 시각이 가까운 쪽
    reps2 = [_rep("early", ["kursk"], now, hours=-6), _rep("late", ["primorsko"], now, hours=1)]
    g = LO.pick_origin(_ev("odesa", "UA", 46.48, 30.73), reps2)
    assert g[0].rid == "late" and g[1].id == "primorsko"


async def test_attach_writes_origin_and_source(db):
    now = datetime.now(timezone.utc)
    db.add_all([_ev("lo-kyiv", "UA", 50.45, 30.52, hours=2, now=now),
                _ev("lo-front", "UA", 48.28, 37.18, hours=2, now=now)])
    await db.flush()
    n = await LO.LaunchOriginCollector().attach(db, [_rep("r1", UA_SITES, now)], now)
    assert n == 1
    rows = {e.external_id: e for e in (await db.execute(
        select(ConflictEvent).where(ConflictEvent.external_id.in_(["lo-kyiv", "lo-front"])))).scalars()}
    k = rows["lo-kyiv"]
    assert (k.origin_lat, k.origin_lon, k.origin_estimated) == (LS.SITE_BY_ID["bryansk"].lat, LS.SITE_BY_ID["bryansk"].lon, True)
    assert k.raw["origin"]["name"] == "Bryansk" and k.raw["origin"]["cc"] == "RU" and k.raw["origin"]["basis"] == "ua_af"
    assert k.raw["origin"]["url"] == "https://example.org/af" and k.raw["origin"]["km"] == 60
    assert rows["lo-front"].origin_lat is None
    assert await LO.LaunchOriginCollector().attach(db, [_rep("r1", UA_SITES, now)], now) == 0  # 다시 돌아도 그대로


async def test_collect_reads_articles_once_and_attaches(db, redis_mock):
    now = datetime.now(timezone.utc)
    ch = SourceChannel(display_name="Interfax-Ukraine", tier="B", source_type="rss",
                       feed_url="https://en.interfax.com.ua/news/last.rss", is_active=True, topics=[], geo_focus=[])
    db.add(ch)
    await db.flush()
    db.add_all([
        RawEvent(source_channel_id=ch.id, source_type="rss", external_id="lo-a1", raw_text=IFX,
                 raw_metadata={"title": "Air defense downs 87 of 113 Russian drones", "link": "https://en.interfax.com.ua/x.html",
                               "published": (now - timedelta(hours=1)).isoformat()},
                 collected_at=now - timedelta(minutes=50)),
        RawEvent(source_channel_id=ch.id, source_type="rss", external_id="lo-a2",
                 raw_text="The cabinet launched from today a new grant programme.",
                 raw_metadata={"title": "Grants"}, collected_at=now - timedelta(minutes=40)),
        RawEvent(source_type="rss", external_id="lo-old", raw_text=IFX, raw_metadata={},
                 collected_at=now - timedelta(hours=40)),  # 처음 되짚는 36시간보다 앞
        _ev("lo-c-kyiv", "UA", 50.44, 30.50, hours=-0.5, now=now),
    ])
    await db.flush()
    col = LO.LaunchOriginCollector()
    r = await col.collect(db, redis_mock)
    assert (r.scanned, r.reports, r.attached, r.errors) == (2, 1, 1, [])
    stored = json.loads((await redis_mock.hgetall(LO._REPORTS_KEY))[next(iter(await redis_mock.hgetall(LO._REPORTS_KEY)))])
    assert stored["basis"] == "ua_af" and stored["outlet"] == "Interfax-Ukraine" and stored["url"] == "https://en.interfax.com.ua/x.html"
    ev = (await db.execute(select(ConflictEvent).where(ConflictEvent.external_id == "lo-c-kyiv"))).scalars().one()
    assert ev.raw["origin"]["site"] == "bryansk"
    # 두 번째 회차: 새 기사가 없으면 아무것도 안 읽는다 (기억한 발표는 그대로)
    r = await col.collect(db, redis_mock)
    assert (r.scanned, r.reports, r.attached) == (0, 0, 0)
    assert len(await redis_mock.hgetall(LO._REPORTS_KEY)) == 1


async def test_old_reports_are_dropped(redis_mock):
    now = datetime.now(timezone.utc)
    await redis_mock.hset(LO._REPORTS_KEY, "old", _rep("old", ["kursk"], now, hours=-31).to_json())
    await redis_mock.hset(LO._REPORTS_KEY, "new", _rep("new", ["kursk"], now, hours=-2).to_json())
    await redis_mock.hset(LO._REPORTS_KEY, "bad", "{not json")
    got = await LO.LaunchOriginCollector().load_reports(redis_mock, now)
    assert [r.rid for r in got] == ["new"]
    assert set(await redis_mock.hkeys(LO._REPORTS_KEY)) == {"new"}


def test_api_gives_origin_name_source_and_blurs():
    from backend.app.routers.conflict import _out
    now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
    ev = ConflictEvent(source="gdelt", external_id="o-1", event_type="battle", occurred_at=now - timedelta(hours=10),
                       country_code="UA", lat=50.45, lon=30.52, origin_lat=53.24, origin_lon=34.36, origin_estimated=True,
                       is_estimated=True, source_count=3, confidence=0.6, geo_precision=1,
                       raw={"origin": {"site": "bryansk", "name": "Bryansk", "cc": "RU", "km": 60, "basis": "ua_af",
                                       "url": "https://en.interfax.com.ua/x.html"}})
    o = _out(ev, now)
    assert (o.origin_lat, o.origin_lon) == (53.25, 34.25)  # 발사 지역도 약 55km 칸 가운데로
    assert (o.origin_name, o.origin_cc, o.origin_km, o.origin_basis) == ("Bryansk", "RU", 60, "ua_af")
    assert o.origin_url == "https://en.interfax.com.ua/x.html"
    ev.raw["origin"]["url"] = "javascript:alert(1)"
    assert _out(ev, now).origin_url is None
    plain = ConflictEvent(source="gdelt", external_id="o-2", event_type="battle", occurred_at=now, country_code="UA",
                          lat=50.45, lon=30.52, is_estimated=True, source_count=3, confidence=0.6, geo_precision=1, raw={})
    p = _out(plain, now)
    assert p.origin_lat is None and p.origin_name is None and p.origin_basis is None


def test_launch_origins_run_every_15_minutes():
    from worker.celery_app import app as celery_app
    s = celery_app.conf.beat_schedule["collect-launch-origins"]
    assert s["task"] == "worker.tasks.collect_launch_origins"
    assert s["schedule"].minute == {9, 24, 39, 54}
