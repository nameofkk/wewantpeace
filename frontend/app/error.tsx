"use client";

import { useEffect, useState } from "react";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

function OldError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  const [isKo, setIsKo] = useState(true);

  useEffect(() => {
    console.error("Unhandled error:", error);
    setIsKo(navigator.language?.startsWith("ko") ?? true);
  }, [error]);

  return (
    <div style={{ padding: "2rem", textAlign: "center" }}>
      <h2>{isKo ? "문제가 발생했습니다" : "Something went wrong"}</h2>
      <p style={{ color: "#666", margin: "1rem 0" }}>
        {isKo ? "잠시 후 다시 시도해주세요" : "Please try again later"}
      </p>
      <button
        onClick={reset}
        style={{
          padding: "0.5rem 1.5rem",
          borderRadius: "8px",
          border: "1px solid #ddd",
          background: "#f5f5f5",
          cursor: "pointer",
        }}
      >
        {isKo ? "다시 시도" : "Try again"}
      </button>
    </div>
  );
}

// 첫 화면 전환 스위치가 켜지면 새 디자인의 오류 화면(디자인 시안 pages.html#error)으로 (지시문 5-1).
// 참조 번호는 서버 오류일 때만 생기는 digest. "Try again" 은 주소를 새로 연다
// (시안 스크립트가 붙인 전역 이벤트가 남은 채로 옛 화면을 다시 그리지 않도록).
export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    if (V2_HOME) console.error("Unhandled error:", error);
  }, [error]);
  return V2_HOME ? <V2Pages k="error" errRef={error.digest} /> : <OldError error={error} reset={reset} />;
}
