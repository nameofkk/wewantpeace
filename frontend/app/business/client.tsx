"use client";

/**
 * 업무용 안내 + 문의 (PRD B-1). 가격은 "월 49달러부터, 3명"만 보여 주고 최종 가격은 문의 뒤 정한다.
 * 숫자는 서버 GET /business/info 의 plan.prices.monthly_from·seats_included (entitlements.py 한 곳).
 * 서버: GET /business/info, POST /business/inquiries (숨은 칸 website 는 봇 걸러내기용, 사람에게 안 보임).
 * 결제 단계 기록: 들어오면 business_view, 보내면 서버가 inquiry 를 남긴다.
 * 모양은 디자인 세션이 다듬는다 (docs/design-handoff-pricing-1214.md).
 */
import Link from "next/link";
import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { t, type TranslationKey } from "@/lib/i18n";
import { useAppStore } from "@/lib/store";
import { logPaywall, pricingApi } from "@/lib/v2/pricing";

const INTERESTS = ["place_alerts", "team_alerts", "csv", "api", "sector_analysis", "checkin_broadcast"] as const;
const TEAM_SIZES = ["1-2", "3-10", "11-50", "51+"] as const;
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

interface Limits {
  places: number;
  team_recipients: number;
  team_webhooks: number;
  history_days: number;
  sectors: number;
  safety_contacts: number;
}

