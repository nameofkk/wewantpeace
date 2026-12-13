package expo.modules.wwpwidgets.widget

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BlurMaskFilter
import android.graphics.Canvas
import android.graphics.DashPathEffect
import android.graphics.Paint
import kotlin.math.max

/** 지구본 위젯 그림: GlobeRaster 로 지구를 그리고, 그 위에 나라별 핀을 꽂는다. */
object GlobeBitmap {
    private var dayCache: Pair<Int, EquirectTexture>? = null
    private var nightCache: Pair<Int, EquirectTexture>? = null

    private fun load(ctx: Context, name: String, sample: Int): EquirectTexture {
        val bmp = ctx.assets.open(name).use {
            BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = sample })
        } ?: error("asset $name")
        val px = IntArray(bmp.width * bmp.height)
        bmp.getPixels(px, 0, bmp.width, 0, 0, bmp.width, bmp.height)
        val t = EquirectTexture(bmp.width, bmp.height, px)
        bmp.recycle()
        return t
    }

    @Synchronized
    private fun textures(ctx: Context, size: Int): Pair<EquirectTexture, EquirectTexture> {
        // 작은 위젯은 텍스처를 절반 크기로 읽는다(메모리 1/4)
        val sample = if (size <= 420) 2 else 1
        val d = dayCache?.takeIf { it.first == sample }?.second ?: load(ctx, "wwp_globe_day.jpg", sample).also { dayCache = sample to it }
        val n = nightCache?.takeIf { it.first == sample }?.second ?: load(ctx, "wwp_globe_night.jpg", sample).also { nightCache = sample to it }
        return d to n
    }

    /** 가운데 위도·경도 (WidgetTheme 의 기울기 규칙) */
    fun center(data: GlobeData?, theme: WidgetTheme): DoubleArray {
        val f = data?.focus() ?: return doubleArrayOf(20.0, 30.0)
        return doubleArrayOf((f.lat * theme.tiltFollow).coerceIn(theme.tiltMin, theme.tiltMax), f.lon)
    }

    fun draw(ctx: Context, data: GlobeData?, sizePx: Int, now: Long = System.currentTimeMillis()): Bitmap {
        val size = sizePx.coerceIn(120, 900)
        val theme = WidgetTheme(ctx)
        val (day, night) = textures(ctx, size)
        val c = center(data, theme)
        val px = GlobeRaster.render(size, c[0], c[1], now, day, night, theme.globeLook)
        val bmp = Bitmap.createBitmap(px, size, size, Bitmap.Config.ARGB_8888).copy(Bitmap.Config.ARGB_8888, true)
        if (data != null) drawPins(Canvas(bmp), data, size, c, theme)
        return bmp
    }

    private fun drawPins(cv: Canvas, data: GlobeData, size: Int, c: DoubleArray, theme: WidgetTheme) {
        val r = GlobeRaster.radius(size, theme.globeLook)
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
        val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.FILL
            maskFilter = BlurMaskFilter(max(2f, (r * 0.04).toFloat()), BlurMaskFilter.Blur.NORMAL)
        }
        val headlineCode = data.headline?.countryCode
        // 낮은 단계부터 그려서 높은 단계가 위에 오게
        for (p in data.pins.sortedBy { it.level }) {
            val pt = GlobeRaster.project(p.lat, p.lon, c[0], c[1], size, theme.globeLook) ?: continue
            val x = pt[0].toFloat()
            val y = pt[1].toFloat()
            val face = (pt[2] * 3).coerceIn(0.25, 1.0).toFloat() // 가장자리로 갈수록 옅게
            val rad = max(theme.pinMinPx, (r * theme.pinRadius[p.level - 1]).toFloat())
            val col = theme.pinColor(p.dir, p.verified)
            val alpha = (255 * face).toInt()

            if (p.code == headlineCode) {
                glow.color = col
                glow.alpha = (110 * face).toInt()
                cv.drawCircle(x, y, rad * theme.headlineGlow, glow)
            }
            if (p.verified) {
                fill.color = col; fill.alpha = alpha
                cv.drawCircle(x, y, rad, fill)
                stroke.color = theme.pinOutline; stroke.alpha = alpha
                stroke.strokeWidth = max(1f, rad * 0.28f); stroke.pathEffect = null
                cv.drawCircle(x, y, rad, stroke)
            } else {
                stroke.color = col; stroke.alpha = (alpha * 0.85f).toInt()
                stroke.strokeWidth = max(1f, rad * 0.32f)
                stroke.pathEffect = DashPathEffect(theme.unverifiedDash.map { it * rad / 3f }.toFloatArray(), 0f)
                cv.drawCircle(x, y, rad * 0.9f, stroke)
            }
            if (p.followed) {
                stroke.color = theme.ink; stroke.alpha = (alpha * 0.7f).toInt()
                stroke.strokeWidth = max(1f, rad * 0.18f); stroke.pathEffect = null
                cv.drawCircle(x, y, rad * theme.followRingGap, stroke)
            }
        }
    }
}
