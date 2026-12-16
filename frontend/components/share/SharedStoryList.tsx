"use client";

/**
 * 여행 카드(/trip/[slug])·그 순간 공유(/m/[slug])가 같이 쓰는 소식 목록.
 * 요금제 개편(2026-12-14)에서 동작만 먼저 만들었다. 모양은 디자인 세션이 /v2 와 맞춘다
 * (docs/design-handoff-pricing-1214.md).
 */
import { t, type Lang } from "@/lib/i18n";

export interface SharedStory {
  id: string;
  title: string;
  title_ko?: string | null;
  country_code?: string | null;
  level: number;
  independent_sources: number;
  outlets: { name: string; url?: string | null }[];
  last_event_at: string;
}

export function SharedStoryList({ items, lang, empty }: { items: SharedStory[]; lang: Lang; empty: string }) {
  if (!items.length) return <p className="text-sm text-muted-foreground">{empty}</p>;
  return (
    <ul className="space-y-3">
      {items.map((s) => (
        <li key={s.id} className="rounded-lg border border-border bg-card p-3">
          <p className="text-sm font-medium leading-snug">{(lang === "ko" && s.title_ko) || s.title}</p>
          <p className="mt-1 text-xs text-muted-foreground">
            {[
              s.country_code,
              t(lang, "share_level", { n: s.level }),
              t(lang, "share_sources", { n: s.independent_sources }),
              new Date(s.last_event_at).toLocaleString(lang === "ko" ? "ko-KR" : "en-US", { dateStyle: "medium", timeStyle: "short" }),
            ]
              .filter(Boolean)
              .join(" · ")}
          </p>
          {s.outlets.length > 0 && (
            <p className="mt-1 text-xs text-muted-foreground">
              {s.outlets.slice(0, 3).map((o, i) => (
                <span key={o.name}>
                  {i > 0 && ", "}
                  {o.url ? (
                    <a href={o.url} target="_blank" rel="noopener noreferrer nofollow" className="underline underline-offset-2">
                      {o.name}
                    </a>
                  ) : (
                    o.name
                  )}
                </span>
              ))}
            </p>
          )}
        </li>
      ))}
    </ul>
  );
}
