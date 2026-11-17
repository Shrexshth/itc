import "@/styles/globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "7teen ITC Follow-up Portal",
  description: "Enterprise Input Tax Credit reconciliation and vendor follow-up automation.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-surface-bg text-content-text antialiased">
        {children}
      </body>
    </html>
  );
}
