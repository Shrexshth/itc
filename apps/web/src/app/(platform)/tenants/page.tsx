"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { ShieldAlert, Plus, Eye, UserCheck, RotateCcw } from "lucide-react";

export default function PlatformTenantsPage() {
  const [tenants] = useState([
    {
      id: "comp_01",
      name: "Acme Retail India Pvt Ltd",
      gstin: "27AABCA1234Z1Z9",
      plan: "Growth",
      status: "active",
      vendorsCount: 140,
      createdAt: "2026-11-01",
    },
    {
      id: "comp_02",
      name: "Sunrise Textiles Ltd",
      gstin: "24AAACS9988P1Z6",
      plan: "Enterprise",
      status: "active",
      vendorsCount: 420,
      createdAt: "2026-11-05",
    },
  ]);

  return (
    <AppShell userRole="platform_admin" userName="Platform Admin (7teen Core)">
      <div className="mb-6 p-3 rounded-lg bg-status-warn/10 border border-status-warn/20 text-xs text-status-warn flex items-center justify-between">
        <div className="flex items-center gap-2 font-semibold">
          <ShieldAlert className="w-4 h-4 flex-shrink-0" />
          <span>Platform Admin Console: Impersonation sessions are audited and time-boxed (Case A08).</span>
        </div>
      </div>

      <PageHeader
        title="Tenant Workspaces & Multi-Tenancy Management"
        description="Internal platform administration: Provision workspaces, manage plans, and inspect usage."
        actions={
          <div className="flex items-center gap-2">
            <button className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs">
              <RotateCcw className="w-3.5 h-3.5 text-brand-600" /> Replay Webhooks (O04)
            </button>
            <button className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm">
              <Plus className="w-3.5 h-3.5" /> Provision New Tenant
            </button>
          </div>
        }
      />

      <div className="rounded-xl bg-surface-card border border-surface-border overflow-hidden shadow-sm">
        <table className="w-full text-xs text-left">
          <thead className="bg-surface-bg text-content-muted border-b border-surface-border font-semibold">
            <tr>
              <th className="p-3">Company Name</th>
              <th className="p-3">GSTIN</th>
              <th className="p-3">Plan</th>
              <th className="p-3">Status</th>
              <th className="p-3">Vendors</th>
              <th className="p-3 text-right">Impersonation (A08)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-border">
            {tenants.map((t) => (
              <tr key={t.id} className="hover:bg-brand-50/40">
                <td className="p-3 font-semibold text-navy-900">{t.name}</td>
                <td className="p-3 font-mono text-content-muted">{t.gstin}</td>
                <td className="p-3 font-semibold text-brand-700">{t.plan}</td>
                <td className="p-3">
                  <StatusPill status="ok" label={t.status} size="sm" />
                </td>
                <td className="p-3 tabular-nums">{t.vendorsCount}</td>
                <td className="p-3 text-right">
                  <button className="inline-flex items-center gap-1 text-xs text-brand-600 hover:underline font-semibold">
                    <UserCheck className="w-3.5 h-3.5" /> Impersonate
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
