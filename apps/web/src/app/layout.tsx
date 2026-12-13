import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Relaydesk — Local-first AI Teammate Platform",
  description:
    "Give a bot an outcome, follow its plan, take control if needed, and approve every external deliverable.",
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

