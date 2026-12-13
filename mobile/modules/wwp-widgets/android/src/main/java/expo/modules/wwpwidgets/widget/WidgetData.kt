package expo.modules.wwpwidgets.widget

import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Locale
import java.util.TimeZone

/**
 * 서버 응답 모양 (backend/app/routers/widget.py).
 * - /widget/snapshot : 정보형 위젯
 * - /widget/globe    : 지구본 위젯
 * 0~100 점수는 오지 않는다. level 은 심각도 4단계(1 관심 · 2 주의 · 3 경계 · 4 심각).
 */
data class WidgetItem(
    val id: String,
    val countryCode: String,
    val title: String,
    val topic: String,
    val sources: Int,
    val verified: Boolean,
    val level: Int,
    val lastEventAt: Long?,
    val url: String,
) {
    /** 앱 안에서 열 경로 (/issues/…) */
    val path: String get() = url.substringAfter("wewantpeace.live", "").ifEmpty { "/issues/$id" }

    companion object {
        fun parse(o: JSONObject?): WidgetItem? {
            if (o == null) return null
            return WidgetItem(
                id = o.optString("id"),
                countryCode = o.optString("country_code"),
                title = o.optString("title"),
                topic = o.optString("topic"),
                sources = o.optInt("sources", 1),
                verified = o.optBoolean("verified"),
                level = o.optInt("level", 1).coerceIn(1, 4),
                lastEventAt = instant(o.optString("last_event_at")),
                url = o.optString("url"),
            )
        }
    }
}

data class CountryRow(
    val code: String,
    val verified24h: Int,
    val lastChangeAt: Long?,
    val latest: WidgetItem?,
)

data class Snapshot(
    val updatedAt: Long?,
    val generatedAt: Long?,
    val countries: List<CountryRow>,
    val top: List<WidgetItem>,
) {
    /** 정보형 위젯이 보여 줄 줄: 팔로우 나라가 있으면 그 나라들, 없으면 전 세계 확인된 변화 */
    val rows: List<Pair<String, WidgetItem?>>
        get() = if (countries.isNotEmpty()) countries.map { it.code to it.latest }
        else top.map { it.countryCode to it }

    val followsCountries: Boolean get() = countries.isNotEmpty()

    companion object {
        fun parse(json: String): Snapshot {
            val o = JSONObject(json)
            val cs = o.optJSONArray("countries") ?: JSONArray()
            val tp = o.optJSONArray("top") ?: JSONArray()
            return Snapshot(
                updatedAt = instant(o.optString("updated_at")),
                generatedAt = instant(o.optString("generated_at")),
                countries = (0 until cs.length()).map { i ->
                    val c = cs.getJSONObject(i)
                    CountryRow(
                        code = c.optString("code"),
                        verified24h = c.optInt("verified_24h"),
                        lastChangeAt = instant(c.optString("last_change_at")),
                        latest = WidgetItem.parse(c.optJSONObject("latest")),
                    )
                },
                top = (0 until tp.length()).mapNotNull { WidgetItem.parse(tp.optJSONObject(it)) },
            )
        }
    }
}

data class GlobePin(
    val code: String,
    val lat: Double,
    val lon: Double,
    val level: Int,
    val verified: Boolean,
    val sources: Int,
    val changes24h: Int,
    val followed: Boolean,
    /** worse | ease | flat : 색은 이 값으로만 (빨강·초록은 변화 방향에만) */
    val dir: String,
    val lastChangeAt: Long?,
    val latest: WidgetItem?,
)

data class GlobeData(
    val updatedAt: Long?,
    val generatedAt: Long?,
    val pins: List<GlobePin>,
    val headline: WidgetItem?,
) {
    /** 지구본 가운데에 둘 나라: 대표 소식 > 팔로우 나라 중 최근 > 가장 최근 */
    fun focus(): GlobePin? =
        pins.firstOrNull { it.code == headline?.countryCode }
            ?: pins.firstOrNull { it.followed }
            ?: pins.firstOrNull()

    companion object {
        fun parse(json: String): GlobeData {
            val o = JSONObject(json)
            val ps = o.optJSONArray("pins") ?: JSONArray()
            return GlobeData(
                updatedAt = instant(o.optString("updated_at")),
                generatedAt = instant(o.optString("generated_at")),
                pins = (0 until ps.length()).mapNotNull { i ->
                    val p = ps.getJSONObject(i)
                    val a = p.optJSONArray("anchor") ?: return@mapNotNull null
                    GlobePin(
                        code = p.optString("code"),
                        lat = a.optDouble(0),
                        lon = a.optDouble(1),
                        level = p.optInt("level", 1).coerceIn(1, 4),
                        verified = p.optBoolean("verified"),
                        sources = p.optInt("sources", 1),
                        changes24h = p.optInt("changes_24h"),
                        followed = p.optBoolean("followed"),
                        dir = p.optString("dir", "flat"),
                        lastChangeAt = instant(p.optString("last_change_at")),
                        latest = WidgetItem.parse(p.optJSONObject("latest")),
                    )
                },
                headline = WidgetItem.parse(o.optJSONObject("headline")),
            )
        }
    }
}

/** "2026-12-12T20:31:12Z" 또는 "2026-12-12T20:31:12.123456Z" → 유닉스 밀리초. API 24 에서도 돌게 java.time 을 안 쓴다. */
internal fun instant(s: String?): Long? {
    if (s.isNullOrEmpty() || s == "null") return null
    val base = s.substringBefore('.').removeSuffix("Z").substringBefore('+')
    return runCatching {
        SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.US).apply { timeZone = TimeZone.getTimeZone("UTC") }
            .parse(base)?.time
    }.getOrNull()
}
