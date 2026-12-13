"use client";

/** 여행 카드 공유 페이지 (PRD H-1·R-4). 서버 GET /share/trips/{slug}. 정확한 좌표는 서버가 주지 않는다. */
import Link from "next/link";
import { useEffect, useState } from "react";
import { API_BASE } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAppStore } from "@/lib/store";
import { SharedStoryList, type SharedStory } from "@/components/share/SharedStoryList";

interface TripCard {
  label: string | null;
  country_code: string | null;
  area_type: string;
  radius_km: number | null;
  starts_on: string | null;
  ends_on: string | null;
  verified_stories_7d: number;
  top: SharedStory[];
  advisory: { max_level: number } | null;
  attribution: string | null;
}

export default function TripClient({ slug }: { slug: string }) {
  const lang = useAppStore((s) => s.lang);
  const [card, setCard] = useState<TripCard | null>(null);
  const [state, setState] = useState<"loading" | "ok" | "missing">("loading");

  useEffect(() => {
    let alive = true;
    fetch(`${API_BASE}/share/trips/${encodeURIComponent(slug)}`)
      .then(async (r) => {
        if (!alive) return;
        if (!r.ok) return setState("missing");
        setCard(await r.json());
        setState("ok");
      })
      .catch(() => alive && setState("missing"));
    return () => {
      alive = false;
    };
  }, [slug]);

  return (
    <main className="min-h-screen bg-background">
      <div className="mx-auto max-w-xl px-4 py-10">
        <p className="text-xs uppercase tracking-wide text-muted-foreground">{t(lang, "trip_title")}</p>
        {state === "loading" && <div className="mt-6 h-24 animate-pulse rounded-lg bg-muted" />}
        {state === "missing" && <p className="mt-6 text-sm text-muted-foreground">{t(lang, "trip_not_found")}</p>}
        {state === "ok" && card && (
          <>
            <h1 className="mt-2 text-2xl font-bold">{card.label || card.country_code}</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              {[
                card.country_code,
                card.radius_km ? t(lang, "trip_radius", { n: card.radius_km }) : null,
                card.starts_on && card.ends_on ? `${card.starts_on} ~ ${card.ends_on}` : null,
              ]
                .filter(Boolean)
                .join(" · ")}
            </p>
            {card.advisory && (
              <p className="mt-3 inline-block rounded-md border border-border px-2 py-1 text-xs">
                {t(lang, "trip_advisory", { n: card.advisory.max_level })}
              </p>
            )}
            <p className="mt-6 text-sm font-semibold">{t(lang, "trip_verified_7d", { n: card.verified_stories_7d })}</p>
            <h2 className="mt-4 mb-2 text-sm font-semibold">{t(lang, "trip_top")}</h2>
            <SharedStoryList items={card.top} lang={lang} empty={t(lang, "trip_none")} />
            {card.attribution && <p className="mt-6 text-[11px] text-muted-foreground">{card.attribution}</p>}
          </>
        )}
        <Link href="/v2" className="mt-8 inline-block rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground">
          {t(lang, "trip_cta")}
        </Link>
      </div>
    </main>
  );
}
