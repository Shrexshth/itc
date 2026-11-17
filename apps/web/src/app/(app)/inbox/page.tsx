"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { StatusPill } from "@/components/status/StatusPill";
import {
  Sparkles,
  Send,
  Paperclip,
  Check,
  Edit2,
  Clock,
  ShieldCheck,
  UserCheck,
  AlertCircle,
} from "lucide-react";
import { mockInboxThreads } from "../../../../tests/mocks/data";

export default function InboxPage() {
  const [threads] = useState(mockInboxThreads);
  const [selectedThread, setSelectedThread] = useState(mockInboxThreads[0]);
  const [replyText, setReplyText] = useState("");

  return (
    <AppShell>
      <PageHeader
        title="Unified Inbox & AI Extraction"
        description="Review inbound messages across WhatsApp and Email. Inspect AI intent extractions with one-click confirmation."
      />

      {/* Two-Pane Layout per Section 9.4 */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 h-[calc(100vh-210px)] min-h-[500px]">
        {/* Left Pane: Conversations List */}
        <div className="lg:col-span-4 rounded-xl bg-surface-card border border-surface-border shadow-sm flex flex-col overflow-hidden">
          <div className="p-3.5 border-b border-surface-border bg-surface-bg flex items-center justify-between">
            <span className="text-xs font-bold text-navy-900">Conversations ({threads.length})</span>
            <span className="text-[10px] bg-brand-50 text-brand-700 font-semibold px-2 py-0.5 rounded border border-brand-100">
              AI Active
            </span>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-surface-border">
            {threads.map((thread) => {
              const isSelected = selectedThread.id === thread.id;
              return (
                <div
                  key={thread.id}
                  onClick={() => setSelectedThread(thread)}
                  className={`p-3.5 cursor-pointer transition-colors ${
                    isSelected ? "bg-brand-50/70 border-l-4 border-l-brand-600" : "hover:bg-surface-bg/60"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs font-bold text-navy-900 truncate">
                      {thread.vendorName}
                    </span>
                    <ChannelIcon channel={thread.channel} size="sm" />
                  </div>

                  <p className="text-xs text-content-muted truncate mb-2">
                    {thread.lastMessage}
                  </p>

                  <div className="flex items-center justify-between">
                    <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-brand-700 bg-brand-50 px-2 py-0.5 rounded border border-brand-100">
                      <Sparkles className="w-3 h-3" />
                      {thread.aiExtraction.intent}
                    </span>
                    <span className="text-[10px] text-content-muted">
                      {(thread.aiExtraction.confidence * 100).toFixed(0)}% conf
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Pane: Thread View & AI Extraction Panel */}
        <div className="lg:col-span-8 rounded-xl bg-surface-card border border-surface-border shadow-sm flex flex-col overflow-hidden">
          {/* Thread Header */}
          <div className="p-4 border-b border-surface-border bg-surface-bg flex items-center justify-between">
            <div className="flex items-center gap-3">
              <ChannelIcon channel={selectedThread.channel} size="md" />
              <div>
                <h3 className="text-xs font-bold text-navy-900">{selectedThread.vendorName}</h3>
                <span className="text-[10px] text-content-muted">
                  Case ID: {selectedThread.caseId} • WhatsApp 24h Window Active (F22)
                </span>
              </div>
            </div>

            <button
              type="button"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
            >
              <UserCheck className="w-3.5 h-3.5 text-brand-600" /> Staff Takeover (F29)
            </button>
          </div>

          {/* AI Extraction Panel per Section 8.5 & 9.4 */}
          <div className="p-4 bg-brand-50/50 border-b border-brand-100 flex items-start justify-between gap-4">
            <div className="space-y-1 text-xs">
              <div className="flex items-center gap-2">
                <span className="font-bold text-brand-700 flex items-center gap-1">
                  <Sparkles className="w-3.5 h-3.5" /> AI Intent Extraction (Hinglish):
                </span>
                <span className="font-semibold text-navy-900 capitalize">
                  {selectedThread.aiExtraction.intent.replace("_", " ")}
                </span>
                {selectedThread.aiExtraction.promisedDate && (
                  <span className="bg-status-ok/10 text-status-ok font-bold px-2 py-0.5 rounded text-[11px]">
                    Promised Date: {selectedThread.aiExtraction.promisedDate}
                  </span>
                )}
              </div>
              <p className="text-content-muted text-[11px]">
                {selectedThread.aiExtraction.summary}
              </p>
            </div>

            <div className="flex items-center gap-2 flex-shrink-0">
              <button
                type="button"
                className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold rounded bg-status-ok text-white hover:bg-status-ok/90"
              >
                <Check className="w-3 h-3" /> Confirm
              </button>
              <button
                type="button"
                className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold rounded border border-surface-border bg-surface-card text-content-muted hover:bg-surface-bg"
              >
                <Edit2 className="w-3 h-3" /> Correct
              </button>
            </div>
          </div>

          {/* Messages Feed */}
          <div
            tabIndex={0}
            role="region"
            aria-label="Message history"
            className="flex-1 p-6 overflow-y-auto space-y-4 bg-surface-bg/30 focus:outline-none"
          >
            {/* Outbound reminder */}
            <div className="flex flex-col items-end">
              <div className="max-w-md rounded-2xl rounded-tr-none bg-brand-600 text-white p-3.5 text-xs leading-relaxed shadow-xs">
                Hello, our records show invoices totaling ₹3,20,000 pending in our GSTR-2B. Please confirm filing date.
              </div>
              <span className="text-[10px] text-content-muted mt-1">
                Sent 09:30 IST • Delivered & Read
              </span>
            </div>

            {/* Inbound vendor reply */}
            <div className="flex flex-col items-start">
              <div className="max-w-md rounded-2xl rounded-tl-none bg-surface-card border border-surface-border text-navy-900 p-3.5 text-xs leading-relaxed shadow-xs">
                {selectedThread.lastMessage}
              </div>
              <span className="text-[10px] text-content-muted mt-1">
                Received 09:40 IST • WhatsApp Inbound
              </span>
            </div>
          </div>

          {/* Reply Box per Section 9.4 (F22 & F30) */}
          <div className="p-4 border-t border-surface-border bg-surface-card space-y-2">
            <div className="flex items-center justify-between text-[11px] text-content-muted">
              <span className="flex items-center gap-1 text-status-ok font-semibold">
                <span className="w-1.5 h-1.5 rounded-full bg-status-ok" /> 24-Hour Free Text Window Active
              </span>
              <button className="text-brand-600 hover:underline">Select Template</button>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="text"
                aria-label="Staff reply message"
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                placeholder="Type manual staff reply..."
                className="flex-1 px-3.5 py-2 text-xs border border-surface-border rounded-lg bg-surface-bg outline-none focus:border-brand-600"
              />
              <button
                type="button"
                aria-label="Send message"
                className="p-2 rounded-lg bg-brand-600 hover:bg-brand-700 text-white shadow-xs transition-colors"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
