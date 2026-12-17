// 다이내믹 아일랜드(라이브 액티비티)에 실리는 데이터.
//
// 같은 모양이 세 곳에 있다. 하나를 바꾸면 셋 다 바꿀 것.
// - 이 파일 (위젯 확장)
// - mobile/modules/wwp-widgets/ios/IssueAlertAttributes.swift (앱)
// - worker/push/live_activity.py 의 content_state(), build_payload() (서버 푸시)
// 서버는 "attributes-type": "IssueAlertAttributes" 로 이 이름을 찾는다. 이름을 바꾸면 푸시가 안 뜬다.
#if os(iOS) // 라이브 액티비티는 iPhone 에만 있다(Mac 위젯은 이 파일을 건너뛴다)
import ActivityKit
import Foundation

struct IssueAlertAttributes: ActivityAttributes {
  struct ContentState: Codable, Hashable {
    var issueId: String
    /** 나라 코드 두 글자 (예: "UA") */
    var country: String
    /** 서버가 사용자 언어로 보낸 제목 */
    var title: String
    /** 심각도 4단계: 1 관심 · 2 주의 · 3 경계 · 4 심각 (0~100 점수는 쓰지 않는다) */
    var level: Int
    var verified: Bool
    /** 확인한 독립 매체 수 */
    var sources: Int
    /** https://www.wewantpeace.live/issues/… */
    var url: String
    /** 사건 시각, 유닉스 초 */
    var eventAt: Double
    /** 사용자가 팔로우한 나라인지 */
    var followed: Bool
  }

  /** 지금은 "earth" 하나. 나중에 나라별 액티비티를 나눌 때 쓴다. */
  var scope: String
}
#endif
