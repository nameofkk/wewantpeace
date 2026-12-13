"use client";

/**
 * 앱(휴대폰) 안에서 열렸을 때만: 홈 화면 위젯·다이내믹 아일랜드에 팔로우 나라와 언어를 넘긴다.
 *
 * - 보내는 것: WIDGET_SYNC { countries, lang, authToken? }
 *   countries 는 관심 국가(myCountries). 로그인했으면 (main) 레이아웃의 CountrySync 가
 *   서버의 내 지역(/me/areas) 값으로 이미 덮어 두므로 여기서 다시 부르지 않는다.
 *   authToken 은 다이내믹 아일랜드 토큰을 서버에 맡길 때만 쓰고 앱이 저장하지 않는다.
 * - 언제: 처음 열 때, 팔로우·언어가 바뀔 때, 앱이 다시 보내 달라고 할 때(REQUEST_WIDGET_SYNC).
 * 웹 브라우저에서는 아무것도 하지 않는다. 받는 쪽: mobile/src/services/widgets.ts
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import { useAppStore } from "@/lib/store";
import { useAuth, getIdToken } from "@/lib/auth";

const CODE = /^[A-Z]{2}$/;

function inApp(): boolean {
  return typeof window !== "undefined" && !!(window.__REACT_NATIVE__ || window.ReactNativeWebView);
}

function post(type: string, payload: unknown) {
  if (window.__nativeBridge) window.__nativeBridge.postToNative(type, payload);
  else window.ReactNativeWebView?.postMessage(JSON.stringify({ type, payload }));
}

export default function NativeWidgetSync() {
  // 서버 렌더링과 어긋나지 않게, 앱 안인지는 화면이 뜬 뒤에 확인한다
  const [app, setApp] = useState(false);
  useEffect(() => setApp(inApp()), []);
  return app ? <WidgetSync /> : null;
}

function WidgetSync() {
  const lang = useAppStore((s) => s.lang);
  const myCountries = useAppStore((s) => s.myCountries);
  // 로그인·로그아웃 때 토큰을 새로 넘기려고 user 를 본다
  const { user } = useAuth();

  // 내용이 같은 목록이면 다시 보내지 않게 문자열 키로 묶는다
  const key = useMemo(
    () => [...new Set((myCountries || []).map((c) => String(c).toUpperCase()).filter((c) => CODE.test(c)))].slice(0, 5).join(","),
    [myCountries],
  );

  const sync = useCallback(async () => {
    let authToken: string | undefined;
    try {
      authToken = (await getIdToken()) || undefined;
    } catch {
      authToken = undefined;
    }
    post("WIDGET_SYNC", { countries: key ? key.split(",") : [], lang: lang === "ko" ? "ko" : "en", authToken });
  }, [key, lang]);

  const uid = user?.uid ?? null;
  useEffect(() => {
    sync();
  }, [sync, uid]);

  useEffect(() => {
    const onMsg = (e: Event) => {
      if ((e as CustomEvent).detail?.type === "REQUEST_WIDGET_SYNC") sync();
    };
    window.addEventListener("nativeMessage", onMsg);
    return () => window.removeEventListener("nativeMessage", onMsg);
  }, [sync]);

  return null;
}
