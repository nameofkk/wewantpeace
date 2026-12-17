package expo.modules.wwpwidgets.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews
import expo.modules.wwpwidgets.R
import kotlin.math.min
import kotlin.math.roundToInt

/**
 * 위젯 화면 만들기. 무엇을 보여 줄지(데이터)는 여기서, 어떻게 보일지(색·글자·배치)는
 * res/layout/wwp_widget_*.xml 과 res/values/wwp_widget_theme.xml 에서 정한다.
 */
object WidgetRender {
    /** 이 높이(dp)보다 작으면 '작은' 배치 */
    private const val SMALL_H_DP = 150
    /** 이 너비(dp)보다 좁으면 목록 대신 소식 하나 */
    private const val NARROW_W_DP = 200

    fun updateAll(ctx: Context) {
        val mgr = AppWidgetManager.getInstance(ctx)
        mgr.getAppWidgetIds(android.content.ComponentName(ctx, GlobeWidgetProvider::class.java))
            .forEach { update(ctx, mgr, it, GlobeWidgetProvider::class.java) }
        mgr.getAppWidgetIds(android.content.ComponentName(ctx, BriefWidgetProvider::class.java))
            .forEach { update(ctx, mgr, it, BriefWidgetProvider::class.java) }
    }

    fun anyWidget(ctx: Context): Boolean {
        val mgr = AppWidgetManager.getInstance(ctx)
        return providers(ctx).any { mgr.getAppWidgetIds(it).isNotEmpty() }
    }

