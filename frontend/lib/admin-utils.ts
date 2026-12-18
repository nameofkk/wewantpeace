"use client";

import { useAppStore } from "@/lib/store";
import type { Lang } from "@/lib/i18n";

export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/** 어드민 페이지 전용 store hook — lang을 항상 "ko"로 고정 */
export function useAdminStore() {
  const store = useAppStore();
  return { ...store, lang: "ko" as Lang };
}

export async function adminFetch<T>(
  path: string,
  opts?: { method?: string; body?: unknown }
): Promise<T> {
  // 개발용 X-Dev-UID 는 운영 빌드에서 절대 쓰지 않는다 (누가 localStorage 에 넣어도 무시)
  const devUid =
    process.env.NODE_ENV !== "production" && typeof window !== "undefined"
      ? localStorage.getItem("dev_uid")
      : null;
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (devUid) {
    headers["X-Dev-UID"] = devUid;
  } else {
    const { waitForAuth, getIdToken } = await import("./auth");
    await waitForAuth();
    const token = await getIdToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method: opts?.method ?? "GET",
    headers,
    ...(opts?.body ? { body: JSON.stringify(opts.body) } : {}),
  });
  if (!res.ok) throw new Error(`Admin API ${res.status}`);
  return res.json();
}

export async function adminFetchWithToken<T>(
  path: string,
  token: string,
  opts?: { method?: string; body?: unknown }
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: opts?.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    ...(opts?.body ? { body: JSON.stringify(opts.body) } : {}),
  });
  if (!res.ok) throw new Error(`Admin API ${res.status}`);
  return res.json();
}
