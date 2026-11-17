"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import { Check, X, Clock, Edit3, ShieldAlert } from "lucide-react";

export default function ApprovalsPage() {
  const [tasks, setTasks] = useState([
    {
      id: "appr_01",
      vendorName: "Bharat Electronics & Supply Ltd",
      channel: "whatsapp",
      language: "hi",
      reason: "Sensitive Vendor Flag (F37) - Admin approval mandatory",
      expiresIn: "42 hours remaining (F31)",
      renderedMessage:
        "नमस्ते Bharat Electronics & Supply Ltd, यह Acme Retail India की ओर से संदेश है। हमारे रिकॉर्ड के अनुसार Nov 2026 के हमारे GSTR-2B में आपके 3 बिल (कुल कर ₹4,85,000) दिखाई नहीं दे रहे हैं। कृपया इन्हें दाखिल करें: https://7teen.in/v/tok_bes123",
      itcAtRisk: 485000,
    },
    {
      id: "appr_02",
      vendorName: "Western Steel Corp",
      channel: "email",
      language: "en",
      reason: "High Exposure Approval Threshold (> ₹5,00,000)",
      expiresIn: "36 hours remaining (F31)",
      renderedMessage:
        "Dear Western Steel Corp, our records show 6 invoice(s) totaling ₹8,90,000 in GST not yet visible in our GSTR-2B for Nov 2026. Please confirm filing date: https://7teen.in/v/tok_ws098",
      itcAtRisk: 890000,
    },
  ]);

  const handleAction = (id: string, action: "approved" | "rejected") => {
    setTasks(tasks.filter((t) => t.id !== id));
  };

  return (
    <AppShell>
      <PageHeader
        title="Pending Task Approvals (F31)"
        description="Review rendered messages for sensitive vendors or high-value claims before dispatch."
        breadcrumbs={[
          { label: "Follow-up", href: "/followups" },
          { label: "Approvals" },
        ]}
        actions={
          <button
            onClick={() => setTasks([])}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
          >
            <Check className="w-3.5 h-3.5" /> Bulk Approve All ({tasks.length})
          </button>
        }
      />

      {tasks.length === 0 ? (
        <div className="rounded-xl border border-dashed border-surface-border bg-surface-card p-12 text-center text-xs text-content-muted">
          All pending tasks have been reviewed and approved.
        </div>
      ) : (
        <div className="space-y-4">
          {tasks.map((task) => (
            <div
              key={task.id}
              className="rounded-xl bg-surface-card border border-surface-border shadow-sm overflow-hidden"
            >
              <div className="p-4 bg-surface-bg border-b border-surface-border flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <ChannelIcon channel={task.channel} size="sm" showLabel />
                  <span className="text-xs font-bold text-navy-900">{task.vendorName}</span>
                  <span className="text-[11px] font-mono text-brand-700 uppercase bg-brand-50 px-2 py-0.5 rounded">
                    {task.language}
                  </span>
                </div>

                <div className="flex items-center gap-3 text-xs">
                  <span className="text-status-warn flex items-center gap-1 font-medium">
                    <Clock className="w-3.5 h-3.5" /> {task.expiresIn}
                  </span>
                  <Money amount={task.itcAtRisk} className="font-bold text-navy-900" />
                </div>
              </div>

              <div className="p-4 space-y-3">
                <div className="flex items-center gap-2 text-xs text-brand-700 bg-brand-50/50 p-2 rounded-lg border border-brand-100">
                  <ShieldAlert className="w-4 h-4 text-brand-600 flex-shrink-0" />
                  <span>{task.reason}</span>
                </div>

                <div>
                  <span className="text-[11px] font-semibold text-content-muted uppercase block mb-1">
                    Rendered Outbound Message Body
                  </span>
                  <div className="rounded-lg bg-surface-bg p-3 border border-surface-border text-xs text-content-text font-sans leading-relaxed">
                    {task.renderedMessage}
                  </div>
                </div>

                <div className="flex items-center justify-between pt-2">
                  <button
                    type="button"
                    className="inline-flex items-center gap-1 text-xs text-content-muted hover:text-navy-900 font-medium"
                  >
                    <Edit3 className="w-3.5 h-3.5" /> Edit Message
                  </button>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleAction(task.id, "rejected")}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-surface-card border border-surface-border text-status-bad hover:bg-status-bad/5 rounded-md text-xs font-semibold"
                    >
                      <X className="w-3.5 h-3.5" /> Reject
                    </button>
                    <button
                      type="button"
                      onClick={() => handleAction(task.id, "approved")}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-status-ok hover:bg-status-ok/90 text-white rounded-md text-xs font-bold shadow-xs"
                    >
                      <Check className="w-3.5 h-3.5" /> Approve & Dispatch
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </AppShell>
  );
}
