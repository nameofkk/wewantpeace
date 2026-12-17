// iOS 홈 화면·잠금 화면 위젯 + 다이내믹 아일랜드(라이브 액티비티) 확장.
// `npx expo prebuild -p ios` 를 하면 @bacons/apple-targets 가 이 폴더를 Xcode 타깃으로 붙인다.
// 이 폴더의 .swift 파일과 assets/ 의 그림이 그대로 타깃에 들어간다.
/** @type {import('@bacons/apple-targets/app.plugin').ConfigFunction} */
module.exports = (config) => ({
  type: "widget",
  name: "WwpWidgetExtension",
  displayName: "WeWantPeace",
  bundleIdentifier: ".widget",
  // 위젯 배경(containerBackground)과 iOS 17 의 새 위젯 API, 라이브 액티비티 푸시 시작(17.2)을 쓴다
  deploymentTarget: "17.0",
  frameworks: ["SwiftUI", "WidgetKit", "ActivityKit"],
  colors: {
    $widgetBackground: "#04070C",
    $accent: "#E9EEF5",
  },
  entitlements: {
    // 앱과 같은 App Group: 앱이 저장한 팔로우 나라·언어를 위젯이 읽는다
    "com.apple.security.application-groups":
      config.ios.entitlements["com.apple.security.application-groups"],
  },
});
