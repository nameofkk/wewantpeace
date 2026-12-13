// 지구본 한 장을 픽셀로 그린다. 안드로이드 GlobeRaster.kt 와 같은 계산이다(한쪽을 고치면 다른 쪽도 고칠 것).
//
// /v2 캐빈 창문의 지구(frontend/public/v2/app.js 'earth' 셰이더)와 같은 방식:
// - 낮: 위성 사진(NASA Blue Marble)에 햇빛 방향 밝기
// - 밤: 도시 불빛(NASA Black Marble)
// - 낮밤 경계: 지금 시각(UTC)의 해 위치
// - 가장자리: 푸른 대기 테두리
// 위젯 확장은 메모리가 30MB 정도로 작아서 1024×512 텍스처를 쓰고, 그림도 최대 600px 로 그린다.
import CoreGraphics
import Foundation
import ImageIO

/** 지구본 모양 값. 디자인 세션은 WwpTheme.globeLook 에서 바꾼다. */
struct GlobeLook {
  /** 그림 칸 절반 대비 지구 반지름. 나머지는 대기 테두리 자리 */
  var globeScale = 0.86
  /** 대기 테두리 두께(지구 반지름 대비) */
  var haloWidth = 0.07
  var haloRGB: (Double, Double, Double) = (0.36, 0.62, 1.0)
  var haloAlpha = 0.55
  /** 낮 쪽: 바탕 밝기 + 햇빛 받는 정도 */
  var dayAmbient = 0.30
  var dayDiffuse = 0.85
  /** 밤 쪽 도시 불빛: 이 밝기 사이에서 켜진다 */
  var nightLo = 0.10
  var nightHi = 0.60
  var nightRGB: (Double, Double, Double) = (1.0, 0.76, 0.44)
  var nightGain = 1.3
  var nightFloorRGB: (Double, Double, Double) = (0.07, 0.085, 0.12)
  /** 낮밤 경계 부드러움 */
  var terminatorLo = -0.12
  var terminatorHi = 0.16
  /** 지구 가장자리 푸른 빛 */
  var rimRGB: (Double, Double, Double) = (0.3, 0.55, 1.0)
}

/** 위도·경도 격자 그림(가로 = 경도 -180…180, 세로 = 위도 90…-90). RGBA 8비트. */
final class EquirectTexture {
  let width: Int
  let height: Int
  let pixels: [UInt8]

  init(width: Int, height: Int, pixels: [UInt8]) {
    self.width = width
    self.height = height
    self.pixels = pixels
  }

  /** 번들의 그림 파일을 읽는다. maxWidth 보다 크면 줄여서 읽는다. */
  convenience init?(resource: String, ext: String, maxWidth: Int = 1024, bundle: Bundle = .main) {
    // 그림은 확장 번들 맨 위나 assets/ 폴더 안에 들어간다(Xcode 설정에 따라 다름)
    guard let url = bundle.url(forResource: resource, withExtension: ext)
      ?? bundle.url(forResource: resource, withExtension: ext, subdirectory: "assets"),
          let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    let opts: [CFString: Any] = [
      kCGImageSourceCreateThumbnailFromImageAlways: true,
      kCGImageSourceThumbnailMaxPixelSize: maxWidth,
      kCGImageSourceShouldCacheImmediately: true,
    ]
    guard let img = CGImageSourceCreateThumbnailAtIndex(src, 0, opts as CFDictionary) else { return nil }
    let w = img.width
    let h = img.height
    var px = [UInt8](repeating: 0, count: w * h * 4)
    let ok: Bool = px.withUnsafeMutableBytes { buf in
      guard let ctx = CGContext(
        data: buf.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue
      ) else { return false }
      ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
      return true
    }
    guard ok else { return nil }
    self.init(width: w, height: h, pixels: px)
  }
}

enum GlobeRenderer {
  private static let rad = Double.pi / 180

  /** 해가 머리 위에 있는 지점(위도, 경도). 균시차는 무시(±4° 이내). */
  static func subsolar(_ date: Date) -> (lat: Double, lon: Double) {
    var cal = Calendar(identifier: .gregorian)
    cal.timeZone = TimeZone(identifier: "UTC")!
    let day = Double(cal.ordinality(of: .day, in: .year, for: date) ?? 1)
    let decl = -23.44 * cos(2 * Double.pi / 365.0 * (day + 10))
    let secs = date.timeIntervalSince1970.truncatingRemainder(dividingBy: 86400)
    let hours = (secs < 0 ? secs + 86400 : secs) / 3600
    var lon = -15.0 * (hours - 12.0)
    if lon < -180 { lon += 360 }
    return (decl, lon)
  }

  /** 지구 반지름(픽셀) */
  static func radius(size: Int, look: GlobeLook) -> Double { Double(size) / 2 * look.globeScale }

  /** 위도·경도 → 그림 위 좌표(위가 y=0). 뒤쪽 반구면 nil. facing 은 앞면 정도 0~1 */
  static func project(lat: Double, lon: Double, centerLat: Double, centerLon: Double, size: Int, look: GlobeLook) -> (x: Double, y: Double, facing: Double)? {
    let p = lat * rad
    let dl = (lon - centerLon) * rad
    let p0 = centerLat * rad
    let c = sin(p0) * sin(p) + cos(p0) * cos(p) * cos(dl)
    if c <= 0 { return nil }
    let x = cos(p) * sin(dl)
    let y = cos(p0) * sin(p) - sin(p0) * cos(p) * cos(dl)
    let r = radius(size: size, look: look)
    return (Double(size) / 2 + x * r, Double(size) / 2 - y * r, c)
  }

