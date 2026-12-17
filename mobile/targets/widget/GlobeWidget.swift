// 지구본 위젯: 지금 시각의 지구(낮·밤) 위에 지난 48시간 동안 변화가 있었던 나라를 핀으로.
// 무엇을 보여 줄지는 여기서, 색·글꼴·크기는 WwpTheme.swift 에서 정한다.
import SwiftUI
import WidgetKit

struct GlobeEntry: TimelineEntry {
  let date: Date
  let data: WGlobe?
  let image: CGImage?
  let lang: String
}

struct GlobeProvider: TimelineProvider {
  func placeholder(in context: Context) -> GlobeEntry {
    GlobeEntry(date: Date(), data: nil, image: nil, lang: WidgetStore.lang)
  }

  func getSnapshot(in context: Context, completion: @escaping (GlobeEntry) -> Void) {
    // 위젯 고르는 화면: 저장해 둔 것으로 바로 그린다
    let data = WidgetStore.cachedGlobe()
    completion(entry(data, context))
  }

  func getTimeline(in context: Context, completion: @escaping (Timeline<GlobeEntry>) -> Void) {
    Task {
      let data = await WidgetStore.refreshGlobe()
      let now = Date()
      // 낮밤 경계가 움직이니 30분마다 다시 그린다
      completion(Timeline(entries: [entry(data, context, now)], policy: .after(now.addingTimeInterval(30 * 60))))
    }
  }

  private func entry(_ data: WGlobe?, _ context: Context, _ now: Date = Date()) -> GlobeEntry {
    // 위젯 짧은 변 × 3배(레티나). 큰 위젯은 GlobeImage 가 600px 로 줄인다(위젯 메모리 한도)
    let side = min(context.displaySize.width, context.displaySize.height)
    let px = Int(side * 3)
    return GlobeEntry(date: now, data: data, image: GlobeImage.draw(data, sizePx: px, date: now), lang: WidgetStore.lang)
  }
}

struct GlobeWidgetView: View {
  @Environment(\.widgetFamily) var family
  let entry: GlobeEntry
  var t: WText { WText(lang: entry.lang) }

  var body: some View {
    Group {
      switch family {
      case .systemMedium: medium
      case .systemLarge: large
      default: small
      }
    }
    .widgetURL(WidgetStore.deepLink(entry.data?.headline?.path))
    .containerBackground(for: .widget) { WwpTheme.bg }
  }

  private var globe: some View {
    Group {
      if let img = entry.image {
        Image(decorative: img, scale: 1).resizable().interpolation(.high).aspectRatio(1, contentMode: .fit)
      } else {
        Circle().fill(WwpTheme.line).aspectRatio(1, contentMode: .fit)
      }
    }
  }

  private var small: some View {
    VStack(spacing: 4) {
      globe
      Text(caption).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim).lineLimit(1).minimumScaleFactor(0.8)
    }
  }

  private var medium: some View {
    HStack(spacing: WwpTheme.pad) {
      globe
      headline(lines: 3)
    }
  }

  private var large: some View {
    VStack(alignment: .leading, spacing: WwpTheme.pad) {
      globe.frame(maxWidth: .infinity)
      headline(lines: 2)
    }
  }

  private func headline(lines: Int) -> some View {
    VStack(alignment: .leading, spacing: 4) {
      if let h = entry.data?.headline {
        Text("\(t.country(h.countryCode)) · \(t.level(h.level))").font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
        Text(h.title).font(WwpTheme.titleFont).foregroundStyle(WwpTheme.ink).lineLimit(lines)
        Text("\(t.sources(h)) · \(t.ago(h.eventDate, now: entry.date))").font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
      } else {
        Text(caption).font(WwpTheme.bodyFont).foregroundStyle(WwpTheme.dim)
      }
      Spacer(minLength: 0)
      Text(t.updated(entry.data?.generatedAt)).font(WwpTheme.numFont).foregroundStyle(WwpTheme.dim)
    }
    .frame(maxWidth: .infinity, alignment: .leading)
  }

  private var caption: String {
    guard let d = entry.data else { return t.waiting }
    if let h = d.headline { return "\(t.country(h.countryCode)) · \(t.level(h.level))" }
    return t.globeCount(d.pins.filter(\.verified).count)
  }
}

struct GlobeWidget: Widget {
  var body: some WidgetConfiguration {
    let t = WText(lang: WidgetStore.lang)
    return StaticConfiguration(kind: "WwpGlobeWidget", provider: GlobeProvider()) { entry in
      GlobeWidgetView(entry: entry)
    }
    .configurationDisplayName(t.globeName)
    .description(t.globeDesc)
    .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
  }
}
