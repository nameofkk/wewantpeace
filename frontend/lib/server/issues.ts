/**
 * Server-only fetch functions for issues.
 * Used by server components for SSR/ISR.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface IssueServer {
  id: string;
  cluster_key: string;
  topic: string;
  title: string;
  title_ko?: string | null;
  lat: number | null;
  lon: number | null;
  country_code: string | null;
  severity: number;
  confidence: number;
  event_count: number;
  is_verified: boolean;
  kscore: number;
  /** 서로 다른 매체 수 (서버 independent_sources) */
  independent_sources?: number;
  /** "도시, 나라" 장소 표기 (PR #49) */
  place_label?: string | null;
  first_event_at: string;
  last_event_at: string;
  events: Array<{
    id: string;
    title: string;
    title_ko?: string | null;
    body: string;
    topic: string;
    severity: number;
    confidence: number;
    source_tier: string | null;
    source_name: string | null;
    source_url: string | null;
    event_time: string;
    country_code: string | null;
    entity_anchor: string | null;
  }>;
}

export async function fetchIssueServer(id: string): Promise<IssueServer | null> {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    const res = await fetch(`${API_BASE}/issues/${id}`, {
      next: { revalidate: 120 },
      signal: controller.signal,
    });
    clearTimeout(timeout);
    if (!res.ok) {
      console.error(`[fetchIssueServer] ${id} → ${res.status}`);
      return null;
    }
    return res.json();
  } catch (e) {
    console.error(`[fetchIssueServer] ${id} error:`, e instanceof Error ? e.message : e);
    return null;
  }
}

export interface TensionCountry {
  country_code: string;
  country_name: string;
  tension_level: number;
  score: number;
  event_count_24h: number;
}

export async function fetchCountryTension(code: string): Promise<TensionCountry | null> {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    const res = await fetch(`${API_BASE}/tension/country/${code}`, {
      next: { revalidate: 120 },
      signal: controller.signal,
    });
    clearTimeout(timeout);
    if (!res.ok) return null;
    return res.json();
  } catch (e) {
    console.error(`[fetchCountryTension] ${code} error:`, e instanceof Error ? e.message : e);
    return null;
  }
}

/** 나라 페이지 로봇용 본문: 그 나라 최근 48시간 이슈 (서버 /issues 는 48시간 창). 실패하면 빈 목록 */
export type CountryIssue = Pick<
  IssueServer,
  "id" | "title" | "topic" | "severity" | "is_verified" | "independent_sources" | "place_label" | "first_event_at" | "last_event_at"
>;

export async function fetchCountryIssuesServer(code: string, limit = 40): Promise<CountryIssue[]> {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);
    const res = await fetch(`${API_BASE}/issues?country_code=${encodeURIComponent(code)}&limit=${limit}`, {
      next: { revalidate: 300 },
      signal: controller.signal,
    });
    clearTimeout(timeout);
    if (!res.ok) return [];
    const data = await res.json();
    return Array.isArray(data) ? data : [];
  } catch (e) {
    console.error(`[fetchCountryIssuesServer] ${code} error:`, e instanceof Error ? e.message : e);
    return [];
  }
}