  /** size×size 그림. 지구 밖은 투명(대기 테두리만 반투명). 알파는 미리 곱한(premultiplied) 값. */
  static func render(size: Int, centerLat: Double, centerLon: Double, date: Date, day: EquirectTexture, night: EquirectTexture?, look: GlobeLook = GlobeLook()) -> CGImage? {
    var out = [UInt8](repeating: 0, count: size * size * 4)
    let r = radius(size: size, look: look)
    let p0 = centerLat * rad
    let l0 = centerLon * rad
    let sp0 = sin(p0)
    let cp0 = cos(p0)
    let sun = subsolar(date)
    let sl = sun.lat * rad
    let so = sun.lon * rad
    let sx = cos(sl) * cos(so)
    let sy = cos(sl) * sin(so)
    let sz = sin(sl)
    let haloOuter = 1 + look.haloWidth
    let half = Double(size) / 2
    let nightC = [look.nightRGB.0, look.nightRGB.1, look.nightRGB.2]
    let floorC = [look.nightFloorRGB.0, look.nightFloorRGB.1, look.nightFloorRGB.2]
    let rimC = [look.rimRGB.0, look.rimRGB.1, look.rimRGB.2]

    out.withUnsafeMutableBufferPointer { o in
      for py in 0..<size {
        let y = (half - Double(py) - 0.5) / r
        for px in 0..<size {
          let x = (Double(px) + 0.5 - half) / r
          let r2 = x * x + y * y
          let i = (py * size + px) * 4
          if r2 > 1 {
            let rr = r2.squareRoot()
            if rr < haloOuter {
              let f = 1 - (rr - 1) / look.haloWidth
              let a = f * f * look.haloAlpha
              o[i] = byte(look.haloRGB.0 * a)
              o[i + 1] = byte(look.haloRGB.1 * a)
              o[i + 2] = byte(look.haloRGB.2 * a)
              o[i + 3] = byte(a)
            }
            continue
          }
          let z = (1 - r2).squareRoot()
          let lat = asin(min(1, max(-1, z * sp0 + y * cp0)))
          let lon = l0 + atan2(x, z * cp0 - y * sp0)
          var u = (lon / (2 * Double.pi) + 0.5).truncatingRemainder(dividingBy: 1)
          if u < 0 { u += 1 }
          let v = min(1, max(0, 0.5 - lat / Double.pi))

          let s3 = bilinear(day, u, v)
          let d3 = [s3.0, s3.1, s3.2]
          let nl = night.map { Double(nearestRed($0, u, v)) / 255 } ?? 0

          let cl = cos(lat)
          let d = cl * cos(lon) * sx + cl * sin(lon) * sy + sin(lat) * sz
          let k = smooth(look.terminatorLo, look.terminatorHi, d)
          let lit = look.dayAmbient + look.dayDiffuse * max(d, 0)
          let li = smooth(look.nightLo, look.nightHi, nl)
          let fr = pow(1 - z, 2.6)
          let rim = 0.04 + 0.6 * smooth(-0.25, 0.6, d)
          for ch in 0..<3 {
            let dt = d3[ch]
            let dc = dt * lit
            let nc = nightC[ch] * li * look.nightGain + dt * floorC[ch]
            o[i + ch] = byte(nc * (1 - k) + dc * k + rimC[ch] * fr * rim)
          }
          o[i + 3] = 255
        }
      }
    }

    guard let provider = CGDataProvider(data: Data(out) as CFData) else { return nil }
    return CGImage(
      width: size, height: size, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: size * 4,
      space: CGColorSpaceCreateDeviceRGB(),
      bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.premultipliedLast.rawValue),
      provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent
    )
  }

  @inline(__always) private static func byte(_ v: Double) -> UInt8 { UInt8(min(1, max(0, v)) * 255 + 0.5) }

  @inline(__always) private static func smooth(_ a: Double, _ b: Double, _ x: Double) -> Double {
    let t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)
  }

  @inline(__always) private static func nearestRed(_ t: EquirectTexture, _ u: Double, _ v: Double) -> UInt8 {
    let x = min(t.width - 1, Int(u * Double(t.width)))
    let y = min(t.height - 1, Int(v * Double(t.height)))
    return t.pixels[(y * t.width + x) * 4]
  }

  @inline(__always) private static func bilinear(_ t: EquirectTexture, _ u: Double, _ v: Double) -> (Double, Double, Double) {
    let fx = u * Double(t.width) - 0.5
    let fy = min(Double(t.height - 1), max(0, v * Double(t.height) - 0.5))
    let fl = fx.rounded(.down)
    var x0 = Int(fl) % t.width
    if x0 < 0 { x0 += t.width }
    let x1 = (x0 + 1) % t.width
    let y0 = min(t.height - 1, max(0, Int(fy)))
    let y1 = min(t.height - 1, y0 + 1)
    let ax = fx - fl
    let ay = fy - Double(y0)
    return t.pixels.withUnsafeBufferPointer { p -> (Double, Double, Double) in
      let w = t.width
      func ch(_ c: Int) -> Double {
        let c00 = Double(p[(y0 * w + x0) * 4 + c])
        let c10 = Double(p[(y0 * w + x1) * 4 + c])
        let c01 = Double(p[(y1 * w + x0) * 4 + c])
        let c11 = Double(p[(y1 * w + x1) * 4 + c])
        let top = c00 + (c10 - c00) * ax
        let bot = c01 + (c11 - c01) * ax
        return (top + (bot - top) * ay) / 255
      }
      return (ch(0), ch(1), ch(2))
    }
  }
}
