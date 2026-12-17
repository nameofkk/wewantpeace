# 첫 진입 덮개(불러오는 중) 새 디자인 지시문 (2026-12-17)

요청서: `docs/handoff-loading-1217.md` (브랜치 `claude/project-thread-gu7ayr`)
시안: `design/prototype/wait.html` (브랜치 `claude/redesign-v2`). 브라우저로 열면 아래 조작판으로 단계·실패·언어·움직임 줄이기·걷힘을 볼 수 있습니다.
주소로 바로 보기: `wait.html?lang=ar&stage=build`, `?err=1`, `?rm=1`(움직임 줄이기), `?play=1`(실제 순서대로 재생), `?ui=0`(조작판 숨김).

## 1. 무엇이 바뀌나

옛 덮개는 검은 바탕에 문구 한 줄이었습니다. 새 덮개는 이렇게 보입니다.

- 어두운 캐빈 벽에 **셔터가 닫힌 팔각 창** 하나. 로고와 같은 팔각형입니다.
- 창 아래 벽에 **표시등 판**. 네 칸(소식·지도·캐빈·지구)이 실제 준비 단계(`data-stage`)를 따라 켜집니다.
  - 지금 받는 칸은 흰 불이 숨 쉬듯 깜빡이고, 끝난 칸은 초록 불로 바뀝니다.
  - 실패하면 그 칸이 주황 불로 멈춥니다.
- 그 밑에 지금 문구(`WAIT_TXT`)와 가는 흐르는 선이 있습니다.
- 준비가 끝나면 네 칸이 모두 초록으로 0.18초 켜집니다. 판과 문구가 내려앉으며 사라지고, 셔터가 양옆으로 열려 창 너머로 홈 화면이 보입니다. 이어서 창을 지나 들어가듯 창이 커지며 사라집니다. 전체 1.28초입니다.
- 홈의 가가린 인용 연출은 지금처럼 `phase === "ready"` 때 시작합니다. 그래서 열리는 창 너머로 인용이 시작되는 것이 보입니다.

레퍼런스는 NASA 국제우주정거장 큐폴라 창 사진입니다(iss038e013587, iss042e227564, s130e009694, 모두 퍼블릭 도메인).
- 검은 창살과 줄지은 볼트
- 밝은 회색 계단형 테두리와 접시머리 나사
- 붉은 밀봉선, 주황 표식, 흰 창 번호 스티커, 벨크로, 부품 라벨

표시등 색은 아폴로 DSKY 관례를 따랐습니다(받는 중 흰 불, 정상 초록, 주의 주황).

## 2. 요청서 조건 대조

| 조건 | 어떻게 지켰나 |
|---|---|
| 혼자 그려질 것 (앱 CSS·웹 글꼴 없이) | 인라인 CSS와 인라인 SVG만 씁니다. 글꼴은 system-ui 계열입니다. 바깥 파일 요청이 0건입니다. |
| 크기 | 운영으로 옮길 CSS 12.8KB(gzip 4.5KB), 마크업 15.3KB(gzip 3.7KB), 합계 gzip 약 8.1KB. 대부분이 창틀 그림(볼트 48개, 각인, 라벨)입니다. |
| 움직임은 transform·opacity 만 | 표시등 깜빡임, 흐르는 선, 유리 반사, 셔터, 창 통과 모두 transform·opacity 만 씁니다. build 때 페이지가 1초 멈춰도 흐르는 선과 반사는 브라우저가 따로 돌립니다(시안의 `?play=1` 이 1초 멈춤을 흉내 냅니다). |
| 가짜 퍼센트 없음 | 숫자를 쓰지 않습니다. 실제 단계 네 개만 표시등으로 보여 줍니다. |
| 실패 상태 | `.err` 클래스가 붙으면 멈춘 칸이 주황 불이 되고, 흐르는 선을 숨기고, 문구와 "다시 시도" 단추(`WAIT_TXT[l][1]`, `[2]`)가 나옵니다. 단추는 44px 이상입니다. |
| 10개 언어, 아랍어 오른쪽→왼쪽 | 표시등 글자 10개 언어가 들어 있습니다. 아랍어는 판과 문구를 rtl 로, 흐르는 선도 반대로 흐릅니다. 한중일은 대문자 없이 조금 크게 씁니다. |
| 움직임 줄이기 | 켜짐 깜빡임, 반사 흐름, 흐르는 선, 셔터 열림, 창 통과를 끄고 0.2초 사라지기만 합니다. 받는 칸은 흰 불 그대로라 끝난 초록과 구분됩니다. |
| 걷힘: 클래스 붙이고 끝나면 없애기 | `done` → 0.18초 뒤 `out` 클래스 → 1.3초 뒤(또는 창의 transitionend) 덮개를 없앱니다. 아래 4장 참고. |
| 가운데 정렬 | 창·판·문구·선을 한 묶음으로 화면 가운데 둡니다. 12가지 크기 검사에서 가운데 어긋남 0건입니다. |

