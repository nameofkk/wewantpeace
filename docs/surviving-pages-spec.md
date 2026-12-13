# 개편 뒤에도 남는 페이지: 디자인 명세

작성 2026-12-13. 디자인 세션 큐에 넣을 입력 자료입니다. 화면 모양과 문구는 정하지 않았습니다. 페이지마다 "무엇이 들어가야 하는지"와 "어디서 데이터를 받는지"만 적었습니다.

근거 자료
- 피벗 PRD (아티팩트 "위원트피스 피벗 PRD", 2026-12-11)
- 시안 3차 보고서 (아티팩트 "위원트피스 시안 3차 보고서", 2026-12-12)
- 디자인 지침 `docs/DESIGN_GUIDE.md` (브랜치 `claude/design-guide`), 저장소 `.claude/CLAUDE.md` 의 디자인 기본 규칙
- 지금 코드: 브랜치 `claude/redesign-v2`
- 팀원 서버 PR #20~#29 (아직 main 에 없음)

---

## 0. 이슈 상세 먼저 답합니다

**지금 무엇을 보여 주나** (`frontend/app/(main)/issues/[id]/client.tsx`)
제목, 심각도 숫자(1~5)와 확신도(%)와 사건 수 칸, KScore 막대(0~10)와 KScore 기록 그래프, 독립 출처 수 배지, A등급 출처 수, 확인됨 배지, 갱신 배지, 첫 보도와 마지막 보도 시각, 공유 버튼, 교차검증 증거(위성 화재, 인터넷 장애, GPS 교란, Pro 잠금), AI 영향 분석 카드, 산업별 리스크(무료는 흐림), 정정 이력, 기사 타임라인(기사마다 제목, 심각도, 확신도, 출처 이름, 원문 링크, 본문 펼치기와 전문 보기).

