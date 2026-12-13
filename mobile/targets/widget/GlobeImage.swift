// 지구본 위젯 그림: GlobeRenderer 로 지구를 그리고, 그 위에 나라별 핀을 꽂는다. 안드로이드 GlobeBitmap.kt 와 같다.
import CoreGraphics
import Foundation

enum GlobeImage {
  // 위젯 확장 안에서 한 번 읽은 텍스처는 다시 쓴다
  private static var day: EquirectTexture?
  private static var night: EquirectTexture?
  private static let lock = NSLock()

  private static func textures() -> (EquirectTexture, EquirectTexture?)? {
    lock.lock()
    defer { lock.unlock() }
    if day == nil { day = EquirectTexture(resource: "wwp_globe_day_1k", ext: "jpg") }
    if night == nil { night = EquirectTexture(resource: "wwp_globe_night_1k", ext: "jpg") }
    guard let d = day else { return nil }
    return (d, night)
  }

  /** 가운데 위도·경도 (WwpTheme 의 기울기 규칙) */
  static func center(_ data: WGlobe?) -> (lat: Double, lon: Double) {
    guard let f = data?.focus else { return (20, 30) }
    return (min(WwpTheme.tiltMax, max(WwpTheme.tiltMin, f.lat * WwpTheme.tiltFollow)), f.lon)
  }

  /** sizePx×sizePx 그림. 위젯 메모리 한도 때문에 600px 를 넘기지 않는다. */
  static func draw(_ data: WGlobe?, sizePx: Int, date: Date = Date()) -> CGImage? {
    let size = min(600, max(120, sizePx))
    guard let (day, night) = textures() else { return nil }
    let c = center(data)
    let look = WwpTheme.globeLook
    guard let globe = GlobeRenderer.render(size: size, centerLat: c.lat, centerLon: c.lon, date: date, day: day, night: night, look: look) else { return nil }
    guard let data, !data.pins.isEmpty,
          let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0,
                              space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)
    else { return globe }
    ctx.draw(globe, in: CGRect(x: 0, y: 0, width: size, height: size))
    // CoreGraphics 는 아래가 y=0 이라 위아래를 뒤집어서 GlobeRenderer.project 좌표(위가 0)에 맞춘다
    ctx.translateBy(x: 0, y: CGFloat(size))
    ctx.scaleBy(x: 1, y: -1)
    drawPins(ctx, data: data, size: size, center: c, look: look)
    return ctx.makeImage() ?? globe
  }

  private static func drawPins(_ ctx: CGContext, data: WGlobe, size: Int, center c: (lat: Double, lon: Double), look: GlobeLook) {
    let r = CGFloat(GlobeRenderer.radius(size: size, look: look))
    let headline = data.headline?.countryCode
    // 낮은 단계부터 그려서 높은 단계가 위에 오게
    for p in data.pins.sorted(by: { $0.level < $1.level }) {
      guard let pt = GlobeRenderer.project(lat: p.lat, lon: p.lon, centerLat: c.lat, centerLon: c.lon, size: size, look: look) else { continue }
      let x = CGFloat(pt.x)
      let y = CGFloat(pt.y)
      let face = CGFloat(min(1, max(0.25, pt.facing * 3))) // 가장자리로 갈수록 옅게
      let rad = max(WwpTheme.pinMinPx, r * WwpTheme.pinRadius[p.level - 1])
      let col = WwpTheme.pinColor(dir: p.dir, verified: p.verified)
      let circle = { (rr: CGFloat) in CGRect(x: x - rr, y: y - rr, width: rr * 2, height: rr * 2) }

      if p.code == headline {
        ctx.saveGState()
        ctx.setShadow(offset: .zero, blur: max(2, r * 0.04) * 2, color: col.copy(alpha: 0.6 * face))
        ctx.setFillColor(col.copy(alpha: 0.35 * face) ?? col)
        ctx.fillEllipse(in: circle(rad * WwpTheme.headlineGlow * 0.6))
        ctx.restoreGState()
      }
      if p.verified {
        ctx.setFillColor(col.copy(alpha: face) ?? col)
        ctx.fillEllipse(in: circle(rad))
        ctx.setStrokeColor(WwpTheme.bgCG.copy(alpha: face) ?? WwpTheme.bgCG)
        ctx.setLineWidth(max(1, rad * 0.28))
        ctx.setLineDash(phase: 0, lengths: [])
        ctx.strokeEllipse(in: circle(rad))
      } else {
        ctx.setStrokeColor(col.copy(alpha: face * 0.85) ?? col)
        ctx.setLineWidth(max(1, rad * 0.32))
        ctx.setLineDash(phase: 0, lengths: WwpTheme.unverifiedDash.map { $0 * rad / 3 })
        ctx.strokeEllipse(in: circle(rad * 0.9))
      }
      if p.followed {
        ctx.setStrokeColor(WwpTheme.inkCG.copy(alpha: face * 0.7) ?? WwpTheme.inkCG)
        ctx.setLineWidth(max(1, rad * 0.18))
        ctx.setLineDash(phase: 0, lengths: [])
        ctx.strokeEllipse(in: circle(rad * WwpTheme.followRingGap))
      }
    }
  }
}
