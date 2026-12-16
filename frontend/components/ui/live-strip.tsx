"use client";

/**
 * 실시간 띠 — 개편 시안 상단의 "Live" 띠를 옮긴 것.
 *
 * - 서버 /live/ticker 가 고른 항목만 흐른다: 확인된 이슈, 관리자 정정, 고정 공지.
 *   확인 전 보도는 여기에 올리지 않는다 (확인 전 원자료는 피드가 맡는다).
 * - 마우스를 올리거나 키보드로 들어오면 멈추고, 누르면 그 이슈·공지로 간다.
 * - 움직임 줄이기 설정이면 흐르지 않고 6초마다 한 항목씩 바뀐다.
 * - 새 신호(SSE)가 오면 lib/hooks/useLiveEvents.ts 가 ["live-ticker"] 를 다시 불러온다.
 */
import { useEffect, useMemo, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { API_BASE } from "@/lib/api";
import { getCountryName } from "@/lib/countries";
import { t, type Lang } from "@/lib/i18n";
import { useAppStore } from "@/lib/store";
import { communityPostPath, issueDetailPath } from "@/lib/toss-nav";

export type TickerItem =
  | { kind: "verified"; id: string; country_code: string | null; title: string; sources: number; at: string }
  | { kind: "correction"; id: string; country_code: string | null; title: string; field: "title" | "topic" | "severity"; at: string }
  | { kind: "notice"; id: string; title: string; at: string };

const PX_PER_SEC = 40; // 읽을 수 있는 속도
const SWAP_MS = 6000;

function useReducedMotion(): boolean {
  const [reduce, setReduce] = useState(false);
  useEffect(() => {
    if (typeof window === "undefined" || !window.matchMedia) return;
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const on = () => setReduce(mq.matches);
    on();
    mq.addEventListener?.("change", on);
    return () => mq.removeEventListener?.("change", on);
  }, []);
  return reduce;
}

function hhmm(iso: string, lang: Lang): string {
  try {
    return new Date(iso).toLocaleTimeString(lang === "ko" ? "ko-KR" : "en-GB", { hour: "2-digit", minute: "2-digit", hour12: false });
  } catch {
    return "";
  }
}

function ItemBody({ it, lang }: { it: TickerItem; lang: Lang }) {
  const place = it.kind !== "notice" && it.country_code ? getCountryName(it.country_code, lang) : null;
  const tag =
    it.kind === "verified" ? t(lang, "live_strip_verified") : it.kind === "correction" ? t(lang, "live_strip_correction") : t(lang, "live_strip_notice");
  const lead =
    it.kind === "verified"
      ? t(lang, "live_strip_sources", { n: it.sources })
      : it.kind === "correction"
        ? t(lang, it.field === "topic" ? "live_strip_fix_topic" : it.field === "severity" ? "live_strip_fix_severity" : "live_strip_fix_title")
        : null;
  return (
    <>
      {it.kind !== "notice" && <span className="live-strip__time">{hhmm(it.at, lang)}</span>}
      <em className={`live-strip__tag${it.kind === "verified" ? "" : " is-quiet"}`}>{tag}</em>
      {place && <b>{place}</b>}
      <span>{lead ? `${lead} · ${it.title}` : it.title}</span>
    </>
  );
}

export function LiveStrip() {
  const lang = useAppStore((s) => s.lang);
  const router = useRouter();
  const reduce = useReducedMotion();
  const trackRef = useRef<HTMLDivElement>(null);
  const hold = useRef(false);
  const [dur, setDur] = useState(80);
  const [shown, setShown] = useState(0);

  const { data } = useQuery<{ items: TickerItem[] }>({
    queryKey: ["live-ticker", lang],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/live/ticker?lang=${lang}`);
      if (!res.ok) return { items: [] };
      return res.json();
    },
    staleTime: 60_000,
    refetchInterval: 5 * 60_000, // 실시간 신호가 끊겨도 5분마다는 새로
  });
  const items = useMemo(() => data?.items ?? [], [data]);

  // 흐르는 속도를 글 길이에 맞춘다 (복사본까지 두 벌이라 절반 폭 기준)
  useEffect(() => {
    if (reduce) return;
    const el = trackRef.current;
    if (!el) return;
    const measure = () => setDur(Math.max(30, el.scrollWidth / 2 / PX_PER_SEC));
    measure();
    document.fonts?.ready.then(measure).catch(() => {});
  }, [items, reduce, lang]);

  useEffect(() => {
    setShown(0);
    if (!reduce || items.length < 2) return;
    const id = setInterval(() => {
      if (!hold.current) setShown((k) => (k + 1) % items.length);
    }, SWAP_MS);
    return () => clearInterval(id);
  }, [reduce, items.length]);

  if (items.length === 0) return null;

  const go = (it: TickerItem) => router.push(it.kind === "notice" ? communityPostPath(it.id) : issueDetailPath(it.id));
  const button = (it: TickerItem, key: string, copy = false) => (
    <button
      key={key}
      type="button"
      className={`live-strip__item${reduce && !copy && items[shown] === it ? " is-on" : ""}`}
      onClick={() => go(it)}
      tabIndex={copy ? -1 : undefined}
      aria-hidden={copy || undefined}
    >
      <ItemBody it={it} lang={lang} />
    </button>
  );

  return (
    <div
      className={`live-strip${reduce ? " is-still" : ""}`}
      role="region"
      aria-label={t(lang, "live_strip_aria")}
      onMouseEnter={() => (hold.current = true)}
      onMouseLeave={() => (hold.current = false)}
      onFocus={() => (hold.current = true)}
      onBlur={() => (hold.current = false)}
    >
      <span className="live-strip__head">
        <i className="live-strip__led" aria-hidden="true" />
        <span>{t(lang, "live_strip_label")}</span>
      </span>
      <div className="live-strip__view">
        <div ref={trackRef} className="live-strip__track" style={reduce ? undefined : { animationDuration: `${dur.toFixed(1)}s` }}>
          {items.map((it, k) => button(it, `a${k}`))}
          {!reduce && items.map((it, k) => button(it, `b${k}`, true))}
        </div>
      </div>
    </div>
  );
}
