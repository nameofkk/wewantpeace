/**
 * 시안 데이터(window.WWP)에 팀원 서버 기능의 값을 채운다. 시안이 이미 자리를 갖고 있는 것만 바꾼다.
 *
 * - #21 /tension/rank
 *   · 이야기마다 dir(worse/ease/flat): 예전엔 0~100 점수의 z값으로 정했다 → 이제 7일 평균을 30일 전과 비교한 direction.
 *   · 보드·신문의 순위 줄: 순서와 "Outlets" 숫자(확인된 보도 수)는 시안 그대로 두고,
 *     옆의 작은 선(spark)과 주간 변화(chg)를 점수 대신 긴장도 순위로 바꾼다 (점수 모양이 화면에 남지 않게).
 * - #22 /corrections: 보드·신문의 정정 칸. 시안은 오늘 날짜를 붙여 그리므로 오늘(UTC) 정정만 넣는다.
 *   누가 고쳤는지·이전 값은 넣지 않는다 (brief.ts 와 같은 규칙).
 * - #20 location_precision_km: 군사 위치가 흐려졌으면 카드의 위치 설명을 그에 맞게.
 * - #27 /verification/clusters/{id}: 운영자가 받아들인 독자 제보 링크를 카드의 매체 목록 끝에 붙인다
 *   (확인됨 판정과 매체 수는 수집기 몫이라 바꾸지 않는다).
 *
 * 서버에 그 기능이 아직 없으면(배포 전) 아무것도 바꾸지 않는다.
 */
import type { V2Data, V2Story } from "@/lib/v2/brief";
import { getClusterCommunity, getCorrections, getRank, type CorrectionItem, type RankOut } from "./api";
import { tr, type Lang } from "./strings";

export interface TeamCtx {
  lang: Lang;
  rank: RankOut | null;
  rankBy: Map<string, RankOut["items"][number]>;
  /** /corrections 가 답했는지 (정정 기록 전체 보기 버튼을 보일지) */
  fixesLive: boolean;
}

const H24 = 24 * 3600e3;

/** 순위 1이 위로 가게 뒤집은 값 (시안의 선은 큰 값을 위에 그린다). 순위 밖이던 날은 맨 아래로. */
function flip(hist: (number | null)[], total: number): number[] {
  const floor = total + 1;
  return hist.map((r) => floor - (r ?? floor));
}

function fixWhat(lang: Lang, field: string): string {
  if (field === "topic") return tr(lang, "fix_topic");
  if (field === "severity") return tr(lang, "fix_severity");
  if (field === "country_code" || field === "location") return tr(lang, "fix_place");
  if (field === "independent_sources") return tr(lang, "fix_count");
  return tr(lang, "fix_title");
}

const shorten = (s: string, max = 60) => (s.length <= max ? s : s.slice(0, max).replace(/\s+\S*$/, "") + "…");

export function fixLine(lang: Lang, c: CorrectionItem, names: Record<string, string>): string {
  const place = (c.country_code && names[c.country_code]) || c.country_code || "";
  const title = shorten(c.title || "");
  if (c.field === "is_verified") {
    return tr(lang, c.after === "verified" ? "fix_ver_line" : "fix_unv_line", { place, title }).replace(/^: /, "");
  }
  return tr(lang, "fix_line", { place, title, what: fixWhat(lang, c.field) }).replace(/^: /, "");
}

function applyRank(d: V2Data, rank: RankOut, rankBy: TeamCtx["rankBy"]) {
  for (const s of d.stories) {
    const r = rankBy.get(s.cc);
    if (r) s.dir = r.direction;
  }
  for (const row of d.rank) {
    const r = rankBy.get(row.cc);
    if (!r) {
      // 순위에 없는 나라(데이터 부족)는 점수 선을 보이지 않게 비운다
      row.spark = [];
      row.chg = 0;
      continue;
    }
    const week = r.rank_history.slice(-8); // 7일 전 → 오늘
    row.spark = flip(week, rank.total);
    const was = week[0];
    row.chg = was != null ? was - r.rank : 0; // 양수 = 한 주 동안 위로(더 긴장)
  }
}

