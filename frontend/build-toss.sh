#!/bin/sh
set -e

# 토스 미니앱(앱인토스) 묶음 만들기: frontend 폴더에서 `npm run build:toss` → wewantpeace.ait
# 화면은 웹과 같은 새 캐빈(NEXT_PUBLIC_V2_HOME=1). 토스 전용 차이는 lib/v2/toss.ts, app/layout.tsx(확대 막기·옛 주소 옮기기),
# app/page.tsx(/ 에서 캐빈), apps-in-toss.config.ts(토스 뒤로가기 끔, SDK 3.x 설정).
# 올리기: npx ait deploy --api-key <토스 콘솔 API 키> (키는 저장소에 두지 않는다)

# ── 토스 미니앱 빌드 환경변수 ──
export NEXT_PUBLIC_IS_TOSS_MINIAPP=true
export NEXT_PUBLIC_V2_HOME=1
export NEXT_PUBLIC_API_URL=https://backend-production-3af7.up.railway.app
export NEXT_PUBLIC_SITE_URL=https://www.wewantpeace.live

# Firebase (railway-frontend.json과 동일)
export NEXT_PUBLIC_FIREBASE_API_KEY=AIzaSyBlJf58F_C9hkIry1eEV185-S1EQZmt2ps
export NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=auth.wewantpeace.live
export NEXT_PUBLIC_FIREBASE_PROJECT_ID=wewantpeace-14660
export NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=wewantpeace-14660.firebasestorage.app
export NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=736999139205
export NEXT_PUBLIC_FIREBASE_APP_ID=1:736999139205:web:50b36428d7a3fc25e806ec
export NEXT_PUBLIC_FIREBASE_MEASUREMENT_ID=G-60XVQW25QY

# 정적 묶음에 못 들어가는 것(동적 라우트의 page, 서버 라우트, 미들웨어)을 잠시 치울 목록.
# 이름 앞에 _ 를 붙이고 .bak 을 달아 두었다가 빌드가 끝나거나 실패해도 되돌린다 (아래 trap).
# 토스에서 이슈·나라 상세는 캐빈 안 태블릿으로 열려서 이 페이지들이 필요 없다. 관리 화면(app/admin)·단축 링크(app/r)도 토스에선 안 쓴다.
MOVE="
app/(main)/issues/[id]/page.tsx
app/(main)/issues/[id]/loading.tsx
app/(main)/issues/[id]/og
app/(main)/issues/country/[code]/page.tsx
app/(main)/issues/country/[code]/og
app/(main)/community/[postId]/page.tsx
app/(main)/community/[postId]/edit
app/m/[slug]/page.tsx
app/trip/[slug]/page.tsx
app/r/[code]/route.ts
app/admin
app/weekly/[week]
app/sitemap.ts
middleware.ts
"

stash() {
  echo "$MOVE" | while IFS= read -r f; do
    [ -n "$f" ] || continue
    [ -e "$f" ] || continue
    mv "$f" "$(dirname "$f")/_$(basename "$f").bak"
  done
}

restore() {
  echo "$MOVE" | while IFS= read -r f; do
    [ -n "$f" ] || continue
    b="$(dirname "$f")/_$(basename "$f").bak"
    [ -e "$b" ] && mv "$b" "$f"
  done
  # config 복원 (git에서)
  git checkout -- next.config.js
}
trap restore EXIT

# 1) config 교체
cp next.config.toss.js next.config.js

# 2) 정적 묶음에 못 들어가는 것 치우기
stash

# 3) 웹 빌드: .next-toss 에 정적 파일(index.html 등). 옛 결과물이 섞이지 않게 매번 지우고 새로 만든다
rm -rf .next-toss
npx next build

# 4) 묶기: SDK 3.x 의 ait build 는 웹 빌드를 하지 않고 apps-in-toss.config.ts 의 webBundleDir(.next-toss)을
#    그대로 wewantpeace.ait 에 담는다
npx ait build
