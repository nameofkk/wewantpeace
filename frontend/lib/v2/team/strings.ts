/**
 * 팀원 기능 연결로 /v2 에 새로 보이는 문구 (한국어·영어를 함께 둔다).
 *
 * /v2 시안은 자체 문구를 쓰고 lib/i18n.ts 를 읽지 않아서, 여기 새로 생긴 문구도 이 파일에 모았다.
 * 시안에 정식 자리가 생기면 원래 세션이 시안 문구로 옮기고 이 파일의 해당 줄을 지운다.
 * 규칙: 차분하게, 느낌표·공포 문구 없이, 버튼은 동사로 끝낸다. 0~100 점수는 쓰지 않는다.
 */
export type Lang = "ko" | "en";

type Dict = Record<string, { ko: string; en: string }>;

const S = {
  // ── 공통 ──
  close: { ko: "닫기", en: "Close" },
  loading: { ko: "불러오는 중", en: "Loading" },
  network: { ko: "연결이 잠시 안 됩니다. 조금 뒤 다시 해 주세요.", en: "We could not reach the server. Try again in a moment." },
  login_first: { ko: "로그인하면 쓸 수 있습니다.", en: "Log in to use this." },
  log_in: { ko: "로그인", en: "Log in" },
  see_plans: { ko: "요금제 보기", en: "See plans" },
  more: { ko: "더 보기", en: "Show more" },

  // ── #21 긴장도 순위 ──
  rank_title_l: { ko: "긴장도 순위", en: "Tension rank" },
  rank_title_s: { ko: "긴장도 순위", en: "Tension rank" },
  rank_sub: { ko: "7일 평균, 30일 변화", en: "7-day average, 30-day change" },
  rank_method_h: { ko: "순위", en: "Ranking" },
  rank_method: {
    ko: "나라마다 최근 7일 긴장도 평균으로 줄을 세웁니다. 평균이 같으면 같은 7일 동안 묶인 사건의 무게로 가릅니다. 옆의 선은 지난 30일 동안의 순위이고, 숫자는 30일 전보다 몇 계단 올라갔는지(+) 내려갔는지(-)입니다. 점수 숫자는 보여 주지 않습니다.",
    en: "Countries are ranked by their 7-day average. Ties are broken by the weight of the stories grouped in those 7 days. The line beside each shows its rank over the last 30 days, and the number is how many places it moved since then: + means up, toward more tension. We do not show the score itself.",
  },
  card_rank: { ko: "확인 보도 순위 {r}위 / {t}개국", en: "Verified reporting rank {r} of {t}" },
  card_rank_up: { ko: "30일 전보다 {n}계단 위", en: "up {n} in 30 days" },
  card_rank_down: { ko: "30일 전보다 {n}계단 아래", en: "down {n} in 30 days" },
  card_rank_same: { ko: "30일 전과 같음", en: "same as 30 days ago" },
  card_rank_new: { ko: "30일 전 기록 없음", en: "no rank 30 days ago" },

  // ── #20 흐린 좌표 ──
  loc_blur: {
    ko: "군사 관련 위치라 정확한 지점이 아니라 약 {km}km 범위로 표시합니다.",
    en: "A military location, so it is shown within about {km} km, not at the exact spot.",
  },

  // ── #22 지난 방문 이후 ──
  since_h: { ko: "지난 방문 이후", en: "Since your last visit" },
  since_first: { ko: "지난 24시간", en: "In the last 24 hours" },
  since_ago: { ko: "{t} 전 방문", en: "You were here {t} ago" },
  since_counts: {
    ko: "새 소식 {n}건, 이어진 보도 {u}건, 정정 {c}건",
    en: "{n} new, {u} updated, {c} corrected",
  },
  since_scope_followed: { ko: "팔로우한 나라 기준", en: "In the countries you follow" },
  since_scope_global: { ko: "전 세계 기준", en: "Worldwide" },
  since_caught: { ko: "그사이 바뀐 것이 없습니다.", en: "Nothing has changed since then." },
  since_new: { ko: "새로", en: "New" },
  since_upd: { ko: "보도 이어짐", en: "Updated" },
  since_ver: { ko: "확인됨, 매체 {n}곳", en: "Verified, {n} outlets" },
  since_unv: { ko: "미확인, 매체 {n}곳", en: "Unconfirmed, {n} outlet(s)" },
  since_fix: { ko: "정정", en: "Corrected" },
  since_show: { ko: "목록 보기", en: "Show the list" },
  since_hide: { ko: "목록 접기", en: "Hide the list" },

  // ── #22 정정 기록 ──
  fix_line: { ko: "{place}: {title}. 검토 후 {what}을(를) 고쳤습니다.", en: "{place}: {title}. The {what} was corrected after review." },
  fix_title: { ko: "제목", en: "headline" },
  fix_topic: { ko: "주제", en: "topic" },
  fix_severity: { ko: "심각도", en: "severity" },
  fix_place: { ko: "장소", en: "place" },
  fix_count: { ko: "매체 수", en: "outlet count" },
  // 확인 상태가 바뀐 정정 (자동으로 풀린 것도 남긴다: 방법 화면 "몰래 바꾸지 않는다")
  fix_unv_line: { ko: "{place}: {title}. 확인 중으로 되돌렸습니다.", en: "{place}: {title}. Moved back to unconfirmed." },
  fix_ver_line: { ko: "{place}: {title}. 검토 후 확인됨으로 바꿨습니다.", en: "{place}: {title}. Marked verified after review." },
  fix_all: { ko: "전체 기록 보기", en: "See the full log" },
  fix_all_h: { ko: "정정 기록", en: "Corrections log" },
  fix_all_p: {
    ko: "검토해서 고친 것을 모두 시각과 함께 남깁니다. 누가 고쳤는지는 적지 않습니다.",
    en: "Every fix made after review, with its time. We do not list who made it.",
  },
  fix_empty: { ko: "아직 정정한 것이 없습니다.", en: "Nothing has been corrected yet." },
  fix_open: { ko: "소식 열기", en: "Open the story" },

  // ── #29 매일판 ──
  daily_on: { ko: "매일판을 켰습니다. 매일 아침 7시(내 시간)에 메일로 보냅니다.", en: "Daily edition on. It arrives by email at 7 a.m. your time." },
  daily_off: { ko: "매일판을 껐습니다.", en: "Daily edition off." },
  daily_pro: { ko: "매일판은 Pro부터 받을 수 있습니다.", en: "Daily email editions are part of Pro." },
  daily_noemail: { ko: "이 계정에는 메일 주소가 없어 매일판을 보낼 수 없습니다.", en: "This account has no email address, so we cannot send the daily edition." },
  daily_paused: { ko: "켜 두었지만 지금 요금제에서는 보내지 않습니다.", en: "Turned on, but your current plan does not include it." },

  // ── #24 구매 복원 ──
  restore_owned: {
    ko: "이 기기의 스토어 구매는 다른 WeWantPeace 계정에 연결돼 있습니다. 그 계정으로 로그인하거나 고객지원에 문의해 주세요.",
    en: "This device's store purchase is linked to another WeWantPeace account. Log in with that account, or contact support.",
  },

  // ── #25 추천·위젯 ──
  inv_joined: { ko: "{n} / {k}명 가입", en: "{n} of {k} joined" },
  inv_more: { ko: "{n}명 더 초대하면 Pro 1개월", en: "Invite {n} more for 1 month of Pro" },
  inv_copied: { ko: "초대 링크를 복사했습니다.", en: "Invite link copied." },
  inv_text: {
    ko: "세 곳 이상의 매체가 확인한 변화만 보여 주는 WeWantPeace를 쓰고 있어요. 이 링크로 가입하면 Pro 7일을 받아요.",
    en: "I follow world events on WeWantPeace: only changes three outlets agree on, each with its sources. Join with my link and get 7 days of Pro.",
  },
  widget_none: { ko: "팔로우한 나라에 오늘 확인된 변화가 없습니다.", en: "No verified change today in the countries you follow." },
  widget_line: { ko: "{place}: 24시간 동안 확인된 변화 {n}건", en: "{place}: {n} verified in 24 hours" },
  widget_upd: { ko: "{t} 갱신", en: "Updated {t}" },

  // ── #26 Pro+ 후원 ──
  sup_h: { ko: "후원자", en: "Supporters" },
  sup_p: {
    ko: "Pro+로 후원하는 분 가운데 이름 올리기를 고른 분만 보입니다.",
    en: "Pro+ members who chose to be listed. Nobody is listed without asking.",
  },
  sup_anon: { ko: "익명 후원자", en: "Anonymous supporter" },
  sup_since: { ko: "{m}부터", en: "since {m}" },
  sup_empty: { ko: "아직 이름을 올린 분이 없습니다.", en: "No one has chosen to be listed yet." },
  sup_see: { ko: "후원자 명단 보기", en: "See supporters" },
  sup_me_h: { ko: "후원자 명단에 이름 올리기", en: "List me as a supporter" },
  sup_me_p: { ko: "켜면 아래 이름과 한마디가 명단에 보입니다. 이름을 비우면 익명으로 올라갑니다.", en: "When on, the name and note below appear on the wall. Leave the name empty to appear as anonymous." },
  sup_me_name: { ko: "보일 이름 (40자까지)", en: "Name to show (up to 40 characters)" },
  sup_me_msg: { ko: "한마디 (140자까지, 링크 금지)", en: "A short note (up to 140 characters, no links)" },
  sup_me_save: { ko: "저장하기", en: "Save" },
  sup_me_saved: { ko: "저장했습니다.", en: "Saved." },
  sup_me_hidden: { ko: "운영자가 명단에서 가렸습니다. 문의는 고객지원으로 해 주세요.", en: "An operator hid this entry. Contact support to ask why." },
  sup_me_paid: { ko: "결제한 Pro+ 구독이 있어야 명단에 올릴 수 있습니다. 체험·프로모 코드는 해당되지 않습니다.", en: "Listing needs a paid Pro+ subscription. Trials and promo codes do not count." },
  sup_me_long: { ko: "글자 수가 너무 깁니다.", en: "That is too long." },
  sup_me_link: { ko: "주소나 @아이디는 넣을 수 없습니다.", en: "Links and @handles are not allowed." },
  notes_h: { ko: "월간 운영 노트", en: "Monthly operator notes" },
  notes_p: { ko: "운영자가 매달 쓰는 노트입니다. 제목은 누구나, 본문은 Pro+에서 읽을 수 있습니다.", en: "A note from the operator each month. Anyone can see the titles; Pro+ can read them." },
  notes_empty: { ko: "아직 발행한 노트가 없습니다.", en: "No notes published yet." },
  notes_lock: { ko: "본문은 Pro+에서 읽을 수 있습니다.", en: "Reading the notes is part of Pro+." },
  notes_back: { ko: "목록으로", en: "Back to the list" },
  perks_h: { ko: "Pro+ 후원 혜택", en: "Pro+ supporter perks" },

  // ── #27 기여 배지 ──
  badge_contributor: { ko: "기여자", en: "Contributor" },
  badge_fact_checker: { ko: "사실 확인자", en: "Fact checker" },
  badge_verifier: { ko: "검증자", en: "Verifier" },
  badge_have: { ko: "내 배지: {b}. 받아들여진 제출 {n}건", en: "Your badge: {b}. {n} accepted" },
  badge_none: { ko: "아직 배지가 없습니다. 받아들여진 제출 {n}건", en: "No badge yet. {n} accepted" },
  badge_next: { ko: "{b}까지 {n}건 남음", en: "{n} more for {b}" },
  badge_pending: { ko: "검토 중 {n}건", en: "{n} under review" },
  reader_added: { ko: "독자 제보", en: "added by a reader" },
} satisfies Dict;

export type Key = keyof typeof S;

export function tr(lang: Lang, key: Key, vars?: Record<string, string | number>): string {
  let s: string = S[key][lang] ?? S[key].en;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.split(`{${k}}`).join(String(v));
  return s;
}

/** "3분" / "5 min" 처럼 지난 시간 */
export function ago(lang: Lang, iso: string | null | undefined, now = Date.now()): string {
  if (!iso) return "";
  const m = Math.max(0, Math.round((now - +new Date(iso)) / 60000));
  if (lang === "ko") {
    if (m < 60) return `${Math.max(1, m)}분`;
    const h = Math.round(m / 60);
    return h < 48 ? `${h}시간` : `${Math.round(h / 24)}일`;
  }
  if (m < 60) return `${Math.max(1, m)} min`;
  const h = Math.round(m / 60);
  return h < 48 ? `${h} h` : `${Math.round(h / 24)} days`;
}

export const hmUTC = (iso: string) => `${new Date(iso).toISOString().slice(11, 16)} UTC`;