신혁님 캡처에서 문구가 왼쪽으로 치우쳐 보인 건 덮개 문제가 아니었습니다. 운영 사이트를 1590px 로 열어 재 보니 문구 가운데가 795px(화면 가운데)였습니다. 캡처 당시 브라우저 옆 패널(약 330px)이 열려 있어 보이는 영역이 줄었던 것으로 보입니다.

## 3. 옮기는 방법 (frontend/components/v2/V2App.tsx)

### 3-1. CSS

`wait.html` 의 `<style id="v2w-css">` 안 내용을 `WAIT_CSS` 로 바꿉니다.
- 맨 끝 "운영에서는 waitLangCss 가 만든다: 이 묶음은 옮기지 말 것" 아래 세 줄은 빼고, 지금처럼 `${waitLangCss(UI_LANGS, "v2-wait")}` 를 뒤에 붙입니다.
- 첫 줄 `html:has(#v2root) #__splash...` 는 지금 것과 같습니다.
- 글자 그대로 넣는 지금 방식(`dangerouslySetInnerHTML`)을 유지합니다. CSS 안에 `"` 와 `>` 가 있습니다.

### 3-2. 마크업

`wait.html` 의 `<div class="v2-wait">` 안에서 창 묶음(`<div class="v2w-win">` 전체)과 표시등 판(`<div class="v2w-pan">` 전체)은 사용자 데이터가 없는 고정 그림입니다.
- JSX 로 한 줄씩 옮기면 SVG 속성 이름(fill-rule, stroke-width 등)을 바꾸다 틀리기 쉽습니다. 그래서 문자열 상수 `WAIT_ART` 로 두고 한 번에 넣기를 권합니다.

```tsx
const WAIT_ART = `<div class="v2w-win" aria-hidden="true">…wait.html 그대로…</div><div class="v2w-pan" aria-hidden="true">…그대로…</div>`;

const [lifted, setLifted] = useState(false);
…
{!lifted && (
  <div ref={wait} className={`v2-wait${phase === "error" ? " err" : ""}`} role="status" aria-live="polite" data-stage="start">
    <div style={{ display: "contents" }} dangerouslySetInnerHTML={{ __html: WAIT_ART }} />
    <p className="v2w-t">
      {UI_LANGS.map((l) => (
        <span key={l} data-l={l} lang={l}>
          {WAIT_TXT[l][T]}
          {T === 1 && (
            <button type="button" onClick={() => setAttempt((a) => a + 1)}>
              {WAIT_TXT[l][2]}
            </button>
          )}
        </span>
      ))}
    </p>
    <i className="v2w-sw" aria-hidden="true" />
  </div>
)}
```

