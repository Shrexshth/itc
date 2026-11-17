"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { Timeline, TimelineEvent } from "@/components/ui/Timeline";
import { ProofCard } from "@/components/proof/ProofCard";
import {
  Pause,
  Play,
  UserCheck,
  FileCheck,
  Shield,
  Plus,
  Calendar,
  AlertCircle,
  FileDown,
} from "lucide-react";
import { mockCases, mockProofRecords } from "../../../../../tests/mocks/data";

export default function CaseDetailPage({ params }: { params: { caseId: string } }) {
  const [activeTab, setActiveTab] = useState<"invoices" | "timeline" | "promises" | "proof" | "notes">("timeline");
  const [caseItem, setCaseItem] = useState(mockCases[0]);
  const [isPaused, setIsPaused] = useState(caseItem.paused);

  const sampleTimelineEvents: TimelineEvent[] = [
    {
      id: "ev_01",
      type: "message_sent",
      title: "First WhatsApp Reminder Dispatched",
      description: "Automated template sent with 3 missing invoices totaling ₹4,85,000.",
      timestamp: "2026-11-14T10:00:00Z",
      actor: "7teen Dispatcher Engine",
      actorType: "system",
      badge: "WhatsApp",
    },
    {
      id: "ev_02",
      type: "message_received",
      title: "Vendor Replied: Dispute Raised (F09)",
      description: "Vendor replied: 'Ye invoice humne cancel kar diya tha, credit note check kijiye.'",
      timestamp: "2026-11-14T14:20:00Z",
      actor: "Accountant (Bharat Electronics)",
      actorType: "vendor",
      badge: "Dispute Flagged",
    },
    {
      id: "ev_03",
      type: "dispute",
      title: "Case Status Transitioned to Disputed",
      description: "Automation paused automatically. Purchase owner alerted to review credit note.",
      timestamp: "2026-11-14T14:20:05Z",
      actor: "State Machine",
      actorType: "system",
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title={caseItem.vendorName}
        description={`Vendor GSTIN: ${caseItem.gstin} • Managed by ${caseItem.owner}`}
        breadcrumbs={[
          { label: "Cases", href: "/followups" },
          { label: caseItem.vendorName },
        ]}
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={() => setIsPaused(!isPaused)}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border transition-colors ${
                isPaused
                  ? "bg-status-ok/10 text-status-ok border-status-ok/30 hover:bg-status-ok/20"
                  : "bg-surface-card border-surface-border text-navy-900 hover:bg-surface-bg"
              }`}
            >
              {isPaused ? <Play className="w-3.5 h-3.5" /> : <Pause className="w-3.5 h-3.5" />}
              {isPaused ? "Resume Automation" : "Pause Automation"}
            </button>

            <button
              type="button"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
            >
              <UserCheck className="w-3.5 h-3.5 text-brand-600" /> Take Over (Staff)
            </button>

            <button
              type="button"
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-bold shadow-sm"
            >
              <FileDown className="w-3.5 h-3.5" /> Evidence Pack (.pdf)
            </button>
          </div>
        }
      />

      {/* Case Metrics Strip */}
      <div className="rounded-xl bg-surface-card border border-surface-border p-4 shadow-sm mb-6 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
        <div>
          <span className="text-content-muted block">Status</span>
          <StatusPill status="bad" label={caseItem.status} className="mt-1" />
        </div>
        <div>
          <span className="text-content-muted block">ITC at Risk</span>
          <Money amount={caseItem.itcAtRisk} className="text-base font-bold text-navy-900 mt-1 block" />
        </div>
        <div>
          <span className="text-content-muted block">Section 16(4) Deadline</span>
          <span className="text-xs font-semibold text-status-warn mt-1 block">
            30 Nov 2026 (13 days)
          </span>
        </div>
        <div>
          <span className="text-content-muted block">Priority Score</span>
          <span className="text-base font-bold text-navy-900 mt-1 block">
            {caseItem.priorityScore}/100
          </span>
        </div>
      </div>

      {/* Detail Tabs */}
      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        {(["timeline", "invoices", "promises", "proof", "notes"] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`pb-3 capitalize transition-colors ${
              activeTab === tab
                ? "border-b-2 border-brand-600 text-brand-600"
                : "text-content-muted hover:text-navy-900"
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm">
        {activeTab === "timeline" && (
          <div>
            <h3 className="text-sm font-bold text-navy-900 mb-4">Complete Case History</h3>
            <Timeline events={sampleTimelineEvents} />
          </div>
        )}

        {activeTab === "invoices" && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Missing Invoices Attached to Case</h3>
            <table className="w-full text-xs text-left">
              <thead className="bg-surface-bg text-content-muted border-b border-surface-border">
                <tr>
                  <th className="p-2.5">Invoice No</th>
                  <th className="p-2.5">Invoice Date</th>
                  <th className="p-2.5">Taxable</th>
                  <th className="p-2.5">ITC Amount</th>
                  <th className="p-2.5">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border">
                <tr>
                  <td className="p-2.5 font-mono">BES-9821</td>
                  <td className="p-2.5">08-11-2026</td>
                  <td className="p-2.5"><Money amount={800000} /></td>
                  <td className="p-2.5 font-bold"><Money amount={144000} /></td>
                  <td className="p-2.5"><StatusPill status="bad" label="Disputed" size="sm" /></td>
                </tr>
              </tbody>
            </table>
          </div>
        )}

        {activeTab === "proof" && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Hash-Chained Proof Vault</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {mockProofRecords.map((proof) => (
                <ProofCard key={proof.id} proof={proof} />
              ))}
            </div>
          </div>
        )}

        {activeTab === "promises" && (
          <div className="p-8 text-center text-xs text-content-muted">
            No confirmed promised filing dates recorded yet.
          </div>
        )}

        {activeTab === "notes" && (
          <div className="space-y-3">
            <textarea
              placeholder="Add internal resolution notes..."
              className="w-full h-24 p-3 text-xs border border-surface-border rounded-lg bg-surface-bg outline-none"
            />
            <button className="px-3 py-1.5 bg-brand-600 text-white rounded text-xs font-semibold">
              Save Note
            </button>
          </div>
        )}
      </div>
    </AppShell>
  );
}