function BusinessInner() {
  const lang = useAppStore((s) => s.lang);
  const params = useSearchParams();
  const from = params.get("from") || "direct";
  const [lim, setLim] = useState<Limits | null>(null);
  const [price, setPrice] = useState<{ from: number; seats: number } | null>(null);
  const [form, setForm] = useState({ email: "", name: "", company: "", role: "", team_size: "", use_case: "", website: "" });
  const [interests, setInterests] = useState<string[]>([]);
  const [state, setState] = useState<"idle" | "sending" | "sent">("idle");
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    logPaywall("business_view", from, { plan: "business" });
    pricingApi.businessInfo().then((r) => {
      if (!r.ok) return;
      const d = r.data as { limits: Limits; plan?: { prices?: { monthly_from?: number }; seats_included?: number } };
      setLim(d.limits);
      const cents = d.plan?.prices?.monthly_from;
      if (cents) setPrice({ from: cents / 100, seats: d.plan?.seats_included || 3 });
    });
  }, [from]);

  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setForm((f) => ({ ...f, [k]: e.target.value }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr(null);
    if (!form.email.trim() || !form.use_case.trim()) return setErr(t(lang, "biz_required"));
    if (!EMAIL_RE.test(form.email.trim())) return setErr(t(lang, "biz_invalid_email"));
    setState("sending");
    const r = await pricingApi.sendInquiry({
      email: form.email.trim(),
      use_case: form.use_case.trim(),
      name: form.name.trim() || undefined,
      company: form.company.trim() || undefined,
      role: form.role.trim() || undefined,
      team_size: (form.team_size || undefined) as (typeof TEAM_SIZES)[number] | undefined,
      interests,
      lang,
      source: from,
      website: form.website || undefined,
    });
    if (r.ok) setState("sent");
    else {
      setState("idle");
      setErr(t(lang, r.status === 422 ? "biz_invalid_email" : r.status === 429 ? "biz_too_many" : "biz_error"));
    }
  }

  const inc: [TranslationKey, number | null][] = lim
    ? [
        ["biz_inc_places", lim.places],
        ["biz_inc_team", lim.team_recipients],
        ["biz_inc_webhooks", lim.team_webhooks],
        ["biz_inc_history", lim.history_days],
        ["biz_inc_sectors", lim.sectors],
        ["biz_inc_safety", lim.safety_contacts],
        ["biz_inc_export", null],
        ["biz_inc_license", null],
      ]
    : [];
  const field = "w-full rounded-md border border-border bg-background px-3 py-2 text-sm";

  return (
    <main className="min-h-screen bg-background">
      <div className="mx-auto max-w-2xl px-4 py-10">
        <Link href="/v2" className="text-xs text-muted-foreground hover:text-foreground">WeWantPeace</Link>
        <h1 className="mt-2 text-2xl font-bold">{t(lang, "biz_title")}</h1>
        <p className="mt-2 text-sm text-muted-foreground">{t(lang, "biz_lead")}</p>
        {price && (
          <p className="mt-3 text-base font-semibold">
            {t(lang, "biz_price", { price: `$${price.from % 1 ? price.from.toFixed(2) : price.from}`, n: price.seats })}
          </p>
        )}

        <div className="mt-8 grid gap-6 sm:grid-cols-2">
          <section>
            <h2 className="mb-2 text-sm font-semibold">{t(lang, "biz_includes")}</h2>
            <ul className="space-y-1 text-sm">
              {inc.map(([k, n]) => (
                <li key={k}>{n == null ? t(lang, k) : t(lang, k, { n })}</li>
              ))}
            </ul>
          </section>
          <section>
            <h2 className="mb-2 text-sm font-semibold">{t(lang, "biz_not_offered")}</h2>
            <ul className="space-y-1 text-sm text-muted-foreground">
              <li>{t(lang, "biz_no_sms")}</li>
              <li>{t(lang, "biz_no_sla")}</li>
              <li>{t(lang, "biz_no_analyst")}</li>
              <li>{t(lang, "biz_no_advice")}</li>
            </ul>
          </section>
        </div>

        <section className="mt-10 rounded-lg border border-border bg-card p-4">
          <h2 className="text-lg font-semibold">{t(lang, "biz_form_title")}</h2>
          {state === "sent" ? (
            <div className="mt-3" role="status">
              <p className="font-medium">{t(lang, "biz_sent_title")}</p>
              <p className="mt-1 text-sm text-muted-foreground">{t(lang, "biz_sent_desc")}</p>
            </div>
          ) : (
            <form className="mt-4 space-y-3" onSubmit={submit} noValidate>
              <label className="block text-sm">
                {t(lang, "biz_email")} *
                <input type="email" autoComplete="email" required className={field} value={form.email} onChange={set("email")} maxLength={256} />
              </label>
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="block text-sm">
                  {t(lang, "biz_name")}
                  <input className={field} autoComplete="name" value={form.name} onChange={set("name")} maxLength={120} />
                </label>
                <label className="block text-sm">
                  {t(lang, "biz_company")}
                  <input className={field} autoComplete="organization" value={form.company} onChange={set("company")} maxLength={160} />
                </label>
                <label className="block text-sm">
                  {t(lang, "biz_role")}
                  <input className={field} autoComplete="organization-title" value={form.role} onChange={set("role")} maxLength={120} />
                </label>
                <label className="block text-sm">
                  {t(lang, "biz_team_size")}
                  <select className={field} value={form.team_size} onChange={set("team_size")}>
                    <option value="">-</option>
                    {TEAM_SIZES.map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </label>
              </div>
              <label className="block text-sm">
                {t(lang, "biz_use_case")} *
                <textarea className={field} rows={4} required value={form.use_case} onChange={set("use_case")} maxLength={2000} placeholder={t(lang, "biz_use_case_hint")} />
              </label>
              <fieldset className="text-sm">
                <legend className="mb-1">{t(lang, "biz_interests")}</legend>
                <div className="flex flex-wrap gap-x-4 gap-y-1">
                  {INTERESTS.map((k) => (
                    <label key={k} className="inline-flex items-center gap-1">
                      <input
                        type="checkbox"
                        checked={interests.includes(k)}
                        onChange={(e) => setInterests((v) => (e.target.checked ? [...v, k] : v.filter((x) => x !== k)))}
                      />
                      {t(lang, `biz_int_${k}` as TranslationKey)}
                    </label>
                  ))}
                </div>
              </fieldset>
              {/* 봇 걸러내기: 사람에게는 보이지 않는 칸 */}
              <input
                type="text"
                name="website"
                tabIndex={-1}
                autoComplete="off"
                aria-hidden="true"
                className="absolute left-[-10000px] h-px w-px overflow-hidden"
                value={form.website}
                onChange={set("website")}
              />
              {err && <p className="text-sm text-red-500" role="alert">{err}</p>}
              <p className="text-xs text-muted-foreground">{t(lang, "biz_privacy")}</p>
              <button type="submit" disabled={state === "sending"} className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground disabled:opacity-60">
                {state === "sending" ? t(lang, "biz_sending") : t(lang, "biz_submit")}
              </button>
            </form>
          )}
        </section>
      </div>
    </main>
  );
}

export default function BusinessClient() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-background" />}>
      <BusinessInner />
    </Suspense>
  );
}
