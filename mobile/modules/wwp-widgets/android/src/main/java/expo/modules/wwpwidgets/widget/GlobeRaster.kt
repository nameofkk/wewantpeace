package expo.modules.wwpwidgets.widget

import kotlin.math.PI
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * 지구본 한 장을 픽셀로 그린다. 안드로이드 API 를 쓰지 않아서 JVM 단위 테스트에서도 돌아간다.
 *
 * /v2 캐빈 창문의 지구(frontend/public/v2/app.js 'earth' 셰이더)와 같은 방식이다.
 * - 낮: 위성 사진(NASA Blue Marble)에 햇빛 방향 밝기
 * - 밤: 도시 불빛(NASA Black Marble)
 * - 낮밤 경계: 지금 시각(UTC)의 해 위치로 계산
 * - 가장자리: 푸른 대기 테두리
 * iOS 위젯(mobile/targets/widget/GlobeRenderer.swift)도 같은 계산을 한다. 한쪽을 고치면 다른 쪽도 고칠 것.
 */
class EquirectTexture(val width: Int, val height: Int, val pixels: IntArray)

/** 지구본 모양 값. 디자인 세션은 WidgetTheme.globeLook 에서 바꾼다. */
data class GlobeLook(
    /** 그림 칸 절반 대비 지구 반지름. 나머지는 대기 테두리 자리 */
    val globeScale: Double = 0.86,
    /** 대기 테두리 두께(지구 반지름 대비) */
    val haloWidth: Double = 0.07,
    val haloRgb: DoubleArray = doubleArrayOf(0.36, 0.62, 1.0),
    val haloAlpha: Double = 0.55,
    /** 낮 쪽: 바탕 밝기 + 햇빛 받는 정도 */
    val dayAmbient: Double = 0.30,
    val dayDiffuse: Double = 0.85,
    /** 밤 쪽 도시 불빛: 이 밝기 사이에서 켜진다 */
    val nightLo: Double = 0.10,
    val nightHi: Double = 0.60,
    val nightRgb: DoubleArray = doubleArrayOf(1.0, 0.76, 0.44),
    val nightGain: Double = 1.3,
    val nightFloorRgb: DoubleArray = doubleArrayOf(0.07, 0.085, 0.12),
    /** 낮밤 경계 부드러움 */
    val terminatorLo: Double = -0.12,
    val terminatorHi: Double = 0.16,
    /** 지구 가장자리 푸른 빛 */
    val rimRgb: DoubleArray = doubleArrayOf(0.3, 0.55, 1.0),
)

object GlobeRaster {
    private const val RAD = PI / 180.0

    /** 해가 머리 위에 있는 지점(위도, 경도). 균시차는 무시(±4° 이내). */
    fun subsolar(epochMillis: Long): DoubleArray {
        val decl = -23.44 * cos(2 * PI / 365.0 * (dayOfYearUtc(epochMillis) + 10))
        val hours = ((epochMillis % 86_400_000L) + 86_400_000L) % 86_400_000L / 3_600_000.0
        var lon = -15.0 * (hours - 12.0)
        if (lon < -180) lon += 360.0
        return doubleArrayOf(decl, lon)
    }

