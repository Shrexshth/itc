"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import {
  AlertTriangle,
  Upload,
  ArrowRight,
  TrendingDown,
  TrendingUp,
  Clock,
  ShieldCheck,
  CheckCircle2,
  Calendar,
  XCircle,
  MessageSquare,
  Phone,
  Mail,
} from "lucide-react";
import { mockDashboardData } from "../../../../tests/mocks/data";

export default function DashboardPage() {
  const [data] = useState(mockDashboardData);

  return (
    <AppShell>
      <PageHeader
        title="Dashboard"
        description="Real-time ITC risk posture, reconciliation summary, and follow-up pipeline for Nov 2026."
        actions={
          <div className="flex items-center gap-2">
            <Link
              href="/uploads/new"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
            >
              <Upload className="w-3.5 h-3.5" />
              Upload Register / 2B
            </Link>
            <Link
              href="/reconciliation/run_01"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-surface-card border border-surface-border text-navy-900 rounded-md text-xs font-semibold hover:bg-surface-bg transition-colors"
            >
              View Recon Results
            </Link>
          </div>
        }
      />

      {/* 4 Stat Cards per Section 9.4 */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard
          title="ITC at Risk"
          value={data.stats.itcAtRisk}
          isCurrency
          trend={{ value: data.trends.itcAtRiskDelta, isPositiveGood: false, label: "vs last month" }}
          subtitle="Total missing in GSTR-2B"
        />
        <StatCard
          title="ITC Recovered (Month)"
          value={data.stats.itcRecovered}
          isCurrency
          trend={{ value: data.trends.itcRecoveredDelta, isPositiveGood: true, label: "filed after chase" }}
          subtitle="Resolved via auto-2B"
        />
        <StatCard
          title="Vendors Pending"
          value={data.stats.vendorsPending}
          trend={{ value: data.trends.vendorsPendingDelta, isPositiveGood: false }}
          subtitle="Active open cases"
        />
        <StatCard
          title="Promises Due This Week"
          value={data.stats.promisesDueThisWeek}
          trend={{ value: data.trends.promisesDueDelta, isPositiveGood: true }}
          subtitle="Vendors committed to file"
        />
      </div>

      {/* Channel Health Strip */}
      <div className="rounded-lg bg-surface-card p-3 border border-surface-border shadow-xs mb-6 flex flex-wrap items-center justify-between gap-4 text-xs">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-navy-900">Follow-up Channels:</span>
          <span className="text-content-muted">Delivery & Automation Readiness</span>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-status-ok" />
            <MessageSquare className="w-3.5 h-3.5 text-status-ok" />
            <span className="font-medium text-navy-900">WhatsApp (Active)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-status-ok" />
            <Mail className="w-3.5 h-3.5 text-brand-600" />
            <span className="font-medium text-navy-900">Email (Verified)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-brand-500" />
            <Phone className="w-3.5 h-3.5 text-brand-500" />
            <span className="font-medium text-navy-900">Voice AI (Standby)</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Needs Attention List (Section 9.4) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="rounded-xl bg-surface-card border border-surface-border p-5 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-sm font-bold text-navy-900">Needs Immediate Attention</h2>
                <p className="text-[11px] text-content-muted">
                  Disputes, broken commitments, and invalid vendor contacts
                </p>
              </div>
              <Link
                href="/followups"
                className="text-xs text-brand-600 hover:text-brand-700 font-semibold flex items-center gap-1"
              >
                View all cases <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="divide-y divide-surface-border">
              {data.needsAttention.map((item) => (
                <div key={item.id} className="py-3 flex items-start justify-between gap-3 first:pt-0 last:pb-0">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-bold text-navy-900 truncate">
                        {item.vendorName}
                      </span>
                      <StatusPill
                        status={
                          item.type === "dispute"
                            ? "bad"
                            : item.type === "broken_promise"
                            ? "warn"
                            : "idle"
                        }
                        label={item.type.replace("_", " ")}
                        size="sm"
                      />
                    </div>
                    <p className="text-xs text-content-muted">{item.description}</p>
                    <div className="flex items-center gap-3 mt-1.5 text-[11px] text-content-muted">
                      <span>GSTIN: {item.gstin}</span>
                      <span>•</span>
                      <span>Deadline: {item.deadline}</span>
                    </div>
                  </div>

                  <div className="text-right flex-shrink-0">
                    <Money amount={item.amount} shorthand className="text-xs font-bold text-status-bad" />
                    <Link
                      href={`/followups/${item.id}`}
                      className="block text-[11px] text-brand-600 hover:underline mt-1 font-medium"
                    >
                      Resolve
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Priority Vendors Top 5 */}
        <div className="lg:col-span-5 space-y-4">
          <div className="rounded-xl bg-surface-card border border-surface-border p-5 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-sm font-bold text-navy-900">Priority Vendors (Top 5)</h2>
                <p className="text-[11px] text-content-muted">Ranked by ITC exposure & urgency</p>
              </div>
              <Link
                href="/vendors"
                className="text-xs text-brand-600 hover:text-brand-700 font-semibold flex items-center gap-1"
              >
                Directory <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="space-y-3">
              {data.priorityVendors.map((vendor, index) => (
                <div
                  key={vendor.id}
                  className="p-3 rounded-lg bg-surface-bg/70 border border-surface-border flex items-center justify-between gap-3"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span className="flex h-5 w-5 items-center justify-center rounded-full bg-brand-50 text-brand-700 font-bold text-[10px]">
                      {index + 1}
                    </span>
                    <div className="min-w-0">
                      <h3 className="text-xs font-bold text-navy-900 truncate">{vendor.name}</h3>
                      <p className="text-[10px] text-content-muted">
                        {vendor.missingCount} invoices missing • Score: {vendor.priorityScore}/100
                      </p>
                    </div>
                  </div>

                  <div className="text-right flex-shrink-0">
                    <Money amount={vendor.totalItc} shorthand className="text-xs font-bold text-navy-900" />
                    <StatusPill status={vendor.status === "blocked_no_contact" ? "bad" : "warn"} label={vendor.status.replace("_", " ")} size="sm" className="mt-1 block" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
