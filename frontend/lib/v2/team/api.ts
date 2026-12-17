/**
 * 팀원 PR 서버 기능의 응답 모양과 부르는 함수 (명세: 각 PR 본문).
 *
 * #20 좌표 흐림·원인 미확인   /issues 의 location_precision_km, /tension/country 의 cause_status
 * #21 긴장도 순위             GET /tension/rank, /tension/rank/{cc}
 * #22 재방문·정정             GET /changes/since, GET /corrections
 * #24 구매 복원               POST /subscriptions/store/restore (lib/restore-purchases.ts)
 * #25 위젯·추천               GET /widget/me, /widget/snapshot, GET /me/referral
 * #26 Pro+ 후원               /supporters, /supporters/me, /supporters/notes
 * #27 검증 커뮤니티           /verification/clusters/{id}, /verification/me, /verification/review
 * #29 매일판                  GET/PUT /me/daily-edition
 *
 * 0~100 점수는 어느 응답에도 없다 (12/13 결정). 화면에서도 만들지 않는다.
 */
import { getOrNull, req } from "./http";

type Lang = "ko" | "en";

/* ── #21 ── */
/** 순위 기준: 지난 7일 확인된 이야기의 독립 매체 수 합 (점수 아님, 12/13 전수 검토 S5) */
export interface RankItem {
  country_code: string;
  rank: number;
  outlets_7d: number;
  week: number[]; // 6일 전 → 오늘, 하루 값 7개 (순위 옆 선)
  range_30d: [number, number] | null; // 그 나라 최근 30일 하루 값의 최솟값·최댓값
  usual_7d: number | null;
  change_vs_usual: number | null; // outlets_7d − 평소 7일
  rank_30d_ago: number | null;
  rank_change: number | null; // 양수 = 위로
  direction: "worse" | "ease" | "flat";
  rank_history: (number | null)[]; // 30일 전 → 오늘, 31개
}
export interface RankOut {
  updated_at: string | null;
  total: number;
  basis?: string;
  window_days: number;
  compare_days: number;
  coverage_days?: number;
  items: RankItem[];
}
/** limit 최대값은 서버의 모니터링 국가 수(2026-12 기준 196). 넘으면 422 라서 한 번 줄여 다시 묻는다. */
export async function getRank(): Promise<RankOut | null> {
  const r = await req<RankOut>("/tension/rank", { query: { limit: 196 }, auth: false });
  if (r.ok) return r.data;
  if (r.status === 422) return getOrNull<RankOut>("/tension/rank", { query: { limit: 100 }, auth: false });
  return null;
}

/* ── #22 ── */
export interface ChangeItem {
  kind: "new" | "update";
  id: string;
  country_code: string | null;
  topic: string;
  title: string;
  sources: number;
  verified: boolean;
  first_event_at: string;
  last_event_at: string;
}
export interface CorrectionItem {
  id: number;
  at: string;
  issue_id: string | null;
  country_code: string | null;
  title: string;
  field: "title" | "topic" | "severity" | string;
  before: string | null;
  after: string | null;
}
export interface ChangesOut {
  since: string;
  now: string;
  since_defaulted: boolean;
  since_capped: boolean;
  scope: "countries" | "followed" | "global";
  countries: string[];
  counts: { new_issues: number; updated_issues: number; verified_issues: number; corrections: number };
  items: ChangeItem[];
  corrections: CorrectionItem[];
  caught_up: boolean;
}
export const getChanges = (since: string | undefined, countries: string[], lang: Lang) =>
  getOrNull<ChangesOut>("/changes/since", {
    query: { since, countries: countries.slice(0, 30).join(",") || undefined, lang },
  });
export interface CorrectionsOut {
  items: CorrectionItem[];
  next_before_id: number | null;
}
export const getCorrections = (lang: Lang, beforeId?: number | null, limit = 30) =>
  getOrNull<CorrectionsOut>("/corrections", { query: { lang, before_id: beforeId ?? undefined, limit }, auth: false });

/* ── #25 ── */
export interface ReferralOut {
  referral_code: string;
  referral_url: string;
  total_invited: number;
  total_activated: number;
  rewards: { referee_name: string; reward_type: string; rewarded: boolean; activated: boolean; created_at: string | null }[];
  progress?: { invites_per_reward: number; reward_days: number; toward_next: number; remaining_for_next: number };
}
export const getReferral = () => getOrNull<ReferralOut>("/me/referral", { auth: true });

