"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { DateTime } from "@/components/ui/DateTime";
import { Download, ScrollText, ShieldAlert } from "lucide-react";

interface AuditEntry {
  id: string;
  actor: string;
  action: string;
  entityType: string;
  entityId: string;
  timestamp: string;
  diffSummary: string;
  ip: string;
}

export default function AuditLogPage() {
  const [logs] = useState<AuditEntry[]>([
    {
      id: "aud_01",
      actor: "Priya Sharma (Accounts)",
      action: "RECON_RUN_TRIGGERED",
      entityType: "recon_runs",
      entityId: "run_01",
      timestamp: "2026-11-16T11:15:00Z",
      diffSummary: "Triggered reconciliation run for Nov 2026 (2,450 books vs 2,380 2B)",
      ip: "103.21.124.50",
    },
    {
      id: "aud_02",
      actor: "Amit Verma (Admin)",
      action: "CAMPAIGN_DISPATCHED",
      entityType: "campaigns",
      entityId: "cmp_901",
      timestamp: "2026-11-16T11:30:00Z",
      diffSummary: "Dispatched WhatsApp reminders to 14 priority vendors (F34 throttle active)",
      ip: "103.21.124.50",
    },
    {
      id: "aud_03",
      actor: "Kavita Rao (Purchase)",
      action: "CASE_PAUSED",
      entityType: "cases",
      entityId: "case_001",
      timestamp: "2026-11-16T14:25:00Z",
      diffSummary: "Paused automated chase: Vendor raised invoice cancellation dispute (F09)",
      ip: "103.21.124.52",
    },
  ]);

  const columns: ColumnDef<AuditEntry>[] = [
    {
      key: "timestamp",
      header: "Timestamp (IST)",
      render: (row) => <DateTime date={row.timestamp} includeTime className="tabular-nums" />,
    },
    {
      key: "actor",
      header: "Actor",
      render: (row) => (
        <div>
          <span className="font-semibold text-navy-900 block">{row.actor}</span>
          <span className="text-[10px] text-content-muted font-mono">{row.ip}</span>
        </div>
      ),
    },
    {
      key: "action",
      header: "Action Code",
      render: (row) => (
        <span className="font-mono text-[11px] font-bold text-brand-700 bg-brand-50 px-2 py-0.5 rounded border border-brand-100">
          {row.action}
        </span>
      ),
    },
    {
      key: "diffSummary",
      header: "Change Description / Payload Diff",
      render: (row) => <span className="text-xs text-content-text">{row.diffSummary}</span>,
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title="Immutable Audit Log"
        description="Append-only regulatory audit log recording every mutation, decision, status override, and user action."
        actions={
          <button className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors">
            <Download className="w-3.5 h-3.5" /> Export Audit Log (.csv)
          </button>
        }
      />

      <div className="mb-4 p-3 rounded-lg bg-surface-bg border border-surface-border flex items-center gap-2 text-xs text-content-muted">
        <ShieldAlert className="w-4 h-4 text-brand-600 flex-shrink-0" />
        <span>
          Audit logs are strictly append-only. UPDATE and DELETE database privileges are revoked at database engine level (Section 6.6 & 6.7).
        </span>
      </div>

      <DataTable columns={columns} data={logs} keyField="id" />
    </AppShell>
  );
}
