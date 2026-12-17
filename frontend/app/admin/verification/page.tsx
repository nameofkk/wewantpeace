"use client";

/**
 * 독자 검증 검토 화면 (PR #27 서버 기능)
 *
 * 독자가 /v2 에서 보낸 "출처 추가"(기사 링크)와 "오류 신고"를 운영자가 받아들이거나 거절한다.
 * - GET   /verification/review?status=&kind=&limit=&offset=
 * - PATCH /verification/review/{id}  { status, review_note?, change_log_id? }
 * 서버에 이 길이 아직 없으면(배포 전) 안내 문구만 보여 준다.
 */

import { useState, useEffect, useCallback } from "react";
import { ClipboardCheck, Loader2, ExternalLink } from "lucide-react";
import { t } from "@/lib/i18n";
import { useAdminStore } from "@/lib/admin-utils";
import { useAdminToast } from "@/components/ui/admin-toast";
import { req } from "@/lib/v2/team/http";

type Status = "pending" | "accepted" | "rejected";
type Kind = "" | "source" | "mistake";

interface ReviewItem {
  id: number;
  kind: "source" | "mistake";
  status: Status;
  cluster_id: string | null;
  cluster_title: string | null;
  country_code: string | null;
  url: string | null;
  domain: string | null;
  mistake_type: string | null;
  note: string | null;
  submitter_nickname: string | null;
  pending_on_cluster: number;
  review_note: string | null;
  change_log_id: number | null;
  created_at: string | null;
  reviewed_at: string | null;
}

const PAGE = 50;

const MISTAKE_KO: Record<string, string> = {
  wrong_topic: "주제가 다름",
  wrong_country: "나라가 다름",
  wrong_place: "장소가 다름",
  wrong_facts: "사실이 틀림",
  duplicate: "같은 소식 중복",
  other: "기타",
};

const ERR_KO: Record<string, string> = {
  already_reviewed: "이미 다른 운영자가 처리했습니다. 목록을 새로 불러옵니다.",
  outlet_already_accepted: "같은 매체가 이미 받아들여졌습니다. 거절로 처리해 주세요.",
  change_log_only_for_accepted_mistake: "정정 기록 번호는 오류 신고를 받아들일 때만 넣을 수 있습니다.",
  change_log_mismatch: "그 정정 기록 번호는 이 묶음 것이 아닙니다.",
  reviewer_only: "운영자 또는 관리자만 볼 수 있습니다.",
};

function when(iso: string | null): string {
  if (!iso) return "";
  return new Date(iso).toLocaleString("ko-KR");
}

