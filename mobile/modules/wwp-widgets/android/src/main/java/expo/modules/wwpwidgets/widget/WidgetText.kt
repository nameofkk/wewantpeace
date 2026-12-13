package expo.modules.wwpwidgets.widget

import android.content.Context
import android.content.res.Configuration
import expo.modules.wwpwidgets.R
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

/** 위젯 글자: 앱 언어(ko/en)에 맞춘 리소스, 나라 이름, 단계 이름, '몇 분 전'. */
class WidgetText(base: Context, val lang: String) {
    private val loc: Locale = if (lang == "ko") Locale.KOREAN else Locale.ENGLISH
    // apply 안에서 그냥 locale 이라고 쓰면 Configuration 의 옛 locale 필드를 가리키므로 이름을 따로 둔다.
    val ctx: Context = base.createConfigurationContext(Configuration(base.resources.configuration).also { it.setLocale(loc) })

    fun s(id: Int, vararg args: Any): String = ctx.getString(id, *args)

    fun country(code: String): String =
        try {
            Locale.Builder().setRegion(code).build().getDisplayCountry(loc).ifBlank { code }
        } catch (e: Exception) {
            code
        }

    fun level(level: Int): String = s(
        when (level) {
            4 -> R.string.wwp_widget_level_4
            3 -> R.string.wwp_widget_level_3
            2 -> R.string.wwp_widget_level_2
            else -> R.string.wwp_widget_level_1
        }
    )

    /** "확인됨 · 매체 17곳" / "확인 전 · 매체 1곳" */
    fun sources(item: WidgetItem): String =
        if (item.verified) s(R.string.wwp_widget_verified_n, item.sources)
        else s(R.string.wwp_widget_unverified_n, item.sources)

    fun ago(epochMs: Long?, now: Long = System.currentTimeMillis()): String {
        if (epochMs == null) return ""
        val min = ((now - epochMs) / 60_000L).coerceAtLeast(0)
        return when {
            min < 1 -> s(R.string.wwp_widget_now)
            min < 60 -> s(R.string.wwp_widget_min_ago, min)
            min < 60 * 24 -> s(R.string.wwp_widget_h_ago, min / 60)
            else -> s(R.string.wwp_widget_d_ago, min / (60 * 24))
        }
    }

    /** "05:40 UTC 기준" (디자인 지침: 시각은 UTC) */
    fun updated(epochMs: Long?): String {
        if (epochMs == null) return s(R.string.wwp_widget_waiting)
        val hm = SimpleDateFormat("HH:mm", Locale.US).apply { timeZone = TimeZone.getTimeZone("UTC") }.format(Date(epochMs))
        return s(R.string.wwp_widget_updated_utc, hm)
    }
}
