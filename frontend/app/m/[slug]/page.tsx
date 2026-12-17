import type { Metadata } from "next";
import MomentClient from "./client";

export const metadata: Metadata = { title: "News at that moment | WeWantPeace", robots: { index: false, follow: false } };

export default function MomentPage({ params }: { params: { slug: string } }) {
  const { slug } = params;
  return <MomentClient slug={slug} />;
}
