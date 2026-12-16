// 서버 응답 모양 (backend/app/routers/widget.py). 안드로이드 WidgetData.kt 와 같다.
// - /widget/snapshot : 정보형(소식) 위젯
// - /widget/globe    : 지구본 위젯
// 0~100 점수는 오지 않는다. level 은 심각도 4단계(1 관심 · 2 주의 · 3 경계 · 4 심각).
import Foundation

struct WItem: Codable, Hashable {
  var id: String
  var countryCode: String
  var title: String
  var topic: String?
  var sources: Int
  var verified: Bool
  var level: Int
  var lastEventAt: String?
  var url: String

  init(from d: Decoder) throws {
    let c = try d.container(keyedBy: CodingKeys.self)
    id = try c.decode(String.self, forKey: .id)
    countryCode = (try? c.decode(String.self, forKey: .countryCode)) ?? ""
    title = (try? c.decode(String.self, forKey: .title)) ?? ""
    topic = try? c.decodeIfPresent(String.self, forKey: .topic)
    sources = max(1, (try? c.decode(Int.self, forKey: .sources)) ?? 1)
    verified = (try? c.decode(Bool.self, forKey: .verified)) ?? false
    level = min(4, max(1, (try? c.decode(Int.self, forKey: .level)) ?? 1))
    lastEventAt = try? c.decodeIfPresent(String.self, forKey: .lastEventAt)
    url = (try? c.decode(String.self, forKey: .url)) ?? ""
  }

  var eventDate: Date? { WDate.parse(lastEventAt) }

  /** 앱 안에서 열 경로 (/issues/…) */
  var path: String {
    if let r = url.range(of: "wewantpeace.live") {
      let p = String(url[r.upperBound...])
      if p.hasPrefix("/") && !p.hasPrefix("//") { return p }
    }
    return "/issues/\(id)"
  }
}

struct WCountryRow: Codable, Hashable {
  var code: String
  var verified24h: Int
  var lastChangeAt: String?
  var latest: WItem?

  init(from d: Decoder) throws {
    let c = try d.container(keyedBy: CodingKeys.self)
    code = try c.decode(String.self, forKey: .code)
    verified24h = (try? c.decode(Int.self, forKey: .verified24h)) ?? 0
    lastChangeAt = try? c.decodeIfPresent(String.self, forKey: .lastChangeAt)
    latest = try? c.decodeIfPresent(WItem.self, forKey: .latest)
  }
}

struct WSnapshot: Codable, Hashable {
  var generatedAt: String?
  var updatedAt: String?
  var countries: [WCountryRow]
  var top: [WItem]

  init(from d: Decoder) throws {
    let c = try d.container(keyedBy: CodingKeys.self)
    generatedAt = try? c.decodeIfPresent(String.self, forKey: .generatedAt)
    updatedAt = try? c.decodeIfPresent(String.self, forKey: .updatedAt)
    countries = (try? c.decode([WCountryRow].self, forKey: .countries)) ?? []
    top = (try? c.decode([WItem].self, forKey: .top)) ?? []
  }

  var followsCountries: Bool { !countries.isEmpty }

  /** 보여 줄 줄: 팔로우 나라가 있으면 그 나라들, 없으면 전 세계 확인된 변화 */
  var rows: [(code: String, item: WItem?)] {
    followsCountries ? countries.map { ($0.code, $0.latest) } : top.map { ($0.countryCode, $0) }
  }
}

struct WPin: Codable, Hashable {
  var code: String
  var anchor: [Double]
  var level: Int
  var verified: Bool
  var sources: Int
  var changes24h: Int
  var lastChangeAt: String?
  var followed: Bool
  /** worse | ease | flat : 핀 색은 이 값으로만 정한다(빨강·초록은 변화 방향에만) */
  var dir: String
  var latest: WItem?

  init(from d: Decoder) throws {
    let c = try d.container(keyedBy: CodingKeys.self)
    code = try c.decode(String.self, forKey: .code)
    anchor = try c.decode([Double].self, forKey: .anchor)
    level = min(4, max(1, (try? c.decode(Int.self, forKey: .level)) ?? 1))
    verified = (try? c.decode(Bool.self, forKey: .verified)) ?? false
    sources = (try? c.decode(Int.self, forKey: .sources)) ?? 1
    changes24h = (try? c.decode(Int.self, forKey: .changes24h)) ?? 0
    lastChangeAt = try? c.decodeIfPresent(String.self, forKey: .lastChangeAt)
    followed = (try? c.decode(Bool.self, forKey: .followed)) ?? false
    dir = (try? c.decode(String.self, forKey: .dir)) ?? "flat"
    latest = try? c.decodeIfPresent(WItem.self, forKey: .latest)
  }

  var lat: Double { anchor.count == 2 ? anchor[0] : 0 }
  var lon: Double { anchor.count == 2 ? anchor[1] : 0 }
}

struct WGlobe: Codable, Hashable {
  var generatedAt: String?
  var updatedAt: String?
  var pins: [WPin]
  var headline: WItem?

  init(from d: Decoder) throws {
    let c = try d.container(keyedBy: CodingKeys.self)
    generatedAt = try? c.decodeIfPresent(String.self, forKey: .generatedAt)
    updatedAt = try? c.decodeIfPresent(String.self, forKey: .updatedAt)
    pins = ((try? c.decode([WPin].self, forKey: .pins)) ?? []).filter { $0.anchor.count == 2 }
    headline = try? c.decodeIfPresent(WItem.self, forKey: .headline)
  }

  /** 지구본 가운데에 둘 나라: 대표 소식 > 팔로우 나라 중 최근 > 가장 최근 */
  var focus: WPin? {
    pins.first { $0.code == headline?.countryCode } ?? pins.first { $0.followed } ?? pins.first
  }
}

enum WDate {
  private static let plain = ISO8601DateFormatter()

  /** "2026-12-12T20:31:12Z" 또는 "2026-12-12T20:31:12.362900Z". 소수점 아래 초는 버린다(자릿수가 6이라 표준 파서가 못 읽을 때가 있다). */
  static func parse(_ s: String?) -> Date? {
    guard let s, !s.isEmpty else { return nil }
    let trimmed = s.replacingOccurrences(of: #"\.[0-9]+"#, with: "", options: .regularExpression)
    return plain.date(from: trimmed)
  }
}

enum WJSON {
  static func decoder() -> JSONDecoder {
    let d = JSONDecoder()
    d.keyDecodingStrategy = .convertFromSnakeCase
    return d
  }
}
