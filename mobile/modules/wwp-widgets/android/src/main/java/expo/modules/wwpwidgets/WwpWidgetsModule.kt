package expo.modules.wwpwidgets

import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition
import expo.modules.wwpwidgets.widget.WidgetRender
import expo.modules.wwpwidgets.widget.WidgetStore
import expo.modules.wwpwidgets.widget.WidgetUpdateWorker

/**
 * 앱(JS) → 홈 화면 위젯.
 * - setConfig: 웹 화면이 알려 준 팔로우 나라·언어를 위젯에 저장하고 바로 새로 받아 오게 한다.
 * - reload: 위젯을 다시 그린다.
 * 다이내믹 아일랜드 함수는 iOS 전용이라 안드로이드에서는 아무것도 하지 않는다.
 */
class WwpWidgetsModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("WwpWidgets")

    Events("onLiveActivityToken")

    Function("setConfig") { countries: List<String>, lang: String? ->
      val ctx = appContext.reactContext ?: return@Function
      WidgetStore.setConfig(ctx, countries, lang)
      WidgetRender.updateAll(ctx)
      WidgetUpdateWorker.refreshNow(ctx)
    }

    Function("reload") {
      val ctx = appContext.reactContext
      if (ctx != null) {
        WidgetRender.updateAll(ctx)
        WidgetUpdateWorker.refreshNow(ctx)
      }
      null
    }

    Function("isLiveActivitySupported") { false }

    AsyncFunction("startLiveActivity") { _: Map<String, Any?> -> null }

    AsyncFunction("endLiveActivities") { }

    Function("pendingLiveActivityTokens") { emptyList<Map<String, Any?>>() }

    Function("clearLiveActivityTokens") { _: List<String> -> }
  }
}
