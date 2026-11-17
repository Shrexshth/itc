"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { CheckCircle2, RefreshCw, Send, ShieldCheck, Mail, MessageSquare, Phone } from "lucide-react";

export default function IntegrationsSettingsPage() {
  const [testing, setTesting] = useState(false);

  return (
    <AppShell>
      <PageHeader
        title="Channel Integrations & Identity Setup"
        description="Verify DNS authentication records (SPF/DKIM/DMARC) and WhatsApp Business Account (WABA) status."
      />

      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-brand-600 border-b-2 border-brand-600 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">Plan & Usage Caps</Link>
      </div>

      <div className="space-y-6 max-w-3xl">
        {/* Email Domain */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Mail className="w-5 h-5 text-brand-600" />
              <div>
                <h3 className="text-sm font-bold text-navy-900">Corporate Email (Resend / Amazon SES)</h3>
                <span className="text-xs text-content-muted">followup.acmeretail.in</span>
              </div>
            </div>
            <StatusPill status="ok" label="Domain Verified" size="sm" />
          </div>

          <div className="grid grid-cols-3 gap-3 text-xs bg-surface-bg p-3.5 rounded-lg border border-surface-border">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-status-ok" />
              <span>SPF Configured</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-status-ok" />
              <span>DKIM 2048-bit</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-status-ok" />
              <span>DMARC Enforcement</span>
            </div>
          </div>
        </div>

        {/* WhatsApp Cloud API */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <MessageSquare className="w-5 h-5 text-status-ok" />
              <div>
                <h3 className="text-sm font-bold text-navy-900">WhatsApp Cloud API (BSP)</h3>
                <span className="text-xs text-content-muted">Phone ID: 100000000000001 • Quality: High (Green)</span>
              </div>
            </div>
            <StatusPill status="ok" label="Connected" size="sm" />
          </div>

          <div className="flex items-center justify-between text-xs pt-2">
            <span className="text-content-muted">Webhooks: Signature verified & deduplication active (A11, F41)</span>
            <button className="inline-flex items-center gap-1.5 text-brand-600 hover:text-brand-700 font-semibold">
              <Send className="w-3.5 h-3.5" /> Test Send (Sandbox)
            </button>
          </div>
        </div>

        {/* Voice AI */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Phone className="w-5 h-5 text-brand-500" />
              <div>
                <h3 className="text-sm font-bold text-navy-900">Voice Telephony & AI Calling</h3>
                <span className="text-xs text-content-muted">Caller ID: +91 80 4000 1234 • Telecom Compliant</span>
              </div>
            </div>
            <StatusPill status="idle" label="Standby (Flag Off)" size="sm" />
          </div>
        </div>
      </div>
    </AppShell>
  );
}
