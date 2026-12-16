// 위젯 디자인 값 한곳 모음. 디자인 세션은 이 파일과 각 위젯의 View 만 바꾸면 된다.
// 이름과 값은 docs/DESIGN_GUIDE.md 2장, 안드로이드 WidgetTheme.kt / wwp_widget_theme.xml 과 같다.
// 규칙: 빨강·초록은 변화 방향에만, 0~100 점수 금지, 12pt 미만 글자 금지.
import CoreGraphics
import SwiftUI

enum WwpTheme {
  static let bg = Color(red: 4 / 255, green: 7 / 255, blue: 12 / 255)
  static let ink = Color(red: 233 / 255, green: 238 / 255, blue: 245 / 255)
  static let dim = ink.opacity(0.68)
  static let line = ink.opacity(0.14)
  static let line2 = ink.opacity(0.26)
  static let worse = Color(red: 1, green: 107 / 255, blue: 87 / 255)
  static let ease = Color(red: 95 / 255, green: 211 / 255, blue: 154 / 255)

  // 글꼴: 지금은 시스템 글꼴. Inter·Newsreader 를 넣으려면 assets/ 에 글꼴 파일을 넣고 Info.plist 의 UIAppFonts 에 적는다.
  static let titleFont = Font.system(size: 15, weight: .semibold)
  static let bodyFont = Font.system(size: 14)
  static let metaFont = Font.system(size: 12)
  static let numFont = Font.system(size: 12, design: .monospaced)

  static let pad: CGFloat = 12
  static let radius: CGFloat = 20

  /** 지구본 픽셀 그리기 값 (안드로이드 GlobeLook 과 같은 기본값) */
  static let globeLook = GlobeLook()

  /** 핀 반지름(지구 반지름 대비): 단계 1~4 */
  static let pinRadius: [CGFloat] = [0.018, 0.022, 0.027, 0.033]
  static let pinMinPx: CGFloat = 3
  /** 확인 안 된(매체 3곳 미만) 소식: 점선 고리 */
  static let unverifiedDash: [CGFloat] = [3, 2.5]
  /** 팔로우한 나라: 바깥 고리 */
  static let followRingGap: CGFloat = 1.9
  /** 대표 소식: 은은한 빛 */
  static let headlineGlow: CGFloat = 3.2

  /** 지구본 기울기: 가운데 나라 위도를 이만큼만 따라간다(극지방으로 너무 눕지 않게) */
  static let tiltFollow = 0.7
  static let tiltMin = -30.0
  static let tiltMax = 45.0

  static let inkCG = CGColor(red: 233 / 255, green: 238 / 255, blue: 245 / 255, alpha: 1)
  static let bgCG = CGColor(red: 4 / 255, green: 7 / 255, blue: 12 / 255, alpha: 1)
  static let worseCG = CGColor(red: 1, green: 107 / 255, blue: 87 / 255, alpha: 1)
  static let easeCG = CGColor(red: 95 / 255, green: 211 / 255, blue: 154 / 255, alpha: 1)

  static func pinColor(dir: String, verified: Bool) -> CGColor {
    guard verified else { return inkCG }
    switch dir {
    case "worse": return worseCG
    case "ease": return easeCG
    default: return inkCG
    }
  }
}

/** 위젯 글자(한국어·영어). 안드로이드 wwp_widget_strings.xml 과 같은 문구. */
struct WText {
  let lang: String
  var ko: Bool { lang == "ko" }

  func level(_ l: Int) -> String {
    let i = min(4, max(1, l)) - 1
    return ko ? ["관심", "주의", "경계", "심각"][i] : ["Watch", "Serious", "Severe", "Critical"][i]
  }

  func sources(_ item: WItem) -> String {
    if item.verified { return ko ? "매체 \(item.sources)곳 확인" : "Verified by \(item.sources) outlets" }
    return ko ? "확인 전, 지금까지 매체 \(item.sources)곳" : "Unconfirmed, \(item.sources) outlets so far"
  }

  func country(_ code: String) -> String {
    Locale(identifier: ko ? "ko" : "en").localizedString(forRegionCode: code) ?? code
  }

  func ago(_ date: Date?, now: Date = Date()) -> String {
    guard let date else { return "" }
    let m = max(0, Int(now.timeIntervalSince(date) / 60))
    if m < 1 { return ko ? "방금" : "just now" }
    if m < 60 { return ko ? "\(m)분 전" : "\(m) min ago" }
    if m < 1440 { return ko ? "\(m / 60)시간 전" : "\(m / 60) h ago" }
    return ko ? "\(m / 1440)일 전" : "\(m / 1440) d ago"
  }

  func updated(_ iso: String?) -> String {
    guard let d = WDate.parse(iso) else { return "" }
    let f = DateFormatter()
    f.timeZone = TimeZone(identifier: "UTC")
    f.dateFormat = "HH:mm"
    return "\(f.string(from: d)) UTC"
  }

  var waiting: String { ko ? "첫 소식을 받아 오는 중" : "Waiting for the first update" }
  var noChanges: String { ko ? "지난 48시간 동안 확인된 변화가 없어요" : "No verified changes in the last 48 hours" }
  var countryQuiet: String { ko ? "지난 48시간 동안 확인된 변화 없음" : "No verified change in the last 48 hours" }
  var followed: String { ko ? "팔로우한 나라" : "Countries you follow" }
  var world: String { ko ? "확인된 변화" : "Verified changes" }
  func globeCount(_ n: Int) -> String { ko ? "확인된 변화가 있는 나라 \(n)곳" : "\(n) countries with verified changes" }
  var appName: String { "WeWantPeace" }
  var globeName: String { ko ? "지구본" : "Globe" }
  var globeDesc: String { ko ? "지난 48시간 동안 변화가 있었던 나라를 지금의 지구 위에" : "Countries with changes in the last 48 hours, on today's Earth" }
  var briefName: String { ko ? "소식" : "Brief" }
  var briefDesc: String { ko ? "팔로우한 나라의 가장 최근 확인된 변화" : "The latest verified change in the countries you follow" }
  var alertName: String { ko ? "새로 확인된 소식" : "Newly verified story" }
}