**PRD 기준으로 무엇을 보여 줘야 하나**
PRD 가 이슈 하나에 대해 요구하는 것은 "요약, 출처, 갱신 시각, 상세 보기"(9장 핀 카드)입니다. 여기에 페이지 전체에 걸린 원칙이 붙습니다.
- 출처 수와 확인됨/미확인 라벨. 독립 출처 3곳 이상이면 확인됨. 무료로 막지 않음.
- 정정 기록을 시각과 함께 공개. 고친 사람은 보이지 않음.
- 0~100 점수 없음. 심각도는 칸 네 개와 한 단어(Watch, Serious, Severe, Critical), 미확인이면 속 빈 칸과 provisional. 색은 방향(악화/완화)에만.
- 원인 기사가 안 맞으면 숨기고, 확신이 낮으면 미확인 (PR #20).
- 군사 위치는 지역 범위로 흐림 (PR #20, 약 55km 또는 110km).
- AI 요약은 문장마다 출처를 잇고, 출처 없는 문장은 쓰지 않음.
- 매체 로고 대신 이름, 기사 사진 대신 NASA 위성 사진.
- 출처 성향 막대는 나중 단계(평가 자료가 생기면).
- 독자 기여: 출처 추가, 오류 신고 (PR #27).

**PRD 가 이슈 상세 개편을 명시했나**
아니요. PRD 와 3차 보고서 어디에도 "이슈 상세 페이지를 새로 만든다"는 항목은 없습니다. 시안은 지구본 핀 카드 안의 "Full details" 펼침으로 상세를 대신합니다(3차 보고서 PRD 대조표 "3D 지구본 홈: 핀 카드(요약, 출처, 갱신 시각, 상세)" 시안 반영).
그래도 이 페이지는 남아야 합니다. 공유 링크(`/issues/{id}?ref=share`), 푸시 알림을 누르면 가는 곳(`firebase-messaging-sw.js`), 검색 노출, 공유 미리보기 이미지(`/issues/{id}/og`)가 모두 이 주소를 씁니다. 그래서 새 디자인은 "/v2 카드 내용을 한 페이지로 펼친 것 + 공유·검색에 필요한 것"으로 보는 것을 권합니다. 1장에 자세히 적었습니다.

**지금 페이지에서 새 원칙과 부딪히는 것**
- KScore 숫자와 그래프, 심각도 숫자 1~5, 확신도 %: 새 원칙은 숫자 점수를 쓰지 않습니다. 단, 12/13 결정은 "옛 화면의 KScore(0~10)는 그대로 둠"이었으므로, 새 디자인에서 KScore 를 뺄지는 결정이 필요합니다(12장 열린 질문 1).
- 기사 본문 전문 보기: 다른 매체 기사 전문을 그대로 보여 주는 것은 저작권 위험이 큽니다. 제목, 짧은 인용, 원문 링크만 두는 것을 권합니다(법률 확인 필요).
- 정정 이력의 `updated_by`: 지금 API 가 고친 사람(관리자 이메일)을 내보냅니다. 화면에 쓰지 않아야 하고, 서버에서 빼는 수정은 정정 기록 스레드가 맡았습니다.
- 공유 이미지(`og/route.tsx`)가 기사 사진을 배경으로 씁니다. 디자인 규칙(기사 사진 금지)과 부딪힙니다.

---

## 공통 규칙 (모든 페이지)

화면을 그리는 규칙은 디자인 지침을 따릅니다. 아래는 명세 쪽에서 꼭 지켜야 하는 것만 적었습니다.

1. **0~100 긴장도 점수는 어디에도 보이지 않습니다** (12/13 결정). 나라 비교는 PR #21 순위(`rank`, `rank_change`, `direction`, `rank_history`)로 합니다.
2. **신뢰 표시는 무료**: 출처 수, 확인 라벨, 정정 기록은 플랜과 상관없이 보입니다.
3. **한국어와 영어 둘 다**. 영어 화면에 한국어가 섞이면 안 됩니다. 언어는 `html[data-lang]`(루트 레이아웃이 미리 적음) 기준.
4. **시간은 UTC 표기 + 상대 시각** ("3분 전", 마우스를 올리면 UTC).
5. **숫자는 고정폭(tabular-nums)**, 글자 12px 이상, 대비 4.5:1 이상.
6. **느낌표, 겁주는 말, em 대시, 이모지 아이콘 금지.** 버튼은 동사로 끝냄.
7. **매체 로고, 기사 사진 금지.** 사진이 필요하면 NASA 공개 이미지(출처 표기).
8. **상태 다섯 가지를 모든 페이지에 그립니다**: 로딩(뼈대), 빈 화면(이유 한 줄), 오류(다시 시도), 로그인 전/후, 무료/Pro/Pro+.
9. **팀원 서버 기능은 아직 배포 전**입니다. 서버에 길이 없으면(FastAPI 기본 404 `{"detail":"Not Found"}`) 그 칸은 숨기고 나머지는 그대로 보여야 합니다. `/v2` 는 이미 이렇게 동작합니다(`frontend/lib/v2/team/http.ts` 의 `missing`).
10. **폼팩터 검사**: 휴대폰 360·390·412, 태블릿 768·1024, 노트북 1280·1366·1440·1536, 데스크톱 1920·2560 에서 잘림·옆 스크롤·겹침 0건. 새 페이지는 `design/prototype/check/run.js` 검사 목록에 넣습니다.

---

## 1. 이슈 상세 `/issues/[id]`

같은 화면을 쓰는 주소: `/issues/view?id=` (정적 내보내기·앱용), 공유 이미지 `/issues/[id]/og`.

**진입 경로**
- 공유 링크 `?ref=share&ch=<채널>&lang=<언어>` (`/v2` 공유 시트가 만듦). 들어오면 `share_landing` 이벤트를 한 번 보냅니다(이미 `providers.tsx` 가 처리).
- 푸시 알림 누름 (`cluster_id` 또는 `top_cluster_id`).
- 검색 결과, 주간 메일·매일판 링크, 나라 페이지 목록, `/v2` 지난 방문 상자의 목록 중 `/v2` 화면에 없는 이야기.
- 알림함 항목.

**들어가야 할 내용** (PRD 기준, 위에서 아래 순서는 디자인 세션이 정함)
| 묶음 | 내용 | 데이터 |
| --- | --- | --- |
| 머리 | 나라와 지역, 제목(언어별), 주제 | `GET /issues/{id}`: `title`, `title_ko`, `country_code`, `topic` |
| 위치 | 지역 이름. 흐린 위치면 "약 N km 범위" | `lat`, `lon`, `location_precision_km`(PR #20, 56/111 또는 null) |
| 신뢰 | 독립 출처 수, 확인됨/미확인, 출처 등급 분포(A~D) | `independent_sources`, `is_verified`, `source_tiers` |
| 심각도 | 4단계 칸 + 한 단어 + 이유 한 줄, 미확인이면 provisional | `severity`(1~5, 4단계로 바꾸는 규칙은 `/v2` 시안의 `sevL` 과 같게) |
| 방향 | 그 나라가 30일 동안 나빠지는지/나아지는지, 순위 한 줄 | `GET /tension/rank/{cc}` (PR #21): `rank`, `rank_change`, `direction`, `rank_history`(31개) |
| 시각 | 첫 보도, 마지막 보도, 갱신 시각 | `first_event_at`, `last_event_at` |
| 왜 중요한가 | AI 요약. 문장마다 출처 연결 | `GET /impact/brief/{id}` (지금 카드). 출처 연결 방식은 서버 확인 필요 |
| 출처 목록 | 매체 이름, 보도 시각(이른 순), 원문 링크. 독자가 추가한 출처는 따로 표시 | `events[]`: `source_name`, `source_url`, `event_time`, `source_tier` / `GET /verification/clusters/{id}` (PR #27): `community_sources[]{outlet,url,added_at}` |
| 타임라인 | 기사 제목과 짧은 인용, 원문 링크 (전문 보기는 빼는 것을 권함) | `events[]`: `title`, `title_ko`, `body`, `body_ko` |
| 정정 | 이 이야기에서 고친 것: 시각, 무엇이(제목/주제/중요도), 전과 후 | `change_logs[]`: `field`, `old_value`, `new_value`, `created_at` (**`updated_by` 쓰지 않음**) 또는 `GET /corrections?country=` (PR #22) |
| 독자 기여 | 출처 추가, 오류 신고 시트, "검토 중 신고 N건" | `POST /verification/clusters/{id}/sources` `{url, note?}`, `POST .../reports` `{mistake_type, note?, url?}`, 응답 문구 "Report sent. A person reviews it." |
| 행동 | 나라 팔로우, 공유, `/v2` 로 돌아가기 | 팔로우는 `/v2` bridge 의 follow 와 같은 API, 공유는 `/v2` 공유 시트와 같은 주소 규칙 |
| 깊이 (유료) | 교차검증 증거(Pro), 산업별 리스크(Pro+) | `GET /issues/{id}/signals`, `GET /impact/sector/{id}` |

`mistake_type` 값: `wrong_topic`, `wrong_country`, `wrong_place`, `wrong_facts`, `duplicate`, `other`.

**상태**
- 로딩: 서버 렌더(`page.tsx` 의 `fetchIssueServer`)가 먼저 내용을 채움. 클라이언트 갱신 중에도 내용 유지.
- 없음: 묶음이 정리돼 사라진 경우(404). 정정 목록처럼 `issue_id` 가 null 일 수 있음. "다른 소식 보기" 같은 출구 필요.
- 미확인 이야기: 출처 1~2곳. 미확인 표시가 눈에 띄어야 함(PRD 위험 표).
- 로그인 전: 팔로우·출처 추가·신고는 로그인 요청으로.
- 무료: 교차검증·산업 리스크 자리에 잠금 안내. 신뢰 표시는 잠그지 않음.

**검색·공유에 필요한 것**
- 메타 태그는 지금 `page.tsx` 가 언어별로 만듦(제목, 설명, OG, 트위터 카드). 새 디자인에서도 유지.
- 공유 이미지(`og/route.tsx`)는 다시 디자인: 기사 사진 대신 NASA 위성 사진(시안의 이야기별 공유 이미지 9장과 같은 계열), 출처 수와 확인 라벨 포함, 점수 없음.

**법적·정책 요소**
- 기사 인용은 제목과 짧은 발췌, 원문 링크까지(저작권, 법률 확인 필요).
- AI 요약이라는 표시와 출처 연결(PRD 위험 표 "AI 요약의 지어낸 내용").
- 군사 위치 흐림 표시(PR #20).
- 사진을 쓰면 출처 표기(NASA Blue Marble 등).

---

## 2. 나라 페이지 `/issues/country/[code]`

같은 화면: `/issues/country-view?code=`, 공유 이미지 `/issues/country/[code]/og`. 유지 결정(검색 노출).

**지금 보여 주는 것**: "{나라} Issues" 제목과 이슈 수, 주간 브리프 메일 구독 버튼(나라별, 무료), 긴장도 추이 그래프와 현재 긴장도(점수), UCDP 분쟁 기록(기간, 건수, 주요 행위자, 누적 사망자 범위, `UCDP GED · CC-BY 4.0`), 이슈 목록(심각도, 사건 수).

**PRD 기준으로 바뀌어야 할 것**
- 현재 긴장도 점수와 점수 그래프는 숨김. 대신 순위와 30일 변화, 방향, 순위 추이선(`GET /tension/rank/{cc}`).
- 이슈 목록에 출처 수와 확인 라벨.
- 주요 원인 이슈 5개는 `cause_status` 로 거름: `hidden` 은 빼고, `unverified` 는 미확인 표시 (`GET /tension/country/{cc}` 의 `top5_clusters[].cause_status`, PR #20). 이 응답의 `raw_score`, `tension_level`, `percentile_30d` 등 점수 칸은 화면에 쓰지 않음.
- 이 나라 정정 목록: `GET /corrections?country={cc}` (PR #22).
- 팔로우 버튼(무료 2개, Pro 5개, Pro+ 무제한. 3번째에서 Pro 안내).
- 나라별 "왜 중요한지" 한 줄은 경쟁 조사 큐에 있는 나중 작업(아직 API 없음).

**데이터**
| 내용 | API |
| --- | --- |
| 이슈 목록 | `GET /issues?country_code={cc}&limit=100` |
| 순위 | `GET /tension/rank/{cc}` (순위에 없으면 404 → "데이터가 부족해 순위 없음" 상태) |
| 원인 이슈 | `GET /tension/country/{cc}` 의 `top5_clusters` (점수 칸은 쓰지 않음) |
| 분쟁 기록 | `GET /issues/country/{cc}/context`: `total_events`, `period_start`, `period_end`, `top_actors`, `total_fatalities_low/high` |
| 정정 | `GET /corrections?country={cc}&lang=` |
| 메일 구독 | `POST /briefs/subscribe` (로그인 없이, 이중 확인) |

**상태**: 이슈 0건(조용한 나라), 순위 없음, UCDP 기록 없음, 로딩, 오류.
**법적 요소**: UCDP 출처 표기(CC-BY 4.0) 유지. 사망자 수는 범위로, 출처와 기간을 붙임.
**진입 경로**: 이슈 상세의 나라 이름, 검색, 주간 메일, 공유 링크, `/v2` 보드의 나라(지금은 연결 없음, 연결할지 디자인 세션 판단).

---

## 3. 결제 `/upgrade` 와 `/upgrade/success`

`/v2` 의 요금제 화면이 웹 결제를 직접 엽니다. **앱(안드로이드·iOS 껍데기, TWA, iOS StoreKit)과 토스 미니앱은 `/v2` 에서 `/upgrade?plan=&cycle=&source=v2` 로 넘어옵니다** (`lib/v2/bridge.ts` checkout). 그래서 이 페이지는 스토어 결제 화면으로 남습니다.

**지금 들어 있는 것**: 플랜 비교(Free, Pro, Pro+), 월·연·평생 선택, 현재 플랜 표시, 7일 무료 체험 시작, 구독(웹 Dodo, Google Play, App Store, 토스), 플랜 낮추기, 해지, 프로모 코드, 약관·개인정보 링크, 결제 완료 화면.

**PRD 기준**
- 요금 그대로: Pro 월 6.99 / 연 62.99 / 평생 149.99, Pro+ 월 9.99 / 연 89.99 / 평생 199.99 달러, Pro 7일 체험 (`backend/app/core/store_products.py`).
- 플랜별 혜택은 PRD 5장 표 기준. 혜택 문구는 `GET /supporters/perks` (PR #26, ko/en)가 Pro+ 후원 혜택을 내려줌.
- 신뢰 표시는 유료 혜택 목록에 넣지 않음.
- Team 은 나중 단계. 문의 양식은 넣지 않음(12/12 결정).
- 해지와 구매 복원이 쉬워야 함: 구매 복원 버튼(앱), 해지 버튼(웹).
- 결제를 권하는 순간(PRD 5장 1~4번)에서 들어올 때 `source` 를 보여 줌(지금 `upgrade_source_from`).

**데이터**
| 내용 | API |
| --- | --- |
| 플랜 정보 | `GET /subscriptions/plans`, `GET /subscriptions/my` |
| 체험 | `POST /subscriptions/start-trial` (한 번만) |
| 웹 결제 | `POST /payments/dodo/create-checkout` |
| 스토어 결제 검증 | `POST /subscriptions/store/google/verify`, `.../apple/verify` |
| 구매 복원 | `POST /subscriptions/store/restore` `{platform, purchase_token?, transaction_id?}` (PR #24), 403 = 다른 계정의 구매. 앱은 `RESTORE_PURCHASES` 메시지로 앱 껍데기가 처리(이 브랜치, 새 앱 빌드 필요) |
| 해지 | `POST /subscriptions/cancel` (`store_cancel_required` 면 스토어로 안내) |
| 프로모 | `POST /subscriptions/redeem-promo` |

**상태**: 로그인 전, 무료, 체험 중(남은 일수), Pro, Pro+, 해지 예약됨(만료일까지 유지), 스토어 구독(웹에서 바꿀 수 없음 안내), 결제 준비 중, 결제 실패, 체험 이미 씀, 결제 완료.

**법적·정책 요소** (필수, 법률·스토어 정책 확인 필요)
- 구독 버튼 가까이: 가격, 결제 주기, 자동 갱신, 언제든 해지 가능, 체험이 끝나면 청구되는 날짜와 금액 (App Store 심사 지침 3.1.2, Google Play 구독 정책).
- 약관, 개인정보처리방침, 환불 정책 링크.
- 한국 이용자 결제: 전자상거래법상 사업자 정보 표시(상호, 대표자, 사업자등록번호, 통신판매업 신고번호, 주소, 연락처). 지금 사이트에 이 정보가 없습니다(열린 질문 4).
- EU·영국 이용자: 디지털 콘텐츠 즉시 제공에 따른 청약 철회권 안내.
- 앱 안에서는 스토어 결제만 안내(앱 밖 결제 안내 제한).

---

## 4. 설정 `/settings` (본문만)

`/v2` 의 "요금제 관리·해지"가 여기로 보냅니다(`bridge.ts` manage). `/settings/glossary` 는 `/v2` 계산법 화면이, `/settings/referral` 은 `/v2` 콘솔의 초대 칸이 대신합니다.

**지금 들어 있는 것**: 관심 나라(추가·삭제·플랜 한도·비활성), 나라별 빠른/확인 알림, 언어, 테마, 푸시 켜기, 기준 나라(KScore 기준), 최소 KScore 슬라이더, 주제 필터, 조용한 시간, 마케팅 메일 동의, 플랜(상태·다음 결제일·만료일·스토어 관리 링크·플랜 바꾸기), 친구 초대, 고객지원(용어집·문의 메일·피드백·개발자 API 문서), 계정(프로필·닉네임·소개), 커뮤니티(내 글), 약관·개인정보, 로그아웃, 계정 삭제.

**PRD 와 결정 기준으로 정리**
- 알림·메일·조용한 시간·주제 숨기기는 `/v2` 콘솔이 맡습니다(PR #38 이 계정에 연결 중). 두 곳에 같은 설정이 있으면 서로 다른 값을 보여 줄 위험이 있으니, 새 설정 페이지에는 **계정·플랜·법적 항목만** 남기는 것을 권합니다(열린 질문 2).
- 최소 KScore 슬라이더와 기준 나라는 새 알림 기준(독립 출처 3곳, 하루 5건)과 맞지 않습니다. 남길지 결정 필요.
- 커뮤니티 "내 글"은 커뮤니티를 내리면 함께 뺍니다(12/13 결정).
- 매일판 켜기(PR #29)는 `/v2` 콘솔 스위치에 이미 연결됨.
- Pro+ 후원자 명단 공개 설정(PR #26)은 `/v2` 요금제 화면 후원자 칸에 연결됨. 설정에도 둘지 디자인 세션 판단.

**남겨야 할 것과 데이터**
| 내용 | API |
| --- | --- |
| 프로필 | `GET/PATCH /me` |
| 플랜과 결제 상태 | `GET /subscriptions/my` |
| 해지 | `POST /subscriptions/cancel`, 스토어 구독은 Google Play / App Store 관리 링크 |
| 구매 복원 | 3장과 같음 |
| 언어·시간대 | `/v2` 와 같은 값 (PR #38 담당) |
| 마케팅 메일 동의 | `PATCH /me/preferences` |
| 계정 삭제 | Firebase 계정 삭제 + 서버 정리(푸시 토큰, 관심 지역 포함) |
| 문의·피드백 | 문의 메일(`lib/legal-data.ts` 의 `CONTACT_EMAIL`), `POST /auth/feedback` |

**상태**: 로그인 전(로그인 요청 화면), 무료/체험/Pro/Pro+, 해지 예약, 스토어 구독, 삭제 확인 2단계, 삭제 완료.

**법적·정책 요소**
- 계정 삭제는 앱 안에서 찾기 쉬워야 함(Google Play, App Store 정책). 삭제 전 확인과 되돌릴 수 없다는 안내, 구독은 따로 해지해야 한다는 안내(스토어 구독은 계정 삭제로 끝나지 않음).
- 약관, 개인정보처리방침, 환불 정책 링크.
- 마케팅 수신 동의는 따로 받고 언제든 끌 수 있어야 함.

---

## 5. 알림함 `/notifications`

`/v2` 에 알림함이 생길 때까지 유지(12/13 결정).

**지금 보여 주는 것**: 받은 알림 목록(제목, 본문, 시각, 읽음 여부), 모두 읽음, 알림마다 좋아요/싫어요 피드백, 누르면 이슈 상세로 이동, 빈 화면.

**PRD 기준**
- 알림 종류: `verified`(독립 출처 3곳 이상)와 `fast`(확인 전, 틀릴 수 있음, 직접 켠 사람만. 12/13 결정). 두 종류가 한눈에 구분돼야 함.
- 알림에서 원문으로 바로 가기(PRD 7장 "알림→원문").
- 하루 상한(무료 5건)과 같은 사건 중복 없음은 서버가 지킴. 화면에는 "오늘 N건 중 M건" 같은 표시가 필요한지 디자인 세션 판단.
- "마지막 방문 이후 바뀐 것"(PR #22 `GET /changes/since`)을 알림함 위에 둘지 검토. `/v2` 는 브리핑 칸에 이미 붙어 있음.

**데이터**: `GET /me/notifications?limit=&offset=` (`id`, `type`, `cluster_id`, `title`, `body`, `is_read`, `feedback`, `created_at`), `GET /me/notifications/unread-count`, `PATCH /me/notifications/{id}/read`, `PATCH /me/notifications/read-all`, `PATCH /me/notifications/{id}/feedback`.

**상태**: 로그인 전, 알림 없음, 푸시 꺼짐(켜는 곳 안내), 로딩, 오류, 이슈가 정리돼 열 수 없는 알림.
**진입 경로**: 푸시 알림, 앱 아이콘 배지, `/v2` (지금은 연결 없음, 넣을 위치는 디자인 세션 판단).

---

## 6. 주간 리포트 `/reports/weekly` (Pro+)

유지 결정(메일 링크).

**지금 보여 주는 것**: 주 시작·끝, 기준 나라, 주요 이슈, 긴장도 요약(현재, 지난주, 변화량 숫자), 전체 사건 수, 한 줄 요약, PDF 내려받기, Pro+ 잠금.

**PRD 기준으로 바뀌어야 할 것**
- 긴장도 요약의 숫자(`tension_summary.current/previous/delta`)는 쓰지 않음. 대신 30일 동안 크게 움직인 나라(악화 3, 완화 3, 순위로만). PR #29 의 주간 메일이 같은 칸을 이미 만듦(`build_rank` 재사용).
- 이번 주 정정 칸(PR #22 기준).
- 이슈마다 출처 수와 확인 라벨.
- PRD 에서 주간 리포트는 Pro+ 혜택(지금 그대로).

**데이터**: `GET /impact/weekly-report` (`week_start`, `week_end`, `home_country`, `top_issues`, `total_events`, `highlight`, `generated_at`; `tension_summary` 는 쓰지 않음), `GET /impact/weekly-pdf` (`url`, `week`, `available`), 순위는 `GET /tension/rank`.
**상태**: Pro+ 아님(잠금과 혜택 안내), 이번 주 리포트 아직 없음, PDF 없음, 로딩, 오류.
**법적 요소**: 사진·자료 출처 표기, AI 요약 표시.

---

## 7. 약관류 `/terms`, `/privacy`, `/refund`, `/account-deletion`

모두 유지. 내용은 `frontend/lib/legal-data.ts` (ko/en)에 있고, 계정 삭제 안내는 i18n 키(`account_deletion_*`)에 있습니다. 디자인 세션은 읽기 좋은 문서 화면 하나를 만들어 넷이 같이 쓰면 됩니다.

**지금 들어 있는 것**
- 이용약관 12조: 목적, 정의, 서비스 제공과 변경, 이용계약, 회원 의무와 금지행위, 제공자 의무, 유료서비스와 결제, 책임 제한, 분쟁 해결, 준거법과 관할, 탈퇴와 계정 삭제, 미성년자 보호.
- 개인정보처리방침 13항: 수집 항목, 목적, 보유 기간, 제3자 제공, 처리 위탁, 이용자 권리, 쿠키, 안전성 조치, 보호책임자, 고지 의무, 아동 보호, 해외 이전, 비회원 주간 브리프 구독.
- 환불 정책 6항: 개요, 구독 취소, 환불 요청, 환불 불가, 플랜 변경, 문의.
- 계정 삭제 안내(로그인 없이 열림, Play 정책): 앱에서 지우는 법, 메일로 요청하는 법, 지워지는 데이터.

**명세 쪽에서 필요한 것** (법률 확인 필요, 내용 수정은 이 명세 범위 밖)
- 시행일과 마지막 수정일 표시. 지금 없음.
- 개정 이력 또는 이전 판 보기. 서버에 판 관리가 이미 있음: `GET /terms/current`, `GET /terms/{type}/{version}`, `POST /terms/consent`. 지금 화면은 이걸 쓰지 않고 파일 내용을 그대로 보여 줌.
- 목차와 조항 바로가기(긴 문서).
- 언어 전환(ko/en)과 "번역본과 원문이 다르면 무엇이 우선인지" 표시.
- 사업자 정보(3장과 같음).
- 개인정보: EU·영국 이용자를 받으므로 처리 근거, 이용자 권리, 연락처가 GDPR 기준으로 충분한지 확인. 분석 쿠키(Google Analytics)를 쓰므로 쿠키 동의 배너가 필요한지 확인.
- 데이터 출처 고지: UCDP(CC-BY 4.0), NASA 이미지, GDELT 등. 지금 계산법 화면에 일부만 있음. 약관 또는 계산법 화면 중 한 곳에 모으는 것을 권함.
- 새 기능 반영: Pro+ 후원자 명단 공개(본인 동의, PR #26), 독자 출처 추가·신고(PR #27, 제출자 닉네임 처리), 매일판 메일(PR #29), 친구 추천 보상(3명마다 Pro 1개월, PR #25), 지표 수집(메일 열람 추적 이미지, PR #28). 개인정보처리방침의 수집 항목·목적에 들어가야 할 수 있음.

**진입 경로**: `/v2` 아래쪽 링크(`/terms`, `/privacy` 는 시안에 있음, `/refund` 와 `/account-deletion` 은 시안에 없음), 결제 화면, 가입 시 동의, 설정, 메일 꼬리말, Play 스토어 등록 정보(계정 삭제 주소).

---

## 8. 메일 링크 페이지

메일 안의 링크가 도착하는 곳입니다. 모두 유지합니다. 메일 디자인 자체는 메일 개편 큐에서 따로 다룹니다.

| 주소 | 하는 일 | API | 상태 |
| --- | --- | --- | --- |
| `/brief` | 비회원 나라별 주간 브리프 구독(이메일, 나라, 언어). 이중 확인 | `POST /briefs/subscribe` | 입력, 보냄(확인 메일 확인 안내), 이미 구독, 잘못된 이메일, 오류 |
| `/brief/confirm?token=` | 확인 메일 링크. 여는 순간 구독 활성 | `GET /briefs/confirm?token=` | 확인됨, 잘못되거나 만료된 링크 |
| `/brief/unsubscribe?token=` | 브리프 수신 거부. 메일 앱의 링크 미리 열기로 끊기지 않게 버튼을 눌러야 해지 | `GET/POST /briefs/unsubscribe` | 확인 전, 해지됨, 잘못된 링크 |
| `/unsubscribe?token=` | 회원 주간 메일 수신 거부, 받는 언어 바꾸기 | `GET/POST /newsletter/unsubscribe`, `GET/POST /newsletter/lang` | 확인 전, 해지됨, 언어 바뀜, 잘못된 링크 |
| `/newsletter` | 지난 주간 메일 모아 보기 | `GET /newsletter/archive`, `GET /newsletter/archive/{id}`, `GET /newsletter/sample` | 목록, 빈 목록, 오류 |
| `/weekly/[week]?lang=` | 주간 메일 웹판("브라우저로 보기", 다른 언어판). 서버가 메일과 같은 HTML 을 그림 | `GET /newsletter/weekly/{week}?lang=` | 있음, 없는 주(404) |
| `/newsletter/daily/unsubscribe?u=&t=` | 매일판 수신 거부(PR #29). GET 은 확인 화면, POST 는 메일 앱 한 번 누르기 해지(RFC 8058). 서버가 직접 그리는 화면 | 서버 | 확인 전, 해지됨, 잘못된 링크 |

**법적 요소**
- 수신 거부는 로그인 없이, 한두 번 누르기로 끝나야 함(CAN-SPAM, 정보통신망법, Gmail·Yahoo 대량 발신 기준의 한 번 누르기 해지).
- 메일 꼬리말과 웹판에 발신자 정보와 수신 거부 링크.
- `/weekly/[week]` 와 매일판 해지 화면은 서버가 HTML 을 만듭니다. 디자인을 바꾸려면 `worker/weekly/render.py`, `worker/daily/` 쪽 템플릿을 같이 고쳐야 합니다.
- 메일 열람 추적 이미지(PR #28 `GET /metrics/weekly/{week}/open.gif`)를 넣으면 개인정보처리방침에 적어야 할 수 있음.

---

## 9. 그 밖에 남는 화면

| 화면 | 내용 | 메모 |
| --- | --- | --- |
| `/api-docs` | 공개 API 문서(개발자용) | PRD 에서 API 는 Team·기관 나중 단계. 지금 문서를 그대로 둘지, "문의" 안내만 둘지 결정 필요 |
| 404, 오류 화면 (`not-found.tsx`, `error.tsx`, `(main)/error.tsx`) | 없는 주소, 화면 오류 | 새 디자인 필요. 오류 화면에는 "다시 시도"와 `/v2` 로 가는 길 |
| 공유 이미지 `/issues/[id]/og`, `/issues/country/[code]/og` | 링크 미리보기 이미지 | 1장 참고. 시안의 이야기별 공유 이미지와 같은 계열로 |
| 오프라인 화면 `public/offline.html` | PWA 오프라인 | 새 디자인 필요(작음) |
| 관리자 `/admin/*` | 운영 도구 | 디자인 대상 아님. 새 화면 `/admin/verification`(독자 신고 검토)이 이 브랜치에 추가됨 |

---

## 10. 사라지는 화면 (참고)

- `/v2` 가 대신: `/home`, `/map`, `/tension`, `/feed`, `/search`, `/login`, `/onboarding`, `/settings/glossary`, `/settings/referral`.
- 전환 때 내림: `/community` 와 하위 화면(12/12 결정 "자유 댓글 없음"). 고정 공지 API `GET /community/pinned-notices` 는 `/v2` 가 쓰므로 남김.
- 루트 `/` 는 전환 배포 때 `/v2` 로 돌립니다(이 브랜치에 스위치로 준비).

---

## 11. 진입 경로 한눈에

```
/v2 공유 시트 -> /issues/{id}?ref=share
/v2 요금제 (앱·토스) -> /upgrade?plan=&cycle=&source=v2
/v2 요금제 관리·해지 -> /settings
/v2 아래쪽 링크 -> /terms, /privacy
푸시 알림 -> /issues/{cluster_id}
주간 메일 -> /weekly/{week}, /unsubscribe, /issues/{id}, /issues/country/{cc}
매일판 메일 -> /newsletter/daily/unsubscribe, /issues/{id}
브리프 메일 -> /brief/confirm, /brief/unsubscribe
Play 스토어 등록 정보 -> /account-deletion, /privacy
```

`/v2` 에서 아직 연결이 없는 곳: 나라 페이지, 알림함, 주간 리포트, 환불 정책, 계정 삭제 안내. 어디에 입구를 둘지는 디자인 세션이 정합니다.

---

## 12. 열린 질문 (결정 필요)

1. **KScore(0~10) 표시**: 새 디자인의 이슈 상세·알림 설정에서 뺄지. 12/13 결정은 옛 화면 기준 "그대로 둠"이었습니다. 새 원칙(숫자 점수 없음)과 맞추려면 빼는 것이 자연스럽습니다.
2. **설정 범위**: 알림·메일 설정을 `/v2` 콘솔에만 두고 `/settings` 는 계정·플랜·법적 항목만 남길지.
3. **기사 본문 전문 보기**: 이슈 상세에서 뺄지(권장: 빼고 발췌와 원문 링크만).
4. **사업자 정보 표시**: 한국 결제를 받으려면 필요할 수 있음. 넣을 정보(상호, 사업자등록번호 등)는 사용자만 알 수 있음.
5. **쿠키 동의 배너**: EU·영국 이용자와 Google Analytics 때문에 필요한지(법률 확인).
6. **`/api-docs`**: 그대로 둘지, 문의 안내로 줄일지.
