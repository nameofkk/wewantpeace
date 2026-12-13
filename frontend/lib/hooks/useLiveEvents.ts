"use client";

/**
 * 실시간 반영: 서버 /live/stream (SSE) 신호를 받아 해당 목록을 바로 다시 불러온다.
 *
 * - 신호는 짧다 ({ type: "cluster" | "tension" | "notice", ... }). 내용은 기존 API 가 준다.
 * - 신호가 몰려 와도 1.5초 모아서 한 번만 새로 고친다.
 * - 화면을 60초 넘게 안 보고 있으면 연결을 닫고, 다시 보면 연다 (서버 연결 수 절약).
 * - 서버가 10분마다 닫거나 끊겨도 EventSource 가 5초 뒤 다시 붙는다. 기존 폴링은 예비로 그대로.
 * - NEXT_PUBLIC_LIVE_EVENTS=0 이면 꺼진다 (문제가 생겼을 때 끄는 스위치).
 * - 다른 부품은 window 의 "wwp:live" 이벤트로 신호를 받을 수 있다 (새 이벤트 배너).
 */
import { useEffect } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { API_BASE } from "@/lib/api";

export type LiveKind = "cluster" | "tension" | "notice";
export interface LiveEvent {
  type: LiveKind;
  ts?: string;
  [key: string]: unknown;
}

export const LIVE_EVENT = "wwp:live";
const KINDS: LiveKind[] = ["cluster", "tension", "notice"];
const BATCH_MS = 1500;
const HIDDEN_CLOSE_MS = 60_000;
const BUSY_RETRY_MS = 60_000;

// 신호 종류별로 다시 불러올 목록 (lib/api.ts 의 queryKey 앞부분)
const KEYS: Record<LiveKind, string[][]> = {
  cluster: [["issues"], ["trending"], ["impact", "summary"], ["live-ticker"]],
  tension: [["tension"]],
  notice: [["pinned-notices"], ["live-ticker"]],
};

export function liveEventsEnabled(): boolean {
  return process.env.NEXT_PUBLIC_LIVE_EVENTS !== "0";
}

export function useLiveEvents() {
  const qc = useQueryClient();

  useEffect(() => {
    if (!liveEventsEnabled() || typeof window === "undefined" || typeof EventSource === "undefined") return;

    let es: EventSource | null = null;
    let batchTimer: ReturnType<typeof setTimeout> | null = null;
    let hideTimer: ReturnType<typeof setTimeout> | null = null;
    let busyTimer: ReturnType<typeof setTimeout> | null = null;
    const pending = new Set<LiveKind>();

    const flush = () => {
      batchTimer = null;
      pending.forEach((kind) => KEYS[kind].forEach((queryKey) => qc.invalidateQueries({ queryKey })));
      pending.clear();
    };

    const onSignal = (kind: LiveKind) => (e: MessageEvent) => {
      let data: LiveEvent | null = null;
      try {
        data = JSON.parse(e.data);
      } catch {
        return;
      }
      window.dispatchEvent(new CustomEvent<LiveEvent>(LIVE_EVENT, { detail: data ?? { type: kind } }));
      pending.add(kind);
      if (!batchTimer) batchTimer = setTimeout(flush, BATCH_MS);
    };

    const close = () => {
      es?.close();
      es = null;
    };

    const open = () => {
      if (es || busyTimer) return;
      es = new EventSource(`${API_BASE}/live/stream`);
      KINDS.forEach((kind) => es!.addEventListener(kind, onSignal(kind) as EventListener));
      // 서버 연결이 꽉 찼으면 1분 쉬었다가 다시 (그동안은 폴링이 맡는다)
      es.addEventListener("busy", () => {
        close();
        busyTimer = setTimeout(() => {
          busyTimer = null;
          if (document.visibilityState === "visible") open();
        }, BUSY_RETRY_MS);
      });
    };

    const onVisibility = () => {
      if (document.visibilityState === "hidden") {
        if (!hideTimer) hideTimer = setTimeout(() => { hideTimer = null; close(); }, HIDDEN_CLOSE_MS);
      } else {
        if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
        open();
      }
    };

    open();
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      [batchTimer, hideTimer, busyTimer].forEach((t) => t && clearTimeout(t));
      close();
    };
  }, [qc]);
}