function applyCorrections(d: V2Data, items: CorrectionItem[], lang: Lang) {
  const day = d.captured.slice(0, 10);
  const today = items.filter((c) => c.at && c.at.slice(0, 10) === day);
  d.fixes = today.map((c) => ({ t: c.at, what: fixLine(lang, c, d.names) }));
  // 카드의 "정정" 표시가 없는 이야기에 붙여 준다 (brief.ts 는 상세 응답의 48시간 기록만 본다)
  const cap = +new Date(d.captured);
  for (const c of items) {
    if (!c.issue_id || cap - +new Date(c.at) > 2 * H24) continue;
    const s = d.stories.find((x) => x.id === c.issue_id);
    if (!s || s.fix) continue;
    const hm = new Date(c.at).toISOString().slice(11, 16);
    s.fixT = c.at;
    if (c.field === "is_verified" && c.after !== "verified") {
      s.fix = lang === "ko" ? `${hm} UTC 정정: 확인 중으로 되돌렸습니다.` : `Corrected ${hm} UTC: moved back to unconfirmed.`;
      s.fixTk = lang === "ko" ? "확인 중으로" : "moved to unconfirmed";
      continue;
    }
    const what = fixWhat(lang, c.field);
    s.fix =
      lang === "ko" ? `${hm} UTC 정정: 검토 후 ${what}을(를) 고쳤습니다.` : `Corrected ${hm} UTC: the ${what} was fixed after review.`;
    s.fixTk = lang === "ko" ? `${what} 정정` : `${what} corrected`;
  }
}

function applyPrecision(d: V2Data, lang: Lang) {
  for (const s of d.stories) {
    const km = (s as V2Story & { prec?: number | null }).prec;
    if (km) s.loc = tr(lang, "loc_blur", { km: km > 80 ? 110 : 55 });
  }
}

type Community = Awaited<ReturnType<typeof getClusterCommunity>>;

/** 첫 소식으로 한 번 물어보고, 서버에 그 길이 있을 때만 나머지를 묻는다 (배포 전 404 를 여러 번 내지 않게) */
async function fetchCommunity(d: V2Data): Promise<Community[]> {
  if (!d.stories.length) return [];
  const first = await getClusterCommunity(d.stories[0].id);
  if (!first.ok && first.missing) return [first];
  const rest = await Promise.all(d.stories.slice(1).map((s) => getClusterCommunity(s.id)));
  return [first, ...rest];
}

function applyCommunity(d: V2Data, all: Community[], lang: Lang) {
  if (all.some((r) => !r.ok && r.missing)) return; // 서버에 검증 커뮤니티가 아직 없다
  d.stories.forEach((s, i) => {
    const r = all[i];
    if (!r || !r.ok || !r.data.community_sources?.length) return;
    const have = new Set(s.outlets.map((o) => o.u));
    for (const c of r.data.community_sources) {
      if (have.has(c.url)) continue;
      s.outlets.push({ n: `${c.outlet} (${tr(lang, "reader_added")})`, t: c.added_at || s.t, u: c.url, tier: "C", h: "" });
    }
    s.more = Math.max(0, s.n - s.outlets.length);
  });
}

/** 첫 화면을 오래 붙잡지 않도록: 늦으면 그 값은 건너뛴다 */
function within<T>(p: Promise<T>, ms: number, fallback: T): Promise<T> {
  return Promise.race([p.catch(() => fallback), new Promise<T>((ok) => setTimeout(() => ok(fallback), ms))]);
}

export async function enrichBrief(d: V2Data, lang: Lang): Promise<TeamCtx> {
  const [rank, corr, community] = await Promise.all([
    within(getRank(), 4000, null),
    within(getCorrections(lang, null, 50), 4000, null),
    within(fetchCommunity(d), 4000, [] as Community[]),
  ]);
  const rankBy = new Map((rank?.items || []).map((r) => [r.country_code, r]));
  try {
    if (rank && rank.items?.length) applyRank(d, rank, rankBy);
    if (corr) applyCorrections(d, corr.items || [], lang);
    applyPrecision(d, lang);
    if (community.length) applyCommunity(d, community, lang);
  } catch (e) {
    // 팀원 데이터가 이상해도 화면은 시안 데이터로 뜬다
    console.warn("[v2 team] enrich", e);
  }
  return { lang, rank, rankBy, fixesLive: !!corr };
}
