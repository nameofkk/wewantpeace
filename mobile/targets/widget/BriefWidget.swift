// 소식(정보형) 위젯: 팔로우한 나라의 가장 최근 확인된 변화. 팔로우가 없으면 전 세계 확인된 변화.
// 홈 화면(작게·중간·크게)과 잠금 화면(동그라미·네모·한 줄)을 모두 지원한다.
import SwiftUI
import WidgetKit

struct BriefEntry: TimelineEntry {
  let date: Date
  let data: WSnapshot?
  let lang: String
}

struct BriefProvider: TimelineProvider {
  func placeholder(in context: Context) -> BriefEntry { BriefEntry(date: Date(), data: nil, lang: WidgetStore.lang) }

  func getSnapshot(in context: Context, completion: @escaping (BriefEntry) -> Void) {
    completion(BriefEntry(date: Date(), data: WidgetStore.cachedSnapshot(), lang: WidgetStore.lang))
  }

  func getTimeline(in context: Context, completion: @escaping (Timeline<BriefEntry>) -> Void) {
    Task {
      let data = await WidgetStore.refreshSnapshot()
      let now = Date()
      completion(Timeline(entries: [BriefEntry(date: now, data: data, lang: WidgetStore.lang)], policy: .after(now.addingTimeInterval(30 * 60))))
    }
  }
}

struct BriefWidgetView: View {
  @Environment(\.widgetFamily) var family
  let entry: BriefEntry
  var t: WText { WText(lang: entry.lang) }
  var rows: [(code: String, item: WItem?)] { entry.data?.rows ?? [] }
  var first: (code: String, item: WItem?)? { rows.first { $0.item != nil } ?? rows.first }

  var body: some View {
    content
      .widgetURL(WidgetStore.deepLink(first?.item?.path))
      .containerBackground(for: .widget) { WwpTheme.bg }
  }

  @ViewBuilder private var content: some View {
    switch family {
    case .systemMedium: list(max: 2)
    case .systemLarge: list(max: 5)
    #if os(iOS)
    case .accessoryRectangular: rectangular
    case .accessoryCircular: circular
    case .accessoryInline: inline
    #endif
    default: small
    }
  }

  // 홈 화면 작게: 소식 하나
  private var small: some View {
    VStack(alignment: .leading, spacing: 4) {
      if let row = first, let item = row.item {
        Text("\(t.country(item.countryCode)) · \(t.level(item.level))").font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim).lineLimit(1)
        Text(item.title).font(WwpTheme.titleFont).foregroundStyle(WwpTheme.ink).lineLimit(4)
        Spacer(minLength: 0)
        Text(t.ago(item.eventDate, now: entry.date)).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
      } else if let row = first {
        Text(t.country(row.code)).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
        Text(t.countryQuiet).font(WwpTheme.bodyFont).foregroundStyle(WwpTheme.ink)
        Spacer(minLength: 0)
      } else {
        Text(t.appName).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
        Text(entry.data == nil ? t.waiting : t.noChanges).font(WwpTheme.bodyFont).foregroundStyle(WwpTheme.ink)
        Spacer(minLength: 0)
      }
    }
    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
  }

  // 홈 화면 중간·크게: 나라별 줄. 줄마다 누르면 그 기사로
  private func list(max: Int) -> some View {
    VStack(alignment: .leading, spacing: 8) {
      HStack {
        Text(entry.data?.followsCountries == true ? t.followed : t.world).font(WwpTheme.metaFont.weight(.semibold)).foregroundStyle(WwpTheme.ink)
        Spacer()
        Text(t.updated(entry.data?.generatedAt)).font(WwpTheme.numFont).foregroundStyle(WwpTheme.dim)
      }
      if rows.isEmpty {
        Text(entry.data == nil ? t.waiting : t.noChanges).font(WwpTheme.bodyFont).foregroundStyle(WwpTheme.dim)
      }
      ForEach(Array(rows.prefix(max).enumerated()), id: \.offset) { _, row in
        Link(destination: WidgetStore.deepLink(row.item?.path)) {
          VStack(alignment: .leading, spacing: 2) {
            HStack {
              Text(row.item.map { "\(t.country(row.code)) · \(t.level($0.level))" } ?? t.country(row.code))
                .font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim).lineLimit(1)
              Spacer()
              Text(t.ago(row.item?.eventDate, now: entry.date)).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
            }
            Text(row.item?.title ?? t.countryQuiet).font(WwpTheme.bodyFont).foregroundStyle(WwpTheme.ink).lineLimit(max > 2 ? 2 : 1)
            if max > 2, let item = row.item {
              Text(t.sources(item)).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
            }
          }
        }
      }
      Spacer(minLength: 0)
    }
  }

  #if os(iOS)
  // 잠금 화면 네모: 나라·단계 + 제목 두 줄
  private var rectangular: some View {
    VStack(alignment: .leading, spacing: 1) {
      if let item = first?.item {
        Text("\(t.country(item.countryCode)) · \(t.level(item.level))").font(.caption2.weight(.semibold)).lineLimit(1)
        Text(item.title).font(.caption).lineLimit(2)
      } else {
        Text(t.appName).font(.caption2.weight(.semibold))
        Text(entry.data == nil ? t.waiting : t.noChanges).font(.caption).lineLimit(2)
      }
    }
    .frame(maxWidth: .infinity, alignment: .leading)
    .widgetAccentable()
  }

  // 잠금 화면 동그라미: 나라 코드와 단계 이름(점수 막대는 쓰지 않는다)
  private var circular: some View {
    ZStack {
      AccessoryWidgetBackground()
      VStack(spacing: 0) {
        Text(first?.item?.countryCode ?? "·").font(.system(size: 16, weight: .semibold, design: .rounded))
        Text(first?.item.map { t.level($0.level) } ?? "").font(.system(size: 10)).lineLimit(1).minimumScaleFactor(0.7)
      }
    }
    .widgetAccentable()
  }

  // 잠금 화면 한 줄(시계 위)
  private var inline: some View {
    if let item = first?.item {
      return Text("\(t.country(item.countryCode)) · \(t.level(item.level)) · \(item.title)")
    }
    return Text(t.appName)
  }
  #endif
}

struct BriefWidget: Widget {
  var body: some WidgetConfiguration {
    let t = WText(lang: WidgetStore.lang)
    return StaticConfiguration(kind: "WwpBriefWidget", provider: BriefProvider()) { entry in
      BriefWidgetView(entry: entry)
    }
    .configurationDisplayName(t.briefName)
    .description(t.briefDesc)
    .supportedFamilies(Self.families)
  }

  static var families: [WidgetFamily] {
    #if os(iOS)
    return [.systemSmall, .systemMedium, .systemLarge, .accessoryRectangular, .accessoryCircular, .accessoryInline]
    #else
    return [.systemSmall, .systemMedium, .systemLarge]
    #endif
  }
}
