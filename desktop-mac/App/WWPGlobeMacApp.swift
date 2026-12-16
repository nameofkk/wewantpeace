// Mac 위젯을 담는 작은 앱. 위젯은 앱이 있어야 설치되므로, 앱은 설정 창 하나만 둔다.
// - 크게 보여 줄 나라와 언어를 고르면 App Group 에 저장하고 위젯을 새로 그린다(키 이름은 WidgetStore 와 같다).
// - 위젯을 누르면 wewantpeace://open?path=/issues/… 가 이 앱으로 오고, 앱은 그 기사를 브라우저로 연다.
import AppKit
import SwiftUI
import WidgetKit

@main
struct WWPGlobeMacApp: App {
  var body: some Scene {
    WindowGroup("WeWantPeace Globe") {
      SettingsView()
        .frame(width: 380)
        .onOpenURL { url in
          openInBrowser(url)
        }
    }
    .windowResizability(.contentSize)
  }

  /** wewantpeace://open?path=/issues/… → https://www.wewantpeace.live/issues/… */
  private func openInBrowser(_ url: URL) {
    let path = URLComponents(url: url, resolvingAgainstBaseURL: false)?
      .queryItems?.first { $0.name == "path" }?.value ?? "/"
    let safe = path.hasPrefix("/") && !path.hasPrefix("//") ? path : "/"
    if let web = URL(string: "https://www.wewantpeace.live" + safe) {
      NSWorkspace.shared.open(web)
    }
  }
}

struct SettingsView: View {
  @State private var countries = WidgetStore.countries.joined(separator: ", ")
  @State private var lang = WidgetStore.defaults.string(forKey: WidgetStore.Key.lang) ?? "auto"
  private var ko: Bool { WidgetStore.lang == "ko" }

  var body: some View {
    VStack(alignment: .leading, spacing: 14) {
      Text(ko ? "위젯 설정" : "Widget settings").font(.title3.weight(.semibold))
      Text(ko
        ? "바탕화면을 오른쪽 클릭해 '위젯 편집'에서 WeWantPeace 위젯을 추가하세요."
        : "Right-click the desktop, choose Edit Widgets, and add a WeWantPeace widget.")
        .font(.callout).foregroundStyle(.secondary)
      Picker(ko ? "언어" : "Language", selection: $lang) {
        Text(ko ? "자동" : "Automatic").tag("auto")
        Text("한국어").tag("ko")
        Text("English").tag("en")
      }
      VStack(alignment: .leading, spacing: 4) {
        Text(ko ? "크게 보여 줄 나라" : "Countries to highlight")
        TextField("UA, KR, IL", text: $countries).textFieldStyle(.roundedBorder)
        Text(ko ? "나라 코드 두 글자를 쉼표로" : "Two-letter codes, separated by commas")
          .font(.caption).foregroundStyle(.secondary)
      }
      HStack {
        Spacer()
        Button(ko ? "저장" : "Save", action: save).keyboardShortcut(.defaultAction)
      }
    }
    .padding(20)
  }

  private func save() {
    var list: [String] = []
    for part in countries.split(separator: ",") {
      let c = part.trimmingCharacters(in: .whitespaces).uppercased()
      if c.count == 2, c.allSatisfy({ $0.isASCII && $0.isLetter }), !list.contains(c) { list.append(c) }
    }
    let d = WidgetStore.defaults
    d.set(list.prefix(5).joined(separator: ","), forKey: WidgetStore.Key.countries)
    if lang == "ko" || lang == "en" { d.set(lang, forKey: WidgetStore.Key.lang) } else { d.removeObject(forKey: WidgetStore.Key.lang) }
    // 받아 둔 응답은 나라·언어가 바뀌면 맞지 않으니 지운다
    d.removeObject(forKey: WidgetStore.Key.globe)
    d.removeObject(forKey: WidgetStore.Key.snapshot)
    WidgetCenter.shared.reloadAllTimelines()
    countries = list.joined(separator: ", ")
  }
}