export interface WidgetItem {
  id: string;
  country_code: string | null;
  title: string;
  topic: string;
  sources: number;
  verified: boolean;
  last_event_at: string | null;
  url: string;
}
export interface WidgetOut {
  generated_at: string;
  updated_at: string | null;
  next_refresh_sec: number;
  countries: { code: string; verified_24h: number; last_change_at: string | null; latest: WidgetItem | null }[];
  top: WidgetItem[];
}
export const getWidget = (countries: string[], lang: Lang, mine: boolean) =>
  mine
    ? getOrNull<WidgetOut>("/widget/me", { query: { lang }, auth: true })
    : getOrNull<WidgetOut>("/widget/snapshot", { query: { lang, countries: countries.slice(0, 5).join(",") || undefined }, auth: false });

/* ── #26 ── */
export interface SupporterRow {
  display_name: string | null;
  anonymous: boolean;
  message: string | null;
  since: string | null; // YYYY-MM
}
export interface SupportersOut {
  total: number;
  supporters: SupporterRow[];
}
export const getSupporters = () => getOrNull<SupportersOut>("/supporters", { query: { limit: 200 }, auth: false });
export interface SupporterProfile {
  listed: boolean;
  display_name: string | null;
  message: string | null;
  hidden_by_admin: boolean;
  opted_in_at: string | null;
}
export interface SupporterMe {
  eligible: boolean;
  perks_unlocked?: boolean;
  visible_on_wall: boolean;
  profile: SupporterProfile;
}
export const getSupporterMe = () => req<SupporterMe>("/supporters/me", { auth: true });
export const putSupporterMe = (listed: boolean, display_name: string | null, message: string | null) =>
  req<SupporterMe>("/supporters/me", { method: "PUT", auth: true, body: { listed, display_name, message } });
export interface NoteHead {
  id: number;
  month: string;
  title_ko: string;
  title_en: string;
  published_at: string | null;
}
export interface NotesOut {
  can_read: boolean;
  notes: NoteHead[];
}
export const getNotes = () => getOrNull<NotesOut>("/supporters/notes", { query: { limit: 24 } });
export interface NoteFull extends NoteHead {
  body_ko: string;
  body_en: string;
}
export const getNote = (id: number) => req<NoteFull>(`/supporters/notes/${id}`, { auth: true });

/* ── #27 ── */
export interface ClusterCommunity {
  cluster_id: string;
  independent_sources: number;
  is_verified: boolean;
  community_outlets: number;
  community_sources: { outlet: string; url: string; added_at: string | null }[];
  reports_under_review: number;
}
export const getClusterCommunity = (id: string) =>
  req<ClusterCommunity>(`/verification/clusters/${encodeURIComponent(id)}`, { auth: false, timeoutMs: 8000 });
export type BadgeKey = "contributor" | "fact_checker" | "verifier";
export interface MyContrib {
  accepted: number;
  pending: number;
  rejected: number;
  badge: BadgeKey | null;
  next: { badge: BadgeKey; needs: number; remaining: number } | null;
}
export const getMyContrib = () => getOrNull<MyContrib>("/verification/me", { query: { limit: 1 }, auth: true });

/* ── #29 ── */
export interface DailyEdition {
  enabled: boolean;
  eligible: boolean;
  since: string | null;
  follow_count: number;
  /** 보낼 때 쓰는 시간대. 모르면 "UTC" (그때는 11:00 UTC 에 보낸다) */
  timezone?: string;
  /** 그 시간대로 몇 시에 받는지 (알면 7, 모르면 11) */
  local_hour?: number;
  timezone_known?: boolean;
}
/** 기기 시간대 (예: "Europe/Paris"). 못 읽으면 undefined */
const deviceTz = (): string | undefined => {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || undefined;
  } catch {
    return undefined;
  }
};
export const getDaily = () => req<DailyEdition>("/me/daily-edition", { auth: true });
/** 켤 때 기기 시간대를 같이 보낸다: 매일판은 그 시간으로 아침 7시에 나간다 (12/13 S8) */
export const putDaily = (enabled: boolean) =>
  req<DailyEdition>("/me/daily-edition", { method: "PUT", auth: true, body: enabled ? { enabled, timezone: deviceTz() } : { enabled } });
