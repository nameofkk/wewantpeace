// 위젯 확장의 시작점: 이 확장이 제공하는 위젯 목록.
import SwiftUI
import WidgetKit

@main
struct WwpWidgetBundle: WidgetBundle {
  var body: some Widget {
    GlobeWidget()
    BriefWidget()
    #if os(iOS)
    IssueLiveActivity()
    #endif
  }
}
