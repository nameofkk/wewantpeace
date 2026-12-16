"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useAppStore } from "@/lib/store";

// logo-mark.png: 510×510 정사각 줄 마크 (2026-12-16 새 로고). logo-eye.png 는 메일이 쓰는 넓은 판이라 그대로 둠
const RATIO = 1;

export function LogoIcon({ height = 32, hideText = false }: { height?: number; hideText?: boolean }) {
  const [tapped, setTapped] = useState(false);
  const lang = useAppStore((s) => s.lang);
  const width = Math.round(height * RATIO);

  const handleTap = () => {
    setTapped(true);
    setTimeout(() => setTapped(false), 250);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <Link
      href="/home"
      onClick={handleTap}
      aria-label={lang === "ko" ? "홈으로" : "Go to Home"}
      style={{
        display: "flex",
        alignItems: "center",
        gap: "2px",
        flexShrink: 0,
        opacity: tapped ? 0.6 : 1,
        transition: "opacity 0.15s",
        pointerEvents: "auto",
        textDecoration: "none",
      }}
    >
      <div
        className="logo-radar-wrap"
        style={{
          position: "relative",
          width,
          height,
          flexShrink: 0,
          transform: tapped ? "scale(0.92)" : "scale(1)",
          transition: "transform 0.2s ease-out",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {/* 레이더 파동 링 */}
        <span className="logo-radar logo-radar--1" />
        <span className="logo-radar logo-radar--2" />
        <Image
          src="/logo-mark.png"
          alt="WeWantPeace"
          fill
          sizes={`${width}px`}
          priority
          className="object-contain"
          style={{ zIndex: 1 }}
        />
      </div>

      {!hideText && (
        <span
          style={{
            fontSize: "14px",
            fontWeight: 600,
            letterSpacing: "0.02em",
            color: "inherit",
            lineHeight: 1,
            whiteSpace: "nowrap",
          }}
        >
          WeWantPeace
        </span>
      )}
    </Link>
  );
}
