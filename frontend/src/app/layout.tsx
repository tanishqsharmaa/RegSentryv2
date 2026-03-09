import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RegSentry — Guarding Your Regulatory Compliance",
  description: "Automated regulatory document change detection, classification, and alerting. Detect material vs cosmetic changes instantly.",
  keywords: "regulatory compliance, document change detection, regulatory intelligence, compliance automation",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
