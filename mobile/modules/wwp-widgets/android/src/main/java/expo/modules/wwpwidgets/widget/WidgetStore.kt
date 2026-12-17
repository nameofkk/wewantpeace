package expo.modules.wwpwidgets.widget

import android.content.Context
import android.content.SharedPreferences
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

/**
 * 위젯이 쓰는 설정과 마지막 응답.
 * - 팔로우 나라·언어: 앱(웹 화면)이 WIDGET_SYNC 로 넘겨준 값. 없으면 전 세계 소식.
 * - 마지막 응답: 네트워크가 끊겨도 위젯이 빈 화면이 되지 않게 보관.
 */
object WidgetStore {
    const val API_BASE = "https://api.wewantpeace.live"
    private const val PREFS = "wwp_widgets"

    private fun prefs(ctx: Context): SharedPreferences =
        ctx.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun setConfig(ctx: Context, countries: List<String>, lang: String?) {
        val clean = countries.map { it.trim().uppercase() }.filter { it.matches(Regex("^[A-Z]{2}$")) }.distinct().take(5)
        prefs(ctx).edit()
            .putString("countries", clean.joinToString(","))
            .putString("lang", if (lang == "ko") "ko" else if (lang == "en") "en" else null)
            .apply()
    }

    fun countries(ctx: Context): List<String> =
        prefs(ctx).getString("countries", "").orEmpty().split(",").filter { it.length == 2 }

    /** 앱에서 고른 언어, 없으면 휴대폰 언어 */
    fun lang(ctx: Context): String =
        prefs(ctx).getString("lang", null)
            ?: if (ctx.resources.configuration.locales[0].language == "ko") "ko" else "en"

    fun cachedSnapshot(ctx: Context): Snapshot? =
        prefs(ctx).getString("snapshot", null)?.let { runCatching { Snapshot.parse(it) }.getOrNull() }

    fun cachedGlobe(ctx: Context): GlobeData? =
        prefs(ctx).getString("globe", null)?.let { runCatching { GlobeData.parse(it) }.getOrNull() }

    fun lastFetchAt(ctx: Context): Long = prefs(ctx).getLong("fetched_at", 0L)

    /** 서버에서 두 응답을 받아 저장. 실패해도 예전 값은 그대로 둔다. 성공하면 true. */
    fun refresh(ctx: Context): Boolean {
        val q = buildString {
            append("lang=").append(lang(ctx))
            val cs = countries(ctx)
            if (cs.isNotEmpty()) append("&countries=").append(URLEncoder.encode(cs.joinToString(","), "UTF-8"))
        }
        val snap = get("$API_BASE/widget/snapshot?$q")
        val globe = get("$API_BASE/widget/globe?$q")
        val ed = prefs(ctx).edit()
        if (snap != null && runCatching { Snapshot.parse(snap) }.isSuccess) ed.putString("snapshot", snap)
        if (globe != null && runCatching { GlobeData.parse(globe) }.isSuccess) ed.putString("globe", globe)
        if (snap != null || globe != null) ed.putLong("fetched_at", System.currentTimeMillis())
        ed.apply()
        return snap != null || globe != null
    }

    private fun get(url: String): String? {
        var conn: HttpURLConnection? = null
        return try {
            conn = (URL(url).openConnection() as HttpURLConnection).apply {
                connectTimeout = 10_000
                readTimeout = 15_000
                setRequestProperty("Accept", "application/json")
                setRequestProperty("User-Agent", "WeWantPeace-Widget/1 (Android)")
            }
            if (conn.responseCode != 200) null else conn.inputStream.bufferedReader().use { it.readText() }
        } catch (e: Exception) {
            null
        } finally {
            conn?.disconnect()
        }
    }
}