    private fun dayOfYearUtc(epochMillis: Long): Int {
        val cal = java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("UTC"))
        cal.timeInMillis = epochMillis
        return cal.get(java.util.Calendar.DAY_OF_YEAR)
    }

    /** 지구 반지름(픽셀) */
    fun radius(size: Int, look: GlobeLook): Double = size / 2.0 * look.globeScale

    /** 위도·경도 → 그림 위 좌표. 뒤쪽 반구면 null. [x, y, 앞면 정도 0~1] */
    fun project(lat: Double, lon: Double, centerLat: Double, centerLon: Double, size: Int, look: GlobeLook): DoubleArray? {
        val p = lat * RAD
        val dl = (lon - centerLon) * RAD
        val p0 = centerLat * RAD
        val c = sin(p0) * sin(p) + cos(p0) * cos(p) * cos(dl)
        if (c <= 0.0) return null
        val x = cos(p) * sin(dl)
        val y = cos(p0) * sin(p) - sin(p0) * cos(p) * cos(dl)
        val r = radius(size, look)
        return doubleArrayOf(size / 2.0 + x * r, size / 2.0 - y * r, c)
    }

    /** size×size ARGB 픽셀. 지구 밖은 투명(대기 테두리만 반투명). */
    fun render(
        size: Int,
        centerLat: Double,
        centerLon: Double,
        epochMillis: Long,
        day: EquirectTexture,
        night: EquirectTexture?,
        look: GlobeLook = GlobeLook(),
    ): IntArray {
        val out = IntArray(size * size)
        val r = radius(size, look)
        val p0 = centerLat * RAD
        val l0 = centerLon * RAD
        val sp0 = sin(p0)
        val cp0 = cos(p0)
        val sun = subsolar(epochMillis)
        val sl = sun[0] * RAD
        val so = sun[1] * RAD
        val sx = cos(sl) * cos(so)
        val sy = cos(sl) * sin(so)
        val sz = sin(sl)
        val haloOuter = 1.0 + look.haloWidth
        val half = size / 2.0

        for (py in 0 until size) {
            val y = (half - py - 0.5) / r
            for (px in 0 until size) {
                val x = (px + 0.5 - half) / r
                val r2 = x * x + y * y
                if (r2 > 1.0) {
                    val rr = sqrt(r2)
                    if (rr < haloOuter) {
                        val f = 1.0 - (rr - 1.0) / look.haloWidth
                        val a = f * f * look.haloAlpha
                        out[py * size + px] = argb(a, look.haloRgb[0], look.haloRgb[1], look.haloRgb[2])
                    }
                    continue
                }
                val z = sqrt(1.0 - r2)
                val lat = asin((z * sp0 + y * cp0).coerceIn(-1.0, 1.0))
                val lon = l0 + atan2(x, z * cp0 - y * sp0)
                val u = (((lon / (2 * PI) + 0.5) % 1.0) + 1.0) % 1.0
                val v = (0.5 - lat / PI).coerceIn(0.0, 1.0)

                val dRgb = sampleBilinear(day, u, v)
                val nl = if (night != null) red(sampleNearest(night, u, v)) / 255.0 else 0.0

                val cl = cos(lat)
                val d = cl * cos(lon) * sx + cl * sin(lon) * sy + sin(lat) * sz
                val k = smooth(look.terminatorLo, look.terminatorHi, d)
                val lit = look.dayAmbient + look.dayDiffuse * max(d, 0.0)
                val li = smooth(look.nightLo, look.nightHi, nl)
                val fr = (1.0 - z).pow(2.6)
                val rim = 0.04 + 0.6 * smooth(-0.25, 0.6, d)
                var rC = 0.0
                var gC = 0.0
                var bC = 0.0
                for (ch in 0..2) {
                    val dt = dRgb[ch]
                    val dc = dt * lit
                    val nc = look.nightRgb[ch] * li * look.nightGain + dt * look.nightFloorRgb[ch]
                    val c = nc * (1 - k) + dc * k + look.rimRgb[ch] * fr * rim
                    when (ch) { 0 -> rC = c; 1 -> gC = c; else -> bC = c }
                }
                out[py * size + px] = argb(1.0, rC, gC, bC)
            }
        }
        return out
    }

    private fun smooth(a: Double, b: Double, x: Double): Double {
        val t = ((x - a) / (b - a)).coerceIn(0.0, 1.0)
        return t * t * (3 - 2 * t)
    }

    private fun argb(a: Double, r: Double, g: Double, b: Double): Int {
        fun c(v: Double) = (min(1.0, max(0.0, v)) * 255.0 + 0.5).toInt()
        return (c(a) shl 24) or (c(r) shl 16) or (c(g) shl 8) or c(b)
    }

    private fun red(p: Int) = (p shr 16) and 0xff

    private fun sampleNearest(t: EquirectTexture, u: Double, v: Double): Int {
        val x = min(t.width - 1, (u * t.width).toInt())
        val y = min(t.height - 1, (v * t.height).toInt())
        return t.pixels[y * t.width + x]
    }

    private val tmp = ThreadLocal.withInitial { DoubleArray(3) }

    private fun sampleBilinear(t: EquirectTexture, u: Double, v: Double): DoubleArray {
        val fx = u * t.width - 0.5
        val fy = (v * t.height - 0.5).coerceIn(0.0, t.height - 1.0)
        val x0 = Math.floorMod(kotlin.math.floor(fx).toInt(), t.width)
        val x1 = (x0 + 1) % t.width
        val y0 = kotlin.math.floor(fy).toInt().coerceIn(0, t.height - 1)
        val y1 = min(t.height - 1, y0 + 1)
        val ax = fx - kotlin.math.floor(fx)
        val ay = fy - y0
        val p00 = t.pixels[y0 * t.width + x0]
        val p10 = t.pixels[y0 * t.width + x1]
        val p01 = t.pixels[y1 * t.width + x0]
        val p11 = t.pixels[y1 * t.width + x1]
        val o = tmp.get()!!
        for (ch in 0..2) {
            val sh = 16 - ch * 8
            val c00 = (p00 shr sh) and 0xff
            val c10 = (p10 shr sh) and 0xff
            val c01 = (p01 shr sh) and 0xff
            val c11 = (p11 shr sh) and 0xff
            val top = c00 + (c10 - c00) * ax
            val bot = c01 + (c11 - c01) * ax
            o[ch] = (top + (bot - top) * ay) / 255.0
        }
        return o
    }
}
