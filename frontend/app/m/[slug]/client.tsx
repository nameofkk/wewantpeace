"use client";

/** "그 순간" 공유 페이지 (PRD R-3). 서버 GET /share/moments/{slug}. 지구본에서 보기는 /v2?moment=slug */
import Link from "next/link";
import { useEffect, useState } from "react";
import { API_BASE } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAppStore } from "@/lib/store";
import { SharedStoryList, type SharedStory } from "@/components/share/SharedStoryList";

interface Moment {
  slug: string;
  at: string;
  note: string | null;
  view_count: number;
  items: SharedStory[];
}

export default function MomentClient({ slug }: { slug: string }) {
  const lang = useAppStore((s) => s.lang);
  const [m, setM] = useState<Moment | null>(null);
  const [state, setState] = useState<"loading" | "ok" | "missing">("loading");

  useEffect(() => {
    let alive = true;
    fetch(`${API_BASE}/share/moments/${encodeURIComponent(slug)}`)
      .then(async (r) => {
        if (!alive) return;
        if (!r.ok) return setState("missing");
        setM(await r.json());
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
        <p className="text-xs uppercase tracking-wide text-muted-foreground">{t(lang, "moment_title")}</p>
        {state === "loading" && <div className="mt-6 h-24 animate-pulse rounded-lg bg-muted" />}
        {state === "missing" && <p className="mt-6 text-sm text-muted-foreground">{t(lang, "trip_not_found")}</p>}
        {state === "ok" && m && (
          <>
            <h1 className="mt-2 text-2xl font-bold">
              <time dateTime={m.at}>
                {new Date(m.at).toLocaleString(lang === "ko" ? "ko-KR" : "en-US", { dateStyle: "long", timeStyle: "short" })}
              </time>
            </h1>
            {m.note && <p className="mt-2 text-sm">{m.note}</p>}
            <p className="mt-1 text-xs text-muted-foreground">{t(lang, "moment_views", { n: m.view_count })}</p>
            <div className="mt-6">
              <SharedStoryList items={m.items} lang={lang} empty={t(lang, "moment_none")} />
            </div>
            <Link
              href={`/v2?moment=${encodeURIComponent(m.slug)}`}
              className="mt-8 inline-block rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
            >
              {t(lang, "moment_open")}
            </Link>
          </>
        )}
      </div>
    </main>
  );
}
