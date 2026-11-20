"use client";

import Link from "next/link";
import { useAppStore } from "@/lib/store";
import { t } from "@/lib/i18n";
import { CONTACT_EMAIL } from "@/lib/legal-data";

/**
 * 공개 계정 삭제 안내 페이지 (로그인 불필요).
 * Google Play 데이터 보안 양식의 "계정 삭제 URL"·"데이터 삭제 URL"이 가리키는 곳.
 * 2026-11-20: 로그인해야 열리는 /settings 를 적어 두었다가 "404 / 유효하지 않은 링크"로 정책 위반 통보를 받았다.
 */
export default function AccountDeletionPage() {
  const lang = useAppStore((s) => s.lang);
  const subject = encodeURIComponent(lang === "en" ? "Account deletion request (WeWantPeace)" : "계정 삭제 요청 (위원트피스)");

  const sections: { title: string; body: string }[] = [
    { title: t(lang, "account_deletion_app_title"), body: t(lang, "account_deletion_app_steps") },
    { title: t(lang, "account_deletion_email_title"), body: t(lang, "account_deletion_email_steps") },
    { title: t(lang, "account_deletion_deleted_title"), body: t(lang, "account_deletion_deleted") },
    { title: t(lang, "account_deletion_retained_title"), body: t(lang, "account_deletion_retained") },
  ];

  return (
    <div className="min-h-screen bg-background">
      <div className="mx-auto max-w-2xl px-4 py-8">
        <h1 className="text-xl font-bold mb-3">{t(lang, "account_deletion_title")}</h1>
        <p className="text-sm text-muted-foreground mb-6 leading-relaxed">{t(lang, "account_deletion_intro")}</p>

        <div className="space-y-4">
          {sections.map((s, i) => (
            <div key={s.title} className="rounded-xl border border-border bg-card p-5">
              <h2 className="text-sm font-bold mb-3 text-primary">{s.title}</h2>
              <p className="text-sm text-muted-foreground leading-relaxed whitespace-pre-line">{s.body}</p>
              {i === 1 && (
                <a
                  href={`mailto:${CONTACT_EMAIL}?subject=${subject}`}
                  className="mt-4 inline-block rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:opacity-90"
                >
                  {t(lang, "account_deletion_email_button")} — {CONTACT_EMAIL}
                </a>
              )}
            </div>
          ))}
        </div>

        <div className="mt-8 text-center text-xs text-muted-foreground">
          <Link href="/privacy" className="hover:underline">{t(lang, "privacy_title")}</Link>
          {" · "}
          <Link href="/terms" className="hover:underline">{t(lang, "privacy_terms_link")}</Link>
        </div>
      </div>
    </div>
  );
}
