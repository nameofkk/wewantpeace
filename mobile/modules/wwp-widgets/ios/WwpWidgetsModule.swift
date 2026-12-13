// 앱(JS) → iOS 위젯·다이내믹 아일랜드.
// - setConfig: 웹 화면이 알려 준 팔로우 나라·언어를 App Group 에 저장하고 위젯을 새로 그리게 한다.
// - 라이브 액티비티: 앱이 켜져 있을 때 직접 띄우기, 서버가 푸시로 띄우고 고칠 수 있게 토큰 모으기.
//   토큰은 앱이 백그라운드에서 받을 수도 있어서 App Group 에 쌓아 두고, JS 가 로그인 토큰과 함께 서버에 보낸 뒤 지운다.
// 키 이름은 위젯 확장의 WidgetStore.swift 와 같아야 한다.
import ExpoModulesCore
import Foundation
import WidgetKit
#if canImport(ActivityKit)
import ActivityKit
#endif

public class WwpWidgetsModule: Module {
  private static let appGroup = "group.com.wewantpeace.app"
  private static let pendingKey = "wwp.la.pending"
  private static let maxActivities = 2
  private var observing = false

  private var defaults: UserDefaults { UserDefaults(suiteName: Self.appGroup) ?? .standard }

  /** 개발 빌드는 APNs 개발 서버, TestFlight·스토어 빌드는 운영 서버 */
  private var sandbox: Bool {
    #if DEBUG
    return true
    #else
    return false
    #endif
  }

  public func definition() -> ModuleDefinition {
    Name("WwpWidgets")

    Events("onLiveActivityToken")

    OnCreate {
      self.startObserving()
    }

    OnAppEntersForeground {
      self.trimActivities()
    }

    Function("setConfig") { (countries: [String], lang: String?) in
      var clean: [String] = []
      for c in countries.map({ $0.trimmingCharacters(in: .whitespaces).uppercased() })
      where c.range(of: "^[A-Z]{2}$", options: .regularExpression) != nil && !clean.contains(c) {
        clean.append(c)
      }
      self.defaults.set(clean.prefix(5).joined(separator: ","), forKey: "wwp.countries")
      if lang == "ko" || lang == "en" {
        self.defaults.set(lang, forKey: "wwp.lang")
      } else {
        self.defaults.removeObject(forKey: "wwp.lang")
      }
      WidgetCenter.shared.reloadAllTimelines()
    }

    Function("reload") {
      WidgetCenter.shared.reloadAllTimelines()
    }

    Function("isLiveActivitySupported") { () -> Bool in
      #if canImport(ActivityKit)
      if #available(iOS 16.2, *) {
        return ActivityAuthorizationInfo().areActivitiesEnabled
      }
      #endif
      return false
    }

    AsyncFunction("startLiveActivity") { (state: [String: Any]) async throws -> String? in
      #if canImport(ActivityKit)
      if #available(iOS 16.2, *) {
        let data = try JSONSerialization.data(withJSONObject: state)
        let cs = try JSONDecoder().decode(IssueAlertAttributes.ContentState.self, from: data)
        // 같은 기사가 이미 떠 있으면 새로 띄우지 않고 내용만 고친다
        if let same = Activity<IssueAlertAttributes>.activities.first(where: { $0.content.state.issueId == cs.issueId }) {
          await same.update(ActivityContent(state: cs, staleDate: Date().addingTimeInterval(3 * 3600)))
          return same.id
        }
        let activity = try Activity.request(
          attributes: IssueAlertAttributes(scope: "earth"),
          content: ActivityContent(state: cs, staleDate: Date().addingTimeInterval(3 * 3600)),
          pushType: .token
        )
        self.observe(activity)
        self.trimActivities()
        return activity.id
      }
      #endif
      return nil
    }

    AsyncFunction("endLiveActivities") { () async in
      #if canImport(ActivityKit)
      if #available(iOS 16.2, *) {
        for a in Activity<IssueAlertAttributes>.activities {
          await a.end(nil, dismissalPolicy: .immediate)
        }
      }
      #endif
    }

    Function("pendingLiveActivityTokens") { () -> [[String: Any]] in
      self.pending()
    }

    Function("clearLiveActivityTokens") { (tokens: [String]) in
      let sent = Set(tokens)
      self.defaults.set(self.pending().filter { !sent.contains(($0["token"] as? String) ?? "") }, forKey: Self.pendingKey)
    }
  }

  // MARK: - 토큰

  private func pending() -> [[String: Any]] {
    (defaults.array(forKey: Self.pendingKey) as? [[String: Any]]) ?? []
  }

  private func store(token: Data, kind: String, activityId: String?) {
    let hex = token.map { String(format: "%02x", $0) }.joined()
    var list = pending().filter { ($0["token"] as? String) != hex }
    // 시작 토큰은 하나면 된다(새 토큰이 오면 예전 것은 서버에서도 바뀐다)
    if kind == "start" { list.removeAll { ($0["kind"] as? String) == "start" } }
    var item: [String: Any] = ["kind": kind, "token": hex, "sandbox": sandbox]
    if let activityId { item["activityId"] = activityId }
    list.append(item)
    defaults.set(Array(list.suffix(10)), forKey: Self.pendingKey)
    sendEvent("onLiveActivityToken", item)
  }

  private func startObserving() {
    guard !observing else { return }
    observing = true
    #if canImport(ActivityKit)
    // 서버가 앱이 꺼져 있어도 라이브 액티비티를 띄울 수 있게 하는 '시작 토큰' (iOS 17.2+)
    if #available(iOS 17.2, *) {
      Task { [weak self] in
        for await data in Activity<IssueAlertAttributes>.pushToStartTokenUpdates {
          self?.store(token: data, kind: "start", activityId: nil)
        }
      }
    }
    // 떠 있는 라이브 액티비티의 내용을 서버가 고칠 수 있게 하는 '갱신 토큰'
    if #available(iOS 16.2, *) {
      for a in Activity<IssueAlertAttributes>.activities { observe(a) }
      Task { [weak self] in
        for await a in Activity<IssueAlertAttributes>.activityUpdates {
          self?.observe(a)
        }
      }
    }
    #endif
  }

  #if canImport(ActivityKit)
  @available(iOS 16.2, *)
  private func observe(_ activity: Activity<IssueAlertAttributes>) {
    Task { [weak self] in
      for await data in activity.pushTokenUpdates {
        self?.store(token: data, kind: "update", activityId: activity.id)
      }
    }
  }
  #endif

  /** 라이브 액티비티가 쌓이지 않게 가장 최근 것 몇 개만 남긴다 */
  private func trimActivities() {
    #if canImport(ActivityKit)
    if #available(iOS 16.2, *) {
      let all = Activity<IssueAlertAttributes>.activities
        .filter { $0.activityState == .active || $0.activityState == .stale }
        .sorted { $0.content.state.eventAt > $1.content.state.eventAt }
      guard all.count > Self.maxActivities else { return }
      for a in all.dropFirst(Self.maxActivities) {
        Task { await a.end(nil, dismissalPolicy: .immediate) }
      }
    }
    #endif
  }
}
