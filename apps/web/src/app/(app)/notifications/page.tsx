"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DateTime } from "@/components/ui/DateTime";
import { Bell, Check, MessageSquare, AlertTriangle, Clock } from "lucide-react";

interface NotificationItem {
  id: string;
  title: string;
  description: string;
  timestamp: string;
  read: boolean;
  type: string;
  href: string;
}

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState<NotificationItem[]>([
    {
      id: "notif_01",
      title: "Vendor Promised Filing Date (F04)",
      description: "Shree Ganesh Logistics confirmed filing by 20 Nov 2026 via WhatsApp.",
      timestamp: "2026-11-15T09:40:00Z",
      read: false,
      type: "promise",
      href: "/followups/case_002",
    },
    {
      id: "notif_02",
      title: "Invoice Disputed by Supplier (F09)",
      description: "Bharat Electronics disputed invoices totaling ₹4,85,000. Automation paused.",
      timestamp: "2026-11-14T14:20:00Z",
      read: false,
      type: "dispute",
      href: "/followups/case_001",
    },
    {
      id: "notif_03",
      title: "Daily Follow-up Digest Available (09:30 IST)",
      description: "24 vendors pending, ₹42.5L ITC at risk, 7 promises due this week.",
      timestamp: "2026-11-14T04:00:00Z",
      read: true,
      type: "digest",
      href: "/dashboard",
    },
  ]);

  const markAllRead = () => {
    setNotifications(notifications.map((n) => ({ ...n, read: true })));
  };

  return (
    <AppShell>
      <PageHeader
        title="Internal Alerts & Notifications"
        description="Real-time operational alerts for vendor replies, broken promises, and Section 16(4) deadlines."
        actions={
          <button
            onClick={markAllRead}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
          >
            <Check className="w-3.5 h-3.5 text-status-ok" /> Mark All as Read
          </button>
        }
      />

      <div className="rounded-xl bg-surface-card border border-surface-border shadow-sm divide-y divide-surface-border overflow-hidden">
        {notifications.map((n) => (
          <Link
            key={n.id}
            href={n.href}
            className={`p-4 flex items-start gap-3 hover:bg-surface-bg/60 transition-colors block ${
              !n.read ? "bg-brand-50/30" : ""
            }`}
          >
            <div className="w-8 h-8 rounded-full bg-brand-50 text-brand-600 flex items-center justify-center flex-shrink-0 mt-0.5">
              <Bell className="w-4 h-4" />
            </div>

            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-bold text-navy-900">{n.title}</span>
                <DateTime date={n.timestamp} relative className="text-[11px] text-content-muted" />
              </div>
              <p className="text-xs text-content-muted leading-relaxed">{n.description}</p>
            </div>

            {!n.read && (
              <span className="w-2 h-2 rounded-full bg-brand-600 flex-shrink-0 mt-2" />
            )}
          </Link>
        ))}
      </div>
    </AppShell>
  );
}
