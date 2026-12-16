// 위젯이 쓰는 설정과 마지막 응답. 안드로이드 WidgetStore.kt 와 같은 역할.
// - 팔로우 나라·언어: 앱(웹 화면)이 WIDGET_SYNC 로 넘겨준 값을 앱 모듈(WwpWidgetsModule.swift)이 App Group 에 저장한다.
// - 마지막 응답: 네트워크가 끊겨도 위젯이 빈 화면이 되지 않게 보관.
import Foundation

enum WidgetStore {
  /** app.json 의 ios.entitlements 와 같은 App Group. 앱 모듈의 키 이름과 맞춰야 한다.
   *  Mac 위젯(desktop-mac)은 팀 ID 가 붙은 그룹을 쓰므로 Info.plist 의 WWPAppGroup 에서 읽는다. */
  static let appGroup: String = {
    #if os(macOS)
    return (Bundle.main.object(forInfoDictionaryKey: "WWPAppGroup") as? String) ?? "group.com.wewantpeace.app"
    #else
    return "group.com.wewantpeace.app"
    #endif
  }()
  static let apiBase = "https://api.wewantpeace.live"

  enum Key {
    static let countries = "wwp.countries" // "UA,KR"
    static let lang = "wwp.lang" // "ko" | "en"
    static let snapshot = "wwp.snapshot" // 마지막 /widget/snapshot 응답(JSON)
    static let globe = "wwp.globe" // 마지막 /widget/globe 응답(JSON)
    static let fetchedAt = "wwp.fetchedAt"
  }

  static var defaults: UserDefaults { UserDefaults(suiteName: appGroup) ?? .standard }

  static var countries: [String] {
    (defaults.string(forKey: Key.countries) ?? "").split(separator: ",").map(String.init).filter { $0.count == 2 }
  }

  /** 앱에서 고른 언어, 없으면 기기 언어 */
  static var lang: String {
    if let l = defaults.string(forKey: Key.lang), l == "ko" || l == "en" { return l }
    return (Locale.preferredLanguages.first ?? "en").hasPrefix("ko") ? "ko" : "en"
  }

  static func cachedSnapshot() -> WSnapshot? {
    guard let d = defaults.data(forKey: Key.snapshot) else { return nil }
    return try? WJSON.decoder().decode(WSnapshot.self, from: d)
  }

  static func cachedGlobe() -> WGlobe? {
    guard let d = defaults.data(forKey: Key.globe) else { return nil }
    return try? WJSON.decoder().decode(WGlobe.self, from: d)
  }

  private static func url(_ path: String) -> URL? {
    var c = URLComponents(string: apiBase + path)
    var q = [URLQueryItem(name: "lang", value: lang)]
    if !countries.isEmpty { q.append(URLQueryItem(name: "countries", value: countries.joined(separator: ","))) }
    c?.queryItems = q
    return c?.url
  }

  private static func get(_ path: String) async -> Data? {
    guard let u = url(path) else { return nil }
    var req = URLRequest(url: u, timeoutInterval: 15)
    req.setValue("application/json", forHTTPHeaderField: "Accept")
    guard let (data, res) = try? await URLSession.shared.data(for: req),
          (res as? HTTPURLResponse)?.statusCode == 200 else { return nil }
    return data
  }

  /** 지구본 응답을 새로 받아 저장한다. 실패하면 저장해 둔 것을 돌려준다. */
  static func refreshGlobe() async -> WGlobe? {
    if let d = await get("/widget/globe"), let g = try? WJSON.decoder().decode(WGlobe.self, from: d) {
      defaults.set(d, forKey: Key.globe)
      defaults.set(Date().timeIntervalSince1970, forKey: Key.fetchedAt)
      return g
    }
    return cachedGlobe()
  }

  /** 소식 응답을 새로 받아 저장한다. 실패하면 저장해 둔 것을 돌려준다. */
  static func refreshSnapshot() async -> WSnapshot? {
    if let d = await get("/widget/snapshot"), let s = try? WJSON.decoder().decode(WSnapshot.self, from: d) {
      defaults.set(d, forKey: Key.snapshot)
      defaults.set(Date().timeIntervalSince1970, forKey: Key.fetchedAt)
      return s
    }
    return cachedSnapshot()
  }

  /** 앱을 열고 그 경로로 이동하는 주소. 앱의 App.tsx 가 wewantpeace://open?path= 를 처리한다. */
  static func deepLink(_ path: String?) -> URL {
    let p = (path ?? "/").hasPrefix("/") && !(path ?? "").hasPrefix("//") ? (path ?? "/") : "/"
    var c = URLComponents()
    c.scheme = "wewantpeace"
    c.host = "open"
    c.queryItems = [URLQueryItem(name: "path", value: p)]
    return c.url ?? URL(string: "wewantpeace://open")!
  }

  /** 기사 주소(https://www.wewantpeace.live/issues/…) → 앱 안 경로 */
  static func path(fromIssueURL url: String) -> String {
    guard let u = URL(string: url), u.host == "www.wewantpeace.live", u.path.hasPrefix("/issues/") else { return "/" }
    return u.path
  }
}
