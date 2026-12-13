package expo.modules.wwpwidgets.widget

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.os.Bundle

/** 두 위젯의 공통 동작: 그리기, 30분 주기 등록, 크기 바뀌면 다시 그리기. */
abstract class BaseWidgetProvider : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        ids.forEach { WidgetRender.update(ctx, mgr, it, this::class.java) }
        WidgetUpdateWorker.schedule(ctx)
        // 처음 놓았거나 마지막 응답이 오래됐으면 바로 한 번 받아 온다
        if (System.currentTimeMillis() - WidgetStore.lastFetchAt(ctx) > 10 * 60_000L) {
            WidgetUpdateWorker.refreshNow(ctx)
        }
    }

    override fun onAppWidgetOptionsChanged(ctx: Context, mgr: AppWidgetManager, id: Int, options: Bundle) {
        WidgetRender.update(ctx, mgr, id, this::class.java)
    }

    override fun onEnabled(ctx: Context) {
        WidgetUpdateWorker.schedule(ctx)
    }

    override fun onDisabled(ctx: Context) {
        if (!WidgetRender.anyWidget(ctx)) WidgetUpdateWorker.cancel(ctx)
    }
}

/** 지구본 위젯: 지금 소식이 있는 나라마다 핀. 크면 대표 소식 제목도. */
class GlobeWidgetProvider : BaseWidgetProvider()

/** 정보형 위젯: 작으면 소식 하나, 크면 팔로우 나라(또는 전 세계 확인된 변화) 목록. */
class BriefWidgetProvider : BaseWidgetProvider()

internal fun providers(ctx: Context) = listOf(
    ComponentName(ctx, GlobeWidgetProvider::class.java),
    ComponentName(ctx, BriefWidgetProvider::class.java),
)
