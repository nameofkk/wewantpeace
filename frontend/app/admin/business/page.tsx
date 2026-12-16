"use client";

/**
 * 업무용 문의·결제 단계 (요금제 개편 PRD B-1, 8장 지표).
 * 서버: GET/PATCH /admin/business/inquiries, GET /admin/business/funnel, GET /admin/paywall/funnel
 * 업무용 켜기: 계약이 되면 사용자 관리에서 그 사람 요금제를 business 로 바꾼다(관리자 지정이라 자동 만료 없음).
 */
import { useCallback, useEffect, useState } from "react";
import { adminFetch } from "@/lib/admin-utils";

interface Inquiry {
  id: number;
  created_at: string;
  name: string | null;
  email: string;
  company: string | null;
  role: string | null;
  team_size: string | null;
  use_case: string;
  interests: string[] | null;
  lang: string | null;
  source: string | null;
  status: string;
  admin_note: string | null;
}
interface Step {
  action: string;
  sessions: number;
  rate_from_prev: number | null;
}
interface Funnel {
  days: number;
  steps: Step[];
  first_step_by_trigger: Record<string, number>;
  inquiries?: number;
  won?: number;
  business_users?: number;
  team_seats_trigger_met?: boolean;
}

const STATUSES = ["new", "replied", "trial", "won", "lost"] as const;
const STATUS_KO: Record<string, string> = { new: "새 문의", replied: "답장함", trial: "체험 중", won: "계약", lost: "안 됨" };
const STEP_KO: Record<string, string> = {
  shown: "요금 안내 보임",
  click: "결제 누름",
  login_required: "로그인 필요",
  resume: "로그인 뒤 이어감",
  trial: "체험 시작",
  checkout_open: "결제 창 열림",
  checkout_close: "결제 창 닫음",
  purchase: "결제 완료",
  business_click: "업무용 누름",
  business_view: "업무용 안내 봄",
  inquiry: "문의 보냄",
};

function FunnelTable({ title, f }: { title: string; f: Funnel | null }) {
  if (!f) return null;
  return (
    <section className="rounded-lg border border-border bg-card p-4">
      <h2 className="mb-2 text-sm font-semibold">{title} (최근 {f.days}일, 서로 다른 세션 수)</h2>
      <table className="w-full text-sm">
        <tbody>
          {f.steps.map((s) => (
            <tr key={s.action} className="border-t border-border">
              <td className="py-1">{STEP_KO[s.action] || s.action}</td>
              <td className="py-1 text-right tabular-nums">{s.sessions}</td>
              <td className="py-1 text-right tabular-nums text-muted-foreground">
                {s.rate_from_prev == null ? "" : `${Math.round(s.rate_from_prev * 100)}%`}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {Object.keys(f.first_step_by_trigger).length > 0 && (
        <p className="mt-2 text-xs text-muted-foreground">
          시작 위치: {Object.entries(f.first_step_by_trigger).map(([k, v]) => `${k || "모름"} ${v}`).join(" · ")}
        </p>
      )}
    </section>
  );
}

export default function AdminBusinessPage() {
  const [items, setItems] = useState<Inquiry[]>([]);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [filter, setFilter] = useState<string>("");
  const [biz, setBiz] = useState<Funnel | null>(null);
  const [pay, setPay] = useState<Funnel | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const q = filter ? `?status=${filter}` : "";
      const [inq, b, p] = await Promise.all([
        adminFetch<{ items: Inquiry[]; counts: Record<string, number> }>(`/admin/business/inquiries${q}`),
        adminFetch<Funnel>("/admin/business/funnel"),
        adminFetch<Funnel>("/admin/paywall/funnel"),
      ]);
      setItems(inq.items);
      setCounts(inq.counts);
      setBiz(b);
      setPay(p);
      setErr(null);
    } catch (e) {
      setErr(String(e));
    }
  }, [filter]);

  useEffect(() => {
    void load();
  }, [load]);

  async function patch(id: number, body: { status?: string; admin_note?: string }) {
    try {
      const updated = await adminFetch<Inquiry>(`/admin/business/inquiries/${id}`, { method: "PATCH", body });
      setItems((v) => v.map((x) => (x.id === id ? updated : x)));
    } catch (e) {
      setErr(String(e));
    }
  }

  return (
    <div className="space-y-6 p-4">
      <h1 className="text-xl font-bold">업무용 문의</h1>
      {err && <p className="text-sm text-red-500">{err}</p>}
      {biz && (
        <p className="text-sm">
          최근 {biz.days}일 문의 {biz.inquiries ?? 0}건 · 계약 {biz.won ?? 0}건 · 지금 업무용 계정 {biz.business_users ?? 0}개
          {biz.team_seats_trigger_met ? " · 팀 좌석 기능을 만들 기준(문의 5건 또는 계약 1건)을 넘었습니다" : ""}
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        <FunnelTable title="개인 결제 단계" f={pay} />
        <FunnelTable title="업무용 단계" f={biz} />
      </div>
      <div className="flex flex-wrap gap-2 text-sm">
        <button className={`rounded px-2 py-1 ${filter === "" ? "bg-primary text-primary-foreground" : "bg-muted"}`} onClick={() => setFilter("")}>
          전체
        </button>
        {STATUSES.map((s) => (
          <button key={s} className={`rounded px-2 py-1 ${filter === s ? "bg-primary text-primary-foreground" : "bg-muted"}`} onClick={() => setFilter(s)}>
            {STATUS_KO[s]} {counts[s] ?? 0}
          </button>
        ))}
      </div>
      <div className="space-y-3">
        {items.length === 0 && <p className="text-sm text-muted-foreground">문의가 없습니다.</p>}
        {items.map((i) => (
          <article key={i.id} className="rounded-lg border border-border bg-card p-4 text-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="font-medium">
                {i.company || i.name || i.email} <span className="text-muted-foreground">· {i.email}</span>
              </p>
              <select value={i.status} onChange={(e) => patch(i.id, { status: e.target.value })} className="rounded border border-border bg-background px-2 py-1">
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{STATUS_KO[s]}</option>
                ))}
              </select>
            </div>
            <p className="mt-1 text-xs text-muted-foreground">
              {new Date(i.created_at).toLocaleString("ko-KR")} · {[i.role, i.team_size && `${i.team_size}명`, i.lang, i.source].filter(Boolean).join(" · ")}
            </p>
            <p className="mt-2 whitespace-pre-wrap">{i.use_case}</p>
            {i.interests && i.interests.length > 0 && <p className="mt-1 text-xs">필요한 기능: {i.interests.join(", ")}</p>}
            <textarea
              defaultValue={i.admin_note || ""}
              placeholder="메모 (칸을 벗어나면 저장)"
              onBlur={(e) => e.target.value !== (i.admin_note || "") && patch(i.id, { admin_note: e.target.value })}
              className="mt-2 w-full rounded border border-border bg-background px-2 py-1 text-xs"
              rows={2}
            />
          </article>
        ))}
      </div>
    </div>
  );
}
