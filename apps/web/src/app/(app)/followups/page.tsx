"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { DateTime } from "@/components/ui/DateTime";
import {
  LayoutGrid,
  List,
  Filter,
  Pause,
  Play,
  ArrowRight,
  Clock,
  AlertCircle,
  CheckCircle2,
} from "lucide-react";
import { mockCases } from "../../../../tests/mocks/data";

type ViewMode = "kanban" | "table";

export default function FollowupCasesPage() {
  const [view, setView] = useState<ViewMode>("kanban");
  const [cases] = useState(mockCases);

  const statuses = [
    { key: "not_contacted", label: "Not Contacted", color: "bg-surface-border/40" },
    { key: "contacted", label: "Contacted", color: "bg-brand-50" },
    { key: "replied", label: "Replied", color: "bg-brand-100/50" },
    { key: "promised", label: "Promised", color: "bg-status-ok/10" },
    { key: "claims_filed", label: "Claims Filed", color: "bg-status-warn/10" },
    { key: "disputed", label: "Disputed", color: "bg-status-bad/10" },
    { key: "escalated", label: "Escalated", color: "bg-status-bad/20" },
    { key: "resolved", label: "Resolved", color: "bg-status-ok/20" },
  ];

  return (
    <AppShell>
      <PageHeader
        title="Follow-up Cases"
        description="Monitor vendor communication status, promised return filing dates, and priority scores."
        actions={
          <div className="flex items-center gap-2">
            <div className="flex items-center rounded-lg border border-surface-border bg-surface-card p-0.5">
              <button
                onClick={() => setView("kanban")}
                className={`p-1.5 rounded-md text-xs font-semibold flex items-center gap-1 transition-colors ${
                  view === "kanban" ? "bg-navy-900 text-white" : "text-content-muted hover:text-navy-900"
                }`}
                title="Kanban Board View"
              >
                <LayoutGrid className="w-3.5 h-3.5" /> Kanban
              </button>
              <button
                onClick={() => setView("table")}
                className={`p-1.5 rounded-md text-xs font-semibold flex items-center gap-1 transition-colors ${
                  view === "table" ? "bg-navy-900 text-white" : "text-content-muted hover:text-navy-900"
                }`}
                title="Table List View"
              >
                <List className="w-3.5 h-3.5" /> Table
              </button>
            </div>

            <Link
              href="/followups/due"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
            >
              <Clock className="w-3.5 h-3.5 text-brand-600" /> Due Today (5)
            </Link>
          </div>
        }
      />

      {/* Kanban Board View per Section 9.4 */}
      {view === "kanban" ? (
        <div className="flex gap-4 overflow-x-auto pb-6 scrollbar-thin">
          {statuses.map((st) => {
            const columnCases = cases.filter((c) => c.status === st.key);
            const totalExposure = columnCases.reduce((sum, c) => sum + c.itcAtRisk, 0);

            return (
              <div
                key={st.key}
                className="w-72 flex-shrink-0 flex flex-col rounded-xl bg-surface-bg/80 border border-surface-border p-3"
              >
                {/* Column Header */}
                <div className="flex items-center justify-between pb-2 mb-2 border-b border-surface-border">
                  <div className="flex items-center gap-1.5">
                    <span className="text-xs font-bold text-navy-900">{st.label}</span>
                    <span className="rounded-full bg-surface-card border border-surface-border px-1.5 py-0.2 text-[10px] font-semibold text-content-muted">
                      {columnCases.length}
                    </span>
                  </div>
                  {totalExposure > 0 && (
                    <Money amount={totalExposure} shorthand className="text-[11px] font-semibold text-navy-900" />
                  )}
                </div>

                {/* Cards List */}
                <div className="space-y-2.5 flex-1 overflow-y-auto">
                  {columnCases.map((c) => (
                    <Link
                      key={c.id}
                      href={`/followups/${c.id}`}
                      className="block p-3.5 rounded-lg bg-surface-card border border-surface-border hover:border-brand-500 hover:shadow-sm transition-all"
                    >
                      <div className="flex items-start justify-between gap-2 mb-1.5">
                        <span className="text-xs font-bold text-navy-900 truncate">
                          {c.vendorName}
                        </span>
                        <ChannelIcon channel={c.channel} size="sm" />
                      </div>

                      <div className="flex items-baseline justify-between mb-2">
                        <span className="text-[11px] text-content-muted">ITC at Risk:</span>
                        <Money amount={c.itcAtRisk} shorthand className="text-xs font-bold text-navy-900" />
                      </div>

                      <div className="flex items-center justify-between text-[10px] text-content-muted border-t border-surface-border pt-2">
                        <span>Score: {c.priorityScore}/100</span>
                        <span>{c.attempts} touch{c.attempts !== 1 ? "es" : ""}</span>
                      </div>
                    </Link>
                  ))}
                  {columnCases.length === 0 && (
                    <div className="p-4 text-center text-xs text-content-muted/60 border border-dashed border-surface-border rounded-lg">
                      No cases
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        /* Table View */
        <div className="rounded-xl bg-surface-card border border-surface-border overflow-hidden">
          <table className="w-full text-xs text-left">
            <thead className="bg-brand-50/70 border-b border-surface-border text-content-muted uppercase font-semibold">
              <tr>
                <th className="p-3">Vendor</th>
                <th className="p-3">Status</th>
                <th className="p-3">ITC at Risk</th>
                <th className="p-3">Channel</th>
                <th className="p-3">Touches</th>
                <th className="p-3">Priority</th>
                <th className="p-3">Owner</th>
                <th className="p-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-surface-border">
              {cases.map((c) => (
                <tr key={c.id} className="hover:bg-brand-50/50">
                  <td className="p-3 font-semibold text-navy-900">{c.vendorName}</td>
                  <td className="p-3">
                    <StatusPill status="warn" label={c.status.replace("_", " ")} size="sm" />
                  </td>
                  <td className="p-3">
                    <Money amount={c.itcAtRisk} />
                  </td>
                  <td className="p-3">
                    <ChannelIcon channel={c.channel} size="sm" showLabel />
                  </td>
                  <td className="p-3 tabular-nums">{c.attempts}</td>
                  <td className="p-3 tabular-nums font-semibold">{c.priorityScore}/100</td>
                  <td className="p-3 text-content-muted">{c.owner}</td>
                  <td className="p-3 text-right">
                    <Link
                      href={`/followups/${c.id}`}
                      className="text-xs font-semibold text-brand-600 hover:text-brand-700"
                    >
                      Open
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </AppShell>
  );
}