- `display: contents` 감싸개를 쓰면 창과 판이 덮개의 세로 줄(flex) 안에 그대로 놓입니다. 감싸개 없이 `v2w-win`, `v2w-pan` 을 각각 `dangerouslySetInnerHTML` 로 넣어도 됩니다.
- 언어별 `<span>` 을 이제 `<p class="v2w-t">` 로 감쌉니다(문구 줄 간격·가운데 정렬·아랍어 방향이 여기에 걸려 있습니다).
- 문구 한 줄만 낭독되도록 창과 판에는 `aria-hidden` 이 붙어 있습니다.

## 4. 동작 연결 (V2App.tsx 에서 바꿀 곳 4군데)

1. **실패 클래스**: 위 JSX 처럼 `phase === "error"` 일 때 `err` 클래스를 붙입니다.
2. **다시 시도 때 단계 되돌리기**: `data-stage` 는 ref 로 바꾸는 속성이라 React 가 되돌려 주지 않습니다. 효과 안에서 `setPhase("loading")` 하는 곳에 `stage("start")` 를 같이 넣어 주세요. 안 하면 다시 시도할 때 멈췄던 칸부터 켜집니다.
3. **걷힘**: 지금은 `phase !== "ready"` 가 되는 순간 덮개가 사라집니다. 이걸 이렇게 바꿉니다.
   ```tsx
   useEffect(() => {
     if (phase !== "ready") return;
     const el = wait.current;
     if (!el) { setLifted(true); return; }
     el.setAttribute("data-stage", "done");               // 네 칸 모두 초록
     const t1 = setTimeout(() => el.classList.add("out"), 180);
     const t2 = setTimeout(() => setLifted(true), 180 + 1300); // 창 통과가 끝난 뒤 없앤다
     return () => { clearTimeout(t1); clearTimeout(t2); };
   }, [phase]);
   ```
   - `out` 이 붙는 순간 덮개 바탕이 투명해지고 누르기가 통과됩니다(`pointer-events:none`). 그래서 홈이 바로 반응합니다.
   - 움직임 줄이기 사용자는 CSS 가 0.2초 사라지기로 줄여 주므로 타이머는 그대로 둬도 됩니다.
4. **홈 인용 연출**: 지금처럼 `phase === "ready"` 효과에서 `__wwpGo()` 를 부르면 됩니다. 덮개 밑에서 인용이 시작되고, 열린 창 너머로 보입니다.

## 5. 검사

- `node design/prototype/check/run.js <이름> "" wait`: 12가지 크기(휴대폰 360·375×667·390·412, 태블릿 768·1024, 노트북 1280·1366·1440·1536, 데스크톱 1920·2560) × 10개 언어 × 단계 6개(start·data·build·scene·done·실패). 결과는 이 문서 끝에 적었습니다.
- 검사 항목: 글자 잘림, 짧은 라벨 줄바뀜, 겹침, 화면 밖, 옆 스크롤, 표시등 칸 글자 잘림, 창 묶음 가운데 어긋남, 다시 시도 단추 44px.

## 6. 시안 파일 구성 (참고)

- 창틀 그림은 `design/prototype/wait.html` 에 정적으로 들어 있습니다. 볼트·나사 자리와 칠 까짐·먼지 위치는 생성 스크립트로 한 번 계산해 붙였습니다(고정 시드라 매번 같음).
- 벽 그림은 창 상자 밖 화면 끝까지 그려집니다(`overflow:visible`). 덮개에 `overflow:hidden` 이 있어 스크롤은 생기지 않습니다.

## 7. 검사 결과 (2026-12-17)

`node design/prototype/check/run.js wait2 "" wait`: 12가지 크기 × 10개 언어 × 단계 6개 = 720가지, **문제 0건**.
걷힘 연출은 1280×800 에서 0.1~1.6초를 프레임별로 캡처해 확인했습니다(셔터 두 짝이 같은 속도로 열리고, 창 통과가 보이는 동안 커진 뒤 마지막에 사라짐).