export default function AdminVerificationPage() {
  const { lang } = useAdminStore();
  const { toast } = useAdminToast();
  const [status, setStatus] = useState<Status>("pending");
  const [kind, setKind] = useState<Kind>("");
  const [offset, setOffset] = useState(0);
  const [items, setItems] = useState<ReviewItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [missing, setMissing] = useState(false);
  const [denied, setDenied] = useState(false);
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [logIds, setLogIds] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState<number | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    const r = await req<{ items: ReviewItem[] }>("/verification/review", {
      auth: true,
      query: { status, kind: kind || undefined, limit: PAGE, offset },
    });
    if (r.ok) {
      setItems(r.data.items || []);
      setMissing(false);
      setDenied(false);
    } else {
      setItems([]);
      setMissing(r.missing);
      setDenied(r.status === 403 || r.status === 401);
    }
    setLoading(false);
  }, [status, kind, offset]);

  useEffect(() => {
    load();
  }, [load]);

  const decide = async (it: ReviewItem, next: "accepted" | "rejected") => {
    const note = (notes[it.id] || "").trim();
    const raw = (logIds[it.id] || "").trim();
    const logId = raw ? Number(raw) : null;
    if (raw && (!Number.isInteger(logId) || (logId as number) <= 0)) {
      toast("정정 기록 번호는 숫자로 넣어 주세요.", "error");
      return;
    }
    setBusy(it.id);
    const r = await req<{ id: number; status: Status }>(`/verification/review/${it.id}`, {
      method: "PATCH",
      auth: true,
      body: {
        status: next,
        review_note: note || null,
        ...(logId && next === "accepted" && it.kind === "mistake" ? { change_log_id: logId } : {}),
      },
    });
    setBusy(null);
    if (r.ok) {
      toast(next === "accepted" ? "받아들였습니다." : "거절했습니다.", "success");
      setItems((prev) => prev.filter((x) => x.id !== it.id));
      return;
    }
    toast(ERR_KO[r.code || ""] || `처리하지 못했습니다 (${r.status || "네트워크"}).`, "error");
    if (r.code === "already_reviewed") load();
  };

  const tabs: { key: Status; label: string }[] = [
    { key: "pending", label: "검토 대기" },
    { key: "accepted", label: "받아들임" },
    { key: "rejected", label: "거절함" },
  ];
  const kinds: { key: Kind; label: string }[] = [
    { key: "", label: "전체" },
    { key: "source", label: "출처 추가" },
    { key: "mistake", label: "오류 신고" },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-lg font-bold flex items-center gap-2">
          <ClipboardCheck className="h-5 w-5 text-primary" />
          {t(lang, "admin_verification")}
        </h1>
        <p className="text-sm text-muted-foreground mt-1">
          독자가 보낸 기사 링크와 오류 신고입니다. 받아들인 기사 링크만 화면의 출처 목록에 &quot;독자 추가&quot;로 붙습니다.
          적은 한 줄은 보낸 사람의 기여 목록에 그대로 보입니다.
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {tabs.map((tb) => (
          <button
            key={tb.key}
            onClick={() => { setStatus(tb.key); setOffset(0); }}
            className={`rounded-lg px-3 py-1.5 text-sm border ${status === tb.key ? "border-primary bg-primary/10 text-foreground" : "border-border text-muted-foreground hover:text-foreground"}`}
          >
            {tb.label}
          </button>
        ))}
        <span className="mx-1 h-5 w-px bg-border" />
        {kinds.map((k) => (
          <button
            key={k.key || "all"}
            onClick={() => { setKind(k.key); setOffset(0); }}
            className={`rounded-lg px-3 py-1.5 text-sm border ${kind === k.key ? "border-primary bg-primary/10 text-foreground" : "border-border text-muted-foreground hover:text-foreground"}`}
          >
            {k.label}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
        </div>
      ) : missing ? (
        <div className="rounded-xl border border-border bg-card p-6 text-sm text-muted-foreground">
          서버에 검토 기능이 아직 배포되지 않았습니다. 독자 검증 서버 변경(0068 마이그레이션)이 배포되면 여기에 목록이 나옵니다.
        </div>
      ) : denied ? (
        <div className="rounded-xl border border-border bg-card p-6 text-sm text-muted-foreground">
          {ERR_KO.reviewer_only}
        </div>
      ) : items.length === 0 ? (
        <div className="text-center py-12 text-muted-foreground text-sm">
          {status === "pending" ? "검토할 항목이 없습니다." : "항목이 없습니다."}
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((it) => (
            <div key={it.id} className="rounded-xl border border-border bg-card p-4 space-y-2.5">
              <div className="flex flex-wrap items-center gap-2 text-[12px] text-muted-foreground">
                <span className="rounded-md border border-border px-1.5 py-0.5 text-foreground">
                  {it.kind === "source" ? "출처 추가" : "오류 신고"}
                </span>
                {it.mistake_type && <span>{MISTAKE_KO[it.mistake_type] || it.mistake_type}</span>}
                {it.country_code && <span>{it.country_code}</span>}
                <span>{it.submitter_nickname || "알 수 없음"}</span>
                <span>{when(it.created_at)}</span>
                {it.pending_on_cluster > 1 && (
                  <span className="text-amber-500">같은 묶음에 대기 {it.pending_on_cluster}건</span>
                )}
              </div>

              <div className="text-sm font-medium">
                {it.cluster_id ? (
                  <a href={`/issues/${it.cluster_id}`} target="_blank" rel="noreferrer" className="hover:underline">
                    {it.cluster_title || it.cluster_id}
                  </a>
                ) : (
                  <span className="text-muted-foreground">묶음이 지워졌습니다 ({it.cluster_title || "제목 없음"})</span>
                )}
              </div>

              {it.url && (
                <a
                  href={it.url}
                  target="_blank"
                  rel="noreferrer noopener"
                  className="flex items-center gap-1 text-sm text-primary break-all hover:underline"
                >
                  <ExternalLink className="h-3.5 w-3.5 shrink-0" />
                  {it.domain ? `${it.domain} · ` : ""}{it.url}
                </a>
              )}
              {it.note && <p className="text-sm whitespace-pre-wrap">{it.note}</p>}

              {status === "pending" ? (
                <div className="space-y-2 pt-1">
                  <input
                    value={notes[it.id] || ""}
                    onChange={(e) => setNotes((p) => ({ ...p, [it.id]: e.target.value }))}
                    maxLength={300}
                    placeholder="보낸 사람에게 보일 한 줄 (선택, 영어 권장)"
                    className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
                  />
                  {it.kind === "mistake" && (
                    <input
                      value={logIds[it.id] || ""}
                      onChange={(e) => setLogIds((p) => ({ ...p, [it.id]: e.target.value }))}
                      inputMode="numeric"
                      placeholder="고친 정정 기록 번호 (선택, 받아들일 때만)"
                      className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
                    />
                  )}
                  <div className="flex gap-2">
                    <button
                      disabled={busy === it.id}
                      onClick={() => decide(it, "accepted")}
                      className="rounded-lg bg-primary px-3 py-1.5 text-sm text-primary-foreground disabled:opacity-50"
                    >
                      받아들이기
                    </button>
                    <button
                      disabled={busy === it.id}
                      onClick={() => decide(it, "rejected")}
                      className="rounded-lg border border-border px-3 py-1.5 text-sm disabled:opacity-50"
                    >
                      거절하기
                    </button>
                  </div>
                </div>
              ) : (
                <div className="text-[12px] text-muted-foreground space-y-0.5">
                  <div>처리: {when(it.reviewed_at)}{it.change_log_id ? ` · 정정 기록 #${it.change_log_id}` : ""}</div>
                  {it.review_note && <div>남긴 한 줄: {it.review_note}</div>}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {!loading && !missing && !denied && (offset > 0 || items.length === PAGE) && (
        <div className="flex justify-center gap-2">
          <button
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - PAGE))}
            className="rounded-lg border border-border px-3 py-1.5 text-sm disabled:opacity-40"
          >
            이전
          </button>
          <button
            disabled={items.length < PAGE}
            onClick={() => setOffset(offset + PAGE)}
            className="rounded-lg border border-border px-3 py-1.5 text-sm disabled:opacity-40"
          >
            다음
          </button>
        </div>
      )}
    </div>
  );
}
