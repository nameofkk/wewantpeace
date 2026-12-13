// 다이내믹 아일랜드·잠금 화면 알림(라이브 액티비티): 지구에서 새로 확인된 소식 하나를 보여 준다.
// 서버(worker/push/live_activity.py)가 APNs 로 띄우거나, 앱이 켜져 있을 때 앱이 직접 띄운다.
// 누르면 그 기사 화면으로 앱이 열린다.
#if os(iOS)
import ActivityKit
import SwiftUI
import WidgetKit

private extension IssueAlertAttributes.ContentState {
  var link: URL { WidgetStore.deepLink(WidgetStore.path(fromIssueURL: url)) }
  var eventDate: Date { Date(timeIntervalSince1970: eventAt) }
}

struct IssueLiveActivity: Widget {
  var body: some WidgetConfiguration {
    ActivityConfiguration(for: IssueAlertAttributes.self) { context in
      IssueLockScreenView(state: context.state)
        .activityBackgroundTint(WwpTheme.bg)
        .activitySystemActionForegroundColor(WwpTheme.ink)
        .widgetURL(context.state.link)
    } dynamicIsland: { context in
      let s = context.state
      let t = WText(lang: WidgetStore.lang)
      return DynamicIsland {
        DynamicIslandExpandedRegion(.leading) {
          Label {
            Text(t.country(s.country)).font(WwpTheme.metaFont.weight(.semibold)).lineLimit(1)
          } icon: {
            Image(systemName: "globe.europe.africa.fill")
          }
          .foregroundStyle(WwpTheme.ink)
        }
        DynamicIslandExpandedRegion(.trailing) {
          LevelTag(level: s.level, t: t)
        }
        DynamicIslandExpandedRegion(.bottom) {
          VStack(alignment: .leading, spacing: 4) {
            Text(s.title).font(WwpTheme.titleFont).foregroundStyle(WwpTheme.ink).lineLimit(2)
            HStack(spacing: 4) {
              Text(sourcesText(s, t))
              Text("·")
              Text(s.eventDate, style: .relative)
            }
            .font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
          }
          .frame(maxWidth: .infinity, alignment: .leading)
        }
      } compactLeading: {
        Image(systemName: "globe.europe.africa.fill").foregroundStyle(WwpTheme.ink)
      } compactTrailing: {
        Text(s.country).font(WwpTheme.numFont.weight(.semibold)).foregroundStyle(WwpTheme.ink)
      } minimal: {
        Image(systemName: "globe.europe.africa.fill").foregroundStyle(WwpTheme.ink)
      }
      .widgetURL(s.link)
      .keylineTint(WwpTheme.ink)
    }
  }
}

private func sourcesText(_ s: IssueAlertAttributes.ContentState, _ t: WText) -> String {
  if s.verified { return t.ko ? "매체 \(s.sources)곳 확인" : "Verified by \(s.sources) outlets" }
  return t.ko ? "확인 전, 지금까지 매체 \(s.sources)곳" : "Unconfirmed, \(s.sources) outlets so far"
}

/** 단계 이름을 테두리 안에. 색으로 점수를 칠하지 않는다. */
struct LevelTag: View {
  let level: Int
  let t: WText
  var body: some View {
    Text(t.level(level))
      .font(WwpTheme.metaFont.weight(.semibold))
      .foregroundStyle(WwpTheme.ink)
      .padding(.horizontal, 6)
      .padding(.vertical, 1)
      .overlay(RoundedRectangle(cornerRadius: 4).stroke(level >= 4 ? WwpTheme.ink : WwpTheme.line2, lineWidth: 1))
  }
}

/** 잠금 화면 알림 칸 */
struct IssueLockScreenView: View {
  let state: IssueAlertAttributes.ContentState
  var body: some View {
    let t = WText(lang: WidgetStore.lang)
    VStack(alignment: .leading, spacing: 6) {
      HStack(spacing: 8) {
        Image(systemName: "globe.europe.africa.fill")
        Text(t.country(state.country)).font(WwpTheme.metaFont.weight(.semibold))
        LevelTag(level: state.level, t: t)
        Spacer()
        Text(state.eventDate, style: .relative).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
      }
      .foregroundStyle(WwpTheme.ink)
      Text(state.title).font(WwpTheme.titleFont).foregroundStyle(WwpTheme.ink).lineLimit(2)
      Text(sourcesText(state, t)).font(WwpTheme.metaFont).foregroundStyle(WwpTheme.dim)
    }
    .padding(WwpTheme.pad + 2)
  }
}
#endif
