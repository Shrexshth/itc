"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { Money } from "@/components/ui/Money";
import { StatusPill } from "@/components/status/StatusPill";
import { Send, SkipForward, Pause, Edit3, ArrowLeft } from "lucide-react";

interface DueTask {
  id: string;
  vendorName: string;
  channel: string;
  scheduledFor: string;
  templateName: string;
  itcAtRisk: number;
  status: string;
}

export default function FollowupDuePage() {
  const [tasks] = useState<DueTask[]>([
    {
      id: "tsk_01",
      vendorName: "Apex Packaging Industries",
      channel: "whatsapp",
      scheduledFor: "Today, 10:30 IST",
      templateName: "First Reminder (Utility)",
      itcAtRisk: 245000,
      status: "queued",
    },
    {
      id: "tsk_02",
      vendorName: "Om Precision Tools",
      channel: "email",
      scheduledFor: "Today, 11:00 IST",
      templateName: "First Reminder (HTML)",
      itcAtRisk: 210000,
      status: "queued",
    },
    {
      id: "tsk_03",
      vendorName: "Shree Ganesh Logistics Solutions",
      channel: "whatsapp",
      scheduledFor: "Today, 14:00 IST",
      templateName: "Promise Check Reminder",
      itcAtRisk: 320000,
      status: "queued",
    },
  ]);

  const columns: ColumnDef<DueTask>[] = [
    {
      key: "vendorName",
      header: "Vendor",
      render: (row) => <span className="font-semibold text-navy-900">{row.vendorName}</span>,
    },
    {
      key: "channel",
      header: "Channel",
      render: (row) => <ChannelIcon channel={row.channel} size="sm" showLabel />,
    },
    {
      key: "scheduledFor",
      header: "Window & Time",
      render: (row) => (
        <span className="text-xs text-brand-700 bg-brand-50 px-2 py-0.5 rounded font-medium">
          {row.scheduledFor}
        </span>
      ),
    },
    {
      key: "templateName",
      header: "Approved Template",
      render: (row) => <span className="text-xs text-content-muted">{row.templateName}</span>,
    },
    {
      key: "itcAtRisk",
      header: "ITC Exposure",
      render: (row) => <Money amount={row.itcAtRisk} />,
    },
    {
      key: "actions",
      header: "Actions",
      className: "text-right",
      render: () => (
        <div className="flex items-center justify-end gap-2">
          <button
            className="p-1 rounded text-brand-600 hover:bg-brand-50"
            title="Send Now"
          >
            <Send className="w-3.5 h-3.5" />
          </button>
          <button
            className="p-1 rounded text-content-muted hover:bg-surface-bg"
            title="Skip Task"
          >
            <SkipForward className="w-3.5 h-3.5" />
          </button>
          <button
            className="p-1 rounded text-content-muted hover:bg-surface-bg"
            title="Pause Automation"
          >
            <Pause className="w-3.5 h-3.5" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title="Due Today Follow-up Queue"
        description="Outbound touches scheduled for dispatch during the active sending window (09:30 - 18:30 IST)."
        breadcrumbs={[
          { label: "Follow-up", href: "/followups" },
          { label: "Due Today" },
        ]}
      />

      {/* Counters bar */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="rounded-lg bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Tasks Due Today</span>
          <span className="text-2xl font-bold text-navy-900 mt-1 block">5</span>
        </div>
        <div className="rounded-lg bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Daily WhatsApp Cap</span>
          <span className="text-2xl font-bold text-status-ok mt-1 block">3 / 500 Used</span>
        </div>
        <div className="rounded-lg bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Current Window</span>
          <span className="text-xs font-bold text-navy-900 mt-2 block">
            09:30 to 18:30 IST (Active)
          </span>
        </div>
      </div>

      <DataTable columns={columns} data={tasks} keyField="id" selectable />
    </AppShell>
  );
}
