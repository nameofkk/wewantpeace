/**
 * 남는 페이지(약관·개인정보·환불·계정 삭제·404·오류·주간 브리프·메일 해지·지난 메일)를 디자인 시안(public/v2/pages.js)으로 그릴 때 넘기는 실제 값.
 * 글은 지금 옛 페이지가 쓰는 것과 같은 곳(lib/legal-data.ts, lib/i18n.ts)에서 가져온다. 그래서 약관을 고치면 두 모양 모두 바뀐다.
 */
import * as LD from "@/lib/legal-data";
import { t } from "@/lib/i18n";
import { API_BASE } from "@/lib/api";

export type V2PageKey =
  | "terms"
  | "privacy"
  | "refund"
  | "deletion"
  | "notfound"
  | "error"
  | "brief" // /brief
  | "brief-ok" // /brief/confirm
  | "brief-off" // /brief/unsubscribe
  | "unsub" // /unsubscribe (회원 주간 메일)
  | "archive" // /newsletter
  | "api" // /api-docs
  | "issue" // /issues/{id}
  | "country" // /issues/country/{code}
  | "weekly" // /reports/weekly (Business)
  | "upgrade" // /upgrade (요금제·결제)
  | "business" // /business (업무용 소개·문의, ?from= 은 시안이 주소에서 읽음)
  | "moment" // /m/{slug} (그 순간 공유)
  | "trip"; // /trip/{slug} (여행 카드)

/** 시안 스크립트가 읽는 window.WWP_PAGE (design/prototype/pages.html 의 SITE) */
export interface V2PageInput {
  k: V2PageKey;
  a?: string;
  lang: string;
  legal: Record<string, unknown>;
  contact: string;
  phone?: string;
  tel?: string;
  /** 문서별 시행일 (YYYY-MM-DD) */
  dates: Partial<Record<"terms" | "privacy" | "refund", string>>;
  /** 오류 페이지에 보일 참조 번호 (Next 의 error.digest). 없으면 그 줄을 숨긴다 */
  ref?: string;
  /** 오류 페이지 "Try again" */
  retry?: () => void;
  /** 서버 주소. 브리프 신청·확인·해지, 주간 메일 해지·언어, 지난 메일 목록이 부른다 (backend briefs.py, newsletter.py) */
  api: string;
  /** 분석 이벤트 (옛 페이지와 같은 이름: brief_subscribe) */
  track?: (name: string, props?: Record<string, string>) => void;
  /** 이슈·나라 페이지의 이야기·순위 (lib/v2/pages-feed.ts). 오는 동안 시안은 불러오는 중 장을 그린다 */
  feed?: Promise<unknown>;
  /** 로그인한 사람으로 서버 읽기 (Pro 교차 확인 /issues/{id}/signals, Business 산업 영향 /impact/sector/{id}, 주간 리포트 /impact/weekly-report·weekly-pdf) */
  get?: (path: string) => Promise<unknown>;
  /** 요금제 페이지: 웹 결제창(bridge.checkout·buyPass·startTrial·restore, window.WWP_API)으로 안 되는 결제 (lib/v2/store-buy.ts) */
  pay?: {
    app: (source?: string) => Promise<unknown>;
    toss: (cycle: string) => Promise<unknown>;
    promo: (code: string) => Promise<unknown>;
  };
}

const DEL_KEYS = [
  "title",
  "intro",
  "app_title",
  "app_steps",
  "email_title",
  "email_steps",
  "email_button",
  "deleted_title",
  "deleted",
  "retained_title",
  "retained",
] as const;

/** 글 속 연락처 주소는 시안처럼 메일 링크로 보이게 {{CONTACT}} 자리로 바꾼다 */
function linked<T extends { title: string; content: string }>(list: readonly T[]) {
  return list.map((a) => ({ title: a.title, content: a.content.split(LD.CONTACT_EMAIL).join("{{CONTACT}}") }));
}

function deletion(lang: "ko" | "en") {
  const o: Record<string, string> = {};
  for (const k of DEL_KEYS) o[k] = t(lang, `account_deletion_${k}` as Parameters<typeof t>[1]);
  return o;
}

/** "Effective: February 26, 2026 · Version 2.0" → "2026-02-26" */
function effective(key: "terms_date" | "privacy_date" | "refund_date"): string | undefined {
  const m = /:\s*([A-Za-z]+ \d{1,2}, \d{4})/.exec(t("en", key));
  const d = m ? new Date(`${m[1]} 12:00 UTC`) : null;
  return d && !Number.isNaN(d.getTime()) ? d.toISOString().slice(0, 10) : undefined;
}

export function pageInput(k: V2PageKey, lang: string, extra: Partial<V2PageInput> = {}): V2PageInput {
  // CONTACT_PHONE 은 PR #47 이 legal-data.ts 에 더한다. 그 전에는 없으니 있을 때만 보인다
  const ld = LD as unknown as Record<string, unknown>;
  const phone = typeof ld.CONTACT_PHONE === "string" ? ld.CONTACT_PHONE : undefined;
  const tel = typeof ld.CONTACT_PHONE_TEL === "string" ? ld.CONTACT_PHONE_TEL : undefined;
  return {
    k,
    lang,
    legal: {
      TERMS_KO: linked(LD.TERMS_KO),
      TERMS_EN: linked(LD.TERMS_EN),
      PRIVACY_KO: linked(LD.PRIVACY_KO),
      PRIVACY_EN: linked(LD.PRIVACY_EN),
      REFUND_KO: linked(LD.REFUND_KO),
      REFUND_EN: linked(LD.REFUND_EN),
      DEL_KO: deletion("ko"),
      DEL_EN: deletion("en"),
    },
    contact: LD.CONTACT_EMAIL,
    api: API_BASE,
    phone,
    tel,
    dates: { terms: effective("terms_date"), privacy: effective("privacy_date"), refund: effective("refund_date") },
    ...extra,
  };
}
