"use client";

/**
 * 남는 페이지(약관·개인정보·환불·계정 삭제·404·오류·주간 브리프·메일 해지·지난 메일)를 새 디자인으로 그리는 껍데기 (지시문 5-1).
 *
 * 화면은 디자인 시안 design/prototype/pages.html 을 그대로 옮긴 public/v2/pages.js·pages.css 가 그린다
 * (scripts/sync_v2.py → sync_v2_pages.py 가 만든다. 디자인 수정은 시안에서).
 * 여기서는 어느 페이지인지와 실제 글·연락처(lib/v2/pages-data.ts), 로그인 상태용 WWP_API 를 넘기고 시작만 한다.
 * 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜졌을 때만 쓰인다. 꺼지면 옛 페이지 그대로.
 */
import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";
import { WWP_API } from "@/lib/v2/bridge";
import { trackEvent } from "@/lib/analytics";
import { pageInput, type V2PageInput, type V2PageKey } from "@/lib/v2/pages-data";

declare global {
  interface Window {
    WWP_PAGE?: V2PageInput;
    __wwpPages?: (root: HTMLElement) => void;
    __WWP_PAGES_FONTS?: string[];
    __wwpPagesAt?: string;
  }
}

// 바뀌면 브라우저 캐시를 새로 받도록 (sync_v2.py 로 다시 만들 때 함께 올린다)
const V = "1";

// 옛 화면의 로딩 스플래시는 숨긴다 (시안 페이지는 바로 그려진다)
const WAIT_CSS = "html:has(#wwpPages) #__splash,html:has(#wwpPages) #react-splash{display:none!important}";

function loadScript(src: string): Promise<void> {
  return new Promise((ok, bad) => {
    const el = document.createElement("script");
    el.src = src;
    el.async = false;
    el.onload = () => ok();
    el.onerror = () => bad(new Error(`load ${src}`));
    document.head.appendChild(el);
  });
}

export function V2Pages({ k, a, errRef, retry }: { k: V2PageKey; a?: string; errRef?: string; retry?: () => void }) {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // 시안 스크립트는 문서마다 한 번만 시작한다 (전역 이벤트를 붙인다)
    if (window.__wwpPagesAt) return;
    window.__wwpPagesAt = location.pathname;
    const lang = document.documentElement.dataset.lang || "en";
    window.WWP_PAGE = pageInput(k, lang, {
      a,
      ref: errRef,
      retry,
      track: (name, props) => void trackEvent(name, props),
    });
    window.WWP_API = WWP_API;
    const fonts = () => {
      for (const f of window.__WWP_PAGES_FONTS || []) {
        if (document.querySelector(`link[href="${f}"]`)) continue;
        const l = document.createElement("link");
        l.rel = "stylesheet";
        l.href = f;
        document.head.appendChild(l);
      }
    };
    loadScript(`/v2/pages.js?v=${V}`)
      .then(() => {
        fonts();
        if (root.current && window.__wwpPages) window.__wwpPages(root.current);
      })
      .catch((e) => console.error("[v2 pages]", e));
  }, [k, a, errRef, retry]);

  // 다른 화면으로 옮겨 가면(앱 안 이동) 시안이 붙인 전역 이벤트가 남지 않게 그 주소를 새로 연다
  useEffect(
    () => () => {
      const at = window.__wwpPagesAt;
      setTimeout(() => {
        if (at && location.pathname !== at) location.reload();
      }, 0);
    },
    [],
  );

  return (
    <>
      {/* eslint-disable-next-line @next/next/no-css-tags */}
      <link rel="stylesheet" href={`/v2/pages.css?v=${V}`} />
      <style>{WAIT_CSS}</style>
      <div ref={root} id="wwpPages" />
    </>
  );
}

/** 한 layout 이 여러 주소를 맡을 때(/brief, /brief/confirm, /brief/unsubscribe) 주소로 페이지를 고른다 */
export function V2PagesByPath({ map, fallback }: { map: Record<string, V2PageKey>; fallback: V2PageKey }) {
  const path = (usePathname() || "/").replace(/\/+$/, "") || "/";
  return <V2Pages k={map[path] ?? fallback} />;
}
