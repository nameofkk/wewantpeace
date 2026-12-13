import type { Metadata } from "next";
import BusinessClient from "./client";

export const metadata: Metadata = {
  title: "WeWantPeace for teams",
  description: "Place alerts for teams, Slack and Teams webhooks, CSV export and API. Contact us for pricing.",
  alternates: { canonical: "/business" },
};

export default function BusinessPage() {
  return <BusinessClient />;
}
