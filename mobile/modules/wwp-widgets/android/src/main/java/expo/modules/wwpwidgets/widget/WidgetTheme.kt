package expo.modules.wwpwidgets.widget

import android.content.Context
import androidx.core.content.ContextCompat
import expo.modules.wwpwidgets.R

/**
 * 위젯 디자인 값 한곳 모음. 디자인 세션은 이 파일과 아래 리소스만 바꾸면 된다.
 *
 * - 색·글자 크기·여백: res/values/wwp_widget_theme.xml
 * - 배치(어디에 무엇이 오는지): res/layout/wwp_widget_*.xml
 * - 문구(한/영): res/values/wwp_widget_strings.xml, res/values-ko/wwp_widget_strings.xml
 * - 지구본 모양(대기 두께, 밤 불빛 세기 등): 아래 globeLook
 * - 핀 모양(크기, 테두리): 아래 pin* 값
 *
 * 규칙(docs/DESIGN_GUIDE.md): 빨강·초록은 변화 방향에만, 0~100 점수 금지, 12px(sp) 미만 글자 금지.
 */
class WidgetTheme(ctx: Context) {
    val bg = ContextCompat.getColor(ctx, R.color.wwp_widget_bg)
    val ink = ContextCompat.getColor(ctx, R.color.wwp_widget_ink)
    val dim = ContextCompat.getColor(ctx, R.color.wwp_widget_dim)
    val worse = ContextCompat.getColor(ctx, R.color.wwp_widget_worse)
    val ease = ContextCompat.getColor(ctx, R.color.wwp_widget_ease)
    val pinFlat = ContextCompat.getColor(ctx, R.color.wwp_widget_pin_flat)
    val pinOutline = ContextCompat.getColor(ctx, R.color.wwp_widget_bg)

    /** 지구본 픽셀 그리기 값 (iOS GlobeRenderer 와 같은 기본값) */
    val globeLook = GlobeLook()

    /** 핀 반지름(지구 반지름 대비): 단계 1~4 */
    val pinRadius = doubleArrayOf(0.018, 0.022, 0.027, 0.033)

    /** 화면 밀도와 상관없이 최소 핀 반지름(px) */
    val pinMinPx = 3.0f

    /** 확인 안 된(매체 3곳 미만) 소식: 점선 고리 */
    val unverifiedDash = floatArrayOf(3f, 2.5f)

    /** 팔로우한 나라: 바깥 고리 */
    val followRingGap = 1.9f

    /** 대표 소식: 은은한 빛 */
    val headlineGlow = 3.2f

    /** 지구본 기울기: 가운데 나라 위도를 이만큼만 따라간다(극지방으로 너무 눕지 않게) */
    val tiltFollow = 0.7
    val tiltMin = -30.0
    val tiltMax = 45.0

    fun pinColor(dir: String, verified: Boolean): Int = when {
        !verified -> pinFlat
        dir == "worse" -> worse
        dir == "ease" -> ease
        else -> pinFlat
    }
}
