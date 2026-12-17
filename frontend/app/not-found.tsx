"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, AlertTriangle } from "lucide-react";
import { useAppStore } from "@/lib/store";
import { t } from "@/lib/i18n";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

function OldNotFound() {
  const lang = useAppStore((s) => s.lang);

  return (
    <div className="flex flex-col items-center justify-center min-h-screen px-6 text-center">
      <AlertTriangle className="h-16 w-16 text-muted-foreground mb-4" />
      <h1 className="text-4xl font-bold mb-2">404</h1>
      <p className="text-lg font-medium mb-1">{t(lang, "not_found_title")}</p>
      <p className="text-sm text-muted-foreground mb-8">
        {t(lang, "not_found_message")}
      </p>
      <Link
        href="/"
        className="flex items-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
      >
        <Home className="h-4 w-4" />
        {t(lang, "not_found_go_home")}
      </Link>
    </div>
  );
}

// 없는 이슈 주소(/issues/{id}): 시안의 "이 이야기는 더 없습니다" 장 (합쳐졌거나 검토 뒤 내린 이야기)
const ISSUE_PATH = /^\/issues\/(?!view\/?$|country-view\/?$|country(\/|$))[^/]+\/?$/;

function V2NotFound() {
  const path = usePathname() || "/";
  return ISSUE_PATH.test(path) ? <V2Pages k="issue" a="x" /> : <V2Pages k="notfound" />;
}

// 첫 화면 전환 스위치가 켜지면 새 디자인의 404(디자인 시안 pages.html#notfound)로 (지시문 5-1)
export default function NotFound() {
  return V2_HOME ? <V2NotFound /> : <OldNotFound />;
}
