"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { StatusPill } from "@/components/status/StatusPill";
import { Sparkles, CheckCircle2, AlertCircle, Save, Info } from "lucide-react";

export default function TemplatesSettingsPage() {
  const [selectedLanguage, setSelectedLanguage] = useState<"en" | "hi" | "mr">("en");
  const [templateBody, setTemplateBody] = useState(
    "Hello {vendor_name}, this is {company_name}. Our records show {invoice_count} invoice(s) with tax of ₹{total_itc} that are not yet visible in our GSTR-2B for {period}. Please file or correct them in your GSTR-1 and reply with the date by which you will do so. Invoice details: {link}. Thank you."
  );

  return (
    <AppShell>
      <PageHeader
        title="Message Templates & Multi-Lingual Catalog"
        description="Versioned templates per Appendix 16.1 in English, Hindi, and Marathi. Content safety validator active (F32)."
      />

      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-brand-600 border-b-2 border-brand-600 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">Plan & Usage Caps</Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Template List */}
        <div className="lg:col-span-4 rounded-xl bg-surface-card border border-surface-border p-4 shadow-sm space-y-2">
          <span className="text-xs font-bold text-navy-900 block mb-2">Purpose & Category</span>
          {[
            { id: "first_reminder", name: "First Reminder (Utility)", channel: "whatsapp", status: "Approved" },
            { id: "followup_reminder", name: "Follow-up Reminder", channel: "whatsapp", status: "Approved" },
            { id: "promise_check", name: "Promise Date Check", channel: "whatsapp", status: "Approved" },
            { id: "email_first", name: "First Reminder (HTML)", channel: "email", status: "Active" },
          ].map((t) => (
            <div
              key={t.id}
              className="p-3 rounded-lg border border-surface-border hover:bg-surface-bg cursor-pointer transition-colors"
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-navy-900">{t.name}</span>
                <ChannelIcon channel={t.channel} size="sm" />
              </div>
              <StatusPill status="ok" label={t.status} size="sm" />
            </div>
          ))}
        </div>

        {/* Editor & Preview */}
        <div className="lg:col-span-8 rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-navy-900">First Reminder Template (WhatsApp)</h3>
              <p className="text-xs text-content-muted">Utility Category • Immutable per version (F43)</p>
            </div>

            {/* Language Switcher */}
            <div className="flex rounded-md border border-surface-border p-0.5 bg-surface-bg text-xs font-semibold">
              <button
                onClick={() => setSelectedLanguage("en")}
                className={`px-3 py-1 rounded ${selectedLanguage === "en" ? "bg-brand-600 text-white" : "text-content-muted"}`}
              >
                English
              </button>
              <button
                onClick={() => setSelectedLanguage("hi")}
                className={`px-3 py-1 rounded ${selectedLanguage === "hi" ? "bg-brand-600 text-white" : "text-content-muted"}`}
              >
                हिन्दी
              </button>
              <button
                onClick={() => setSelectedLanguage("mr")}
                className={`px-3 py-1 rounded ${selectedLanguage === "mr" ? "bg-brand-600 text-white" : "text-content-muted"}`}
              >
                मराठी
              </button>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1.5">Template Content</label>
            <textarea
              rows={4}
              value={templateBody}
              onChange={(e) => setTemplateBody(e.target.value)}
              className="w-full p-3 text-xs border border-surface-border rounded-lg bg-surface-bg outline-none focus:border-brand-600 leading-relaxed font-sans"
            />
          </div>

          {/* Variable Chips */}
          <div>
            <span className="text-[11px] font-semibold text-content-muted block mb-1.5 uppercase">
              Supported Variables
            </span>
            <div className="flex flex-wrap gap-1.5 text-[11px]">
              {["{vendor_name}", "{company_name}", "{invoice_count}", "{total_itc}", "{period}", "{link}", "{staff_name}"].map((v) => (
                <span key={v} className="px-2 py-0.5 rounded bg-brand-50 text-brand-700 font-mono border border-brand-100">
                  {v}
                </span>
              ))}
            </div>
          </div>

          {/* Content Validator Notice (F32) */}
          <div className="p-3.5 rounded-lg bg-status-ok/10 border border-status-ok/20 flex items-center gap-2 text-xs text-status-ok">
            <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
            <span>Content safety validator passed: Zero threats, legal penalties, or vulgarity (F32).</span>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
