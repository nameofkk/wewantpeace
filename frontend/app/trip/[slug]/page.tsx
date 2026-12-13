import type { Metadata } from "next";
import TripClient from "./client";

// 개인이 공유한 여행 카드라 검색에 올리지 않는다
export const metadata: Metadata = { title: "Trip update | WeWantPeace", robots: { index: false, follow: false } };

export default function TripPage({ params }: { params: { slug: string } }) {
  const { slug } = params;
  return <TripClient slug={slug} />;
}
