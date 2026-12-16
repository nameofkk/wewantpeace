package expo.modules.wwpwidgets.widget

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * 지구본 그리기를 JVM 에서 돌려 보고 PNG 로 남긴다 (build/globe-test-*.png).
 * 안드로이드 단위 테스트는 java.awt 없이 컴파일되므로, 컴퓨터 JVM 의 ImageIO 를 리플렉션으로 부른다.
 */
class GlobeRasterTest {
    private val assets = File("../../../widget-assets")
    private val i = Int::class.javaPrimitiveType!!
    private val ints = IntArray::class.java

    private fun tex(name: String): EquirectTexture {
        System.setProperty("java.awt.headless", "true")
        val img = Class.forName("javax.imageio.ImageIO").getMethod("read", File::class.java).invoke(null, File(assets, name))
        val c = img.javaClass
        val w = c.getMethod("getWidth").invoke(img) as Int
        val h = c.getMethod("getHeight").invoke(img) as Int
        val px = IntArray(w * h)
        c.getMethod("getRGB", i, i, i, i, ints, i, i).invoke(img, 0, 0, w, h, px, 0, w)
        return EquirectTexture(w, h, px)
    }

    private fun writePng(px: IntArray, size: Int, out: File) {
        val bi = Class.forName("java.awt.image.BufferedImage")
        val img = bi.getConstructor(i, i, i).newInstance(size, size, 2) // TYPE_INT_ARGB
        bi.getMethod("setRGB", i, i, i, i, ints, i, i).invoke(img, 0, 0, size, size, px, 0, size)
        out.parentFile?.mkdirs()
        Class.forName("javax.imageio.ImageIO")
            .getMethod("write", Class.forName("java.awt.image.RenderedImage"), String::class.java, File::class.java)
            .invoke(null, img, "png", out)
    }

    @Test
    fun rendersDiskWithHaloAndTransparentCorners() {
        val day = tex("wwp_globe_day.jpg")
        val night = tex("wwp_globe_night.jpg")
        val size = 400
        // 2026-12-13 09:00 UTC, 우크라이나 쪽을 가운데로
        val t = 1_797_152_400_000L
        val px = GlobeRaster.render(size, 49.0 * 0.7, 31.0, t, day, night)
        val center = px[(size / 2) * size + size / 2]
        assertEquals(255, (center ushr 24) and 0xff)
        assertEquals(0, (px[0] ushr 24) and 0xff)
        // 대기 테두리는 반투명
        val r = GlobeRaster.radius(size, GlobeLook()).toInt()
        val halo = px[(size / 2) * size + size / 2 + r + 3]
        val a = (halo ushr 24) and 0xff
        assertTrue("halo alpha $a", a in 1..254)

        writePng(px, size, File("build/globe-test-ua.png"))
    }

    @Test
    fun projectCenterAndBackside() {
        val p = GlobeRaster.project(30.0, 40.0, 30.0, 40.0, 300, GlobeLook())
        assertNotNull(p)
        assertEquals(150.0, p!![0], 0.01)
        assertEquals(150.0, p[1], 0.01)
        assertNull(GlobeRaster.project(-30.0, -140.0, 30.0, 40.0, 300, GlobeLook()))
    }

    @Test
    fun subsolarFollowsUtcClock() {
        // 12:00 UTC 면 해는 경도 0 근처, 12월이면 남반구(동지 무렵 -23°)
        val noon = 1_797_163_200_000L // 2026-12-13 12:00 UTC
        val s = GlobeRaster.subsolar(noon)
        assertEquals(0.0, s[1], 0.5)
        assertTrue(s[0] < -22.0)
    }
}
