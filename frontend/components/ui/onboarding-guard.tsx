"use client";

import { useEffect, useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { useAuth, getFirebaseAuth } from "@/lib/auth";
import { markOnboardingDone } from "@/lib/utils";
import { SplashScreen } from "./splash-screen";
import { V2_HOME } from "@/lib/v2-home";

/** 공유 링크로 접근 가능한 경로들.
 * /brief 는 스레드 댓글·메일 확인 링크로 처음 들어오는 사람이 대부분이라
 * 온보딩으로 튕기면 구독 양식·구독 확인을 끝내 못 본다. 약관·개인정보도 같은 이유.
 * /unsubscribe 는 메일의 수신거부 링크 — 처음 여는 기기에서도 반드시 열려야 한다.
 * /trip/·/m/ 는 여행 공유·이 순간 공유 링크, /business 는 업무용 견적 문의 입구. 받는 사람 대부분이 처음 오는 사람이다.
 * /upgrade/success 는 결제(Dodo)를 마치고 돌아오는 곳. 새 화면(/v2)만 써 온 사람은 옛 온보딩 기록이 없어서,
 * 여기서 튕기면 캐빈 영수증으로 돌아가지 못한다. */
const SHAREABLE_PATHS = ["/issues/", "/feed", "/map", "/tension", "/brief", "/privacy", "/terms", "/unsubscribe", "/newsletter", "/trip/", "/m/", "/business", "/upgrade/success"];

function isShareablePage(pathname: string): boolean {
  return SHAREABLE_PATHS.some((p) => pathname.startsWith(p));
}

/** 개편 화면 미리보기(/v2): 자체 소개·안내(투어)가 있어서 옛 온보딩으로 보내지 않는다. */
function isV2Page(pathname: string): boolean {
  return pathname === "/v2" || pathname.startsWith("/v2/");
}

/**
 * 온보딩 완료 여부를 localStorage로 체크하여
 * 미완료 시 /onboarding으로 리다이렉트.
 * 단, 공유 페이지로 진입한 경우 리다이렉트를 스킵하고 콘텐츠를 먼저 보여줌.
 * 스플래시 화면을 오버레이로 표시하여 children은 항상 렌더링 (데이터 prefetch 가능).
 */
export function OnboardingGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { loading: authLoading } = useAuth();
  const [checked, setChecked] = useState(false);
  const [splashVisible, setSplashVisible] = useState(true);
  const mountTime = useRef(Date.now());

  // SSR 온보딩: 콘텐츠가 이미 HTML에 있으므로 React 스플래시 즉시 비활성화 (auth 대기 불필요)
  useEffect(() => {
    const p = window.location.pathname;
    if (p === "/" || p === "/onboarding" || isV2Page(p)) {
      setSplashVisible(false);
    }
  }, []);

  useEffect(() => {
    const done = localStorage.getItem("onboarding_done");
    const pathname = window.location.pathname;
    // middleware rewrite: `/`에서 onboarding 콘텐츠를 SSR로 제공하므로 `/`도 온보딩 페이지로 인식
    const isOnboardingPage = pathname === "/onboarding" || pathname === "/";
    const isAdminPage = pathname.startsWith("/admin");

    // onboarding_done → 쿠키 동기화 (middleware SSR 최적화용)
    if (done) {
      markOnboardingDone();
    }

    // 로그인 상태면 온보딩 자동 완료 처리 (이중 리다이렉트 방지)
    const auth = getFirebaseAuth();
    const isLoggedIn =
      !!localStorage.getItem("dev_uid") || !!auth?.currentUser;
    if (!done && isLoggedIn) {
      markOnboardingDone();
      setChecked(true);
      return;
    }

    // 공유 페이지: 온보딩 미완료여도 리다이렉트 스킵, 플래그만 세팅
    if (!done && isShareablePage(pathname) && !isOnboardingPage) {
      sessionStorage.setItem("wwp_share_entry", "true");
      sessionStorage.setItem("wwp_return_url", pathname + window.location.search);
      setChecked(true);
      return;
    }

    // 첫 화면 전환(캐빈이 /) 뒤에는 옛 온보딩이 은퇴한다(/onboarding 은 / 로 이동, lib/v2-retired.ts).
    // 캐빈만 써 온 사람은 onboarding_done 이 없으니, 여기서 보내면 /refund·/upgrade 같은 남는 페이지가 첫 화면으로 튕긴다
    if (!done && !isOnboardingPage && !isAdminPage && !isV2Page(pathname) && !V2_HOME) {
      router.replace("/onboarding");
    }
    setChecked(true);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // 마운트 시 1회만 실행

  // 온보딩 체크 + auth 로딩 완료 시 스플래시 해제
  useEffect(() => {
    if (!checked || authLoading) return;

    const pathname = window.location.pathname;
    const isOnboardingSSR = pathname === "/" || pathname === "/onboarding";
    const elapsed = Date.now() - mountTime.current;
    // SSR 온보딩: 콘텐츠가 이미 HTML에 있으므로 스플래시 즉시 해제
    const minTime = isOnboardingSSR ? 0 : 800;
    const remaining = Math.max(0, minTime - elapsed);

    const timer = setTimeout(() => setSplashVisible(false), remaining);
    return () => clearTimeout(timer);
  }, [checked, authLoading]);

  // 안전 타임아웃: auth 로딩이 3초 이상 걸리면 강제 해제
  useEffect(() => {
    const timer = setTimeout(() => setSplashVisible(false), 3000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <>
      {/* 첫 화면 전환 뒤(새 디자인)에는 옛 스플래시를 그리지 않는다. 서버가 보이는 상태로 그려 보내서, 새 화면 앞에 옛 로고가 잠깐 보였다 */}
      {!V2_HOME && <SplashScreen visible={splashVisible} />}
      {children}
    </>
  );
}