    fun update(ctx: Context, mgr: AppWidgetManager, id: Int, kind: Class<*>) {
        val opts = mgr.getAppWidgetOptions(id)
        // 세로 모드 기준: 너비는 MIN_WIDTH, 높이는 MAX_HEIGHT
        val wDp = opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 180).takeIf { it > 0 } ?: 180
        val hDp = opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 180).takeIf { it > 0 } ?: 180
        val text = WidgetText(ctx, WidgetStore.lang(ctx))
        val views = runCatching {
            if (kind == GlobeWidgetProvider::class.java) globe(ctx, text, wDp, hDp) else brief(ctx, text, wDp, hDp)
        }.getOrElse { RemoteViews(ctx.packageName, R.layout.wwp_widget_error) }
        mgr.updateAppWidget(id, views)
    }

    // ── 지구본 위젯 ──────────────────────────────────────────────

    private fun globe(ctx: Context, t: WidgetText, wDp: Int, hDp: Int): RemoteViews {
        val data = WidgetStore.cachedGlobe(ctx)
        val small = hDp < SMALL_H_DP || wDp < NARROW_W_DP
        val v = RemoteViews(ctx.packageName, R.layout.wwp_widget_globe)
        // 지구본 그림: 위젯 짧은 변 크기, 화면 밀도 반영(최대 900px)
        val side = dp(ctx, min(wDp, hDp)).coerceAtMost(900)
        v.setImageViewBitmap(R.id.wwp_globe_image, GlobeBitmap.draw(ctx, data, side))
        val head = data?.headline
        if (!small && head != null) {
            v.setViewVisibility(R.id.wwp_globe_headline, View.VISIBLE)
            v.setTextViewText(R.id.wwp_globe_headline, head.title)
            v.setTextViewText(R.id.wwp_globe_meta, "${t.country(head.countryCode)} · ${t.level(head.level)} · ${t.ago(head.lastEventAt)}")
        } else {
            v.setViewVisibility(R.id.wwp_globe_headline, View.GONE)
            val n = data?.pins?.count { it.verified } ?: 0
            v.setTextViewText(R.id.wwp_globe_meta, if (data == null) t.s(R.string.wwp_widget_waiting) else t.s(R.string.wwp_widget_globe_count, n))
        }
        v.setTextViewText(R.id.wwp_globe_updated, t.updated(data?.generatedAt))
        v.setViewVisibility(R.id.wwp_globe_updated, if (small) View.GONE else View.VISIBLE)
        v.setOnClickPendingIntent(R.id.wwp_globe_root, open(ctx, head?.path ?: "/", 0))
        return v
    }

    // ── 정보형 위젯 ──────────────────────────────────────────────

    private fun brief(ctx: Context, t: WidgetText, wDp: Int, hDp: Int): RemoteViews {
        val snap = WidgetStore.cachedSnapshot(ctx)
        val rows = snap?.rows.orEmpty()
        if (wDp < NARROW_W_DP || hDp < 110) return briefSmall(ctx, t, snap, rows.firstOrNull { it.second != null } ?: rows.firstOrNull())

        val v = RemoteViews(ctx.packageName, R.layout.wwp_widget_brief_list)
        v.setTextViewText(R.id.wwp_brief_title, t.s(if (snap?.followsCountries == true) R.string.wwp_widget_followed else R.string.wwp_widget_world))
        v.setTextViewText(R.id.wwp_brief_updated, t.updated(snap?.generatedAt))
        v.removeAllViews(R.id.wwp_brief_rows)
        // 높이에 맞춰 줄 수: 한 줄 약 64dp
        val maxRows = ((hDp - 44) / 64).coerceIn(1, 5)
        if (rows.isEmpty()) {
            v.setViewVisibility(R.id.wwp_brief_empty, View.VISIBLE)
            v.setTextViewText(R.id.wwp_brief_empty, t.s(if (snap == null) R.string.wwp_widget_waiting else R.string.wwp_widget_no_changes))
        } else {
            v.setViewVisibility(R.id.wwp_brief_empty, View.GONE)
        }
        rows.take(maxRows).forEachIndexed { i, (code, item) ->
            val r = RemoteViews(ctx.packageName, R.layout.wwp_widget_brief_row)
            r.setTextViewText(R.id.wwp_row_place, if (item != null) "${t.country(code)} · ${t.level(item.level)}" else t.country(code))
            r.setTextViewText(R.id.wwp_row_ago, t.ago(item?.lastEventAt))
            r.setTextViewText(R.id.wwp_row_title, item?.title ?: t.s(R.string.wwp_widget_country_quiet))
            r.setTextViewText(R.id.wwp_row_sources, item?.let { t.sources(it) } ?: "")
            r.setViewVisibility(R.id.wwp_row_sources, if (item != null && hDp >= 250) View.VISIBLE else View.GONE)
            r.setOnClickPendingIntent(R.id.wwp_row_root, open(ctx, item?.path ?: "/", 100 + i))
            v.addView(R.id.wwp_brief_rows, r)
        }
        v.setOnClickPendingIntent(R.id.wwp_brief_root, open(ctx, "/", 1))
        return v
    }

    private fun briefSmall(ctx: Context, t: WidgetText, snap: Snapshot?, row: Pair<String, WidgetItem?>?): RemoteViews {
        val v = RemoteViews(ctx.packageName, R.layout.wwp_widget_brief_small)
        val item = row?.second
        when {
            item != null -> {
                v.setTextViewText(R.id.wwp_small_place, "${t.country(item.countryCode)} · ${t.level(item.level)}")
                v.setTextViewText(R.id.wwp_small_title, item.title)
                v.setTextViewText(R.id.wwp_small_meta, "${t.sources(item)} · ${t.ago(item.lastEventAt)}")
            }
            row != null -> {
                v.setTextViewText(R.id.wwp_small_place, t.country(row.first))
                v.setTextViewText(R.id.wwp_small_title, t.s(R.string.wwp_widget_country_quiet))
                v.setTextViewText(R.id.wwp_small_meta, t.updated(snap?.generatedAt))
            }
            else -> {
                v.setTextViewText(R.id.wwp_small_place, t.s(R.string.wwp_widget_app_name))
                v.setTextViewText(R.id.wwp_small_title, t.s(if (snap == null) R.string.wwp_widget_waiting else R.string.wwp_widget_no_changes))
                v.setTextViewText(R.id.wwp_small_meta, "")
            }
        }
        v.setOnClickPendingIntent(R.id.wwp_small_root, open(ctx, item?.path ?: "/", 2))
        return v
    }

    // ── 공통 ────────────────────────────────────────────────────

    /** 앱을 열고 그 경로(/issues/…)로 이동. 앱의 App.tsx 가 wewantpeace://open?path= 를 처리한다. */
    fun open(ctx: Context, path: String, req: Int): PendingIntent {
        val safe = if (path.startsWith("/") && !path.startsWith("//")) path else "/"
        val uri = Uri.parse("wewantpeace://open?path=" + Uri.encode(safe))
        var intent = Intent(Intent.ACTION_VIEW, uri).setPackage(ctx.packageName)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
        if (intent.resolveActivity(ctx.packageManager) == null) {
            intent = ctx.packageManager.getLaunchIntentForPackage(ctx.packageName) ?: intent
        }
        return PendingIntent.getActivity(
            ctx, req, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }

    private fun dp(ctx: Context, v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), ctx.resources.displayMetrics).roundToInt()
}
