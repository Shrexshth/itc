"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Money } from "@/components/ui/Money";
import { ShieldCheck, AlertCircle } from "lucide-react";

export default function UsageSettingsPage() {
  return (
    <AppShell>
      <PageHeader
        title="Plan Limits & Resource Usage (B01 - B04)"
        description="Monitor billable usage meters, monthly channel cost caps, and active subscription limits."
      />

      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-brand-600 border-b-2 border-brand-600 pb-2">Plan & Usage Caps</Link>
      </div>

      <div className="space-y-6 max-w-3xl">
        {/* Active Plan Card */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm flex items-center justify-between">
          <div>
            <span className="text-[10px] font-bold text-brand-700 bg-brand-50 px-2 py-0.5 rounded border border-brand-100 uppercase">
              Current Tier
            </span>
            <h3 className="text-xl font-bold text-navy-900 mt-1">Growth Plan (₹14,999 / mo)</h3>
            <p className="text-xs text-content-muted mt-0.5">Renews on 01 Dec 2026 • 5 Workspace Seats</p>
          </div>
          <button className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm">
            Upgrade Plan
          </button>
        </div>

        {/* Meters */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-6">
          <h3 className="text-sm font-bold text-navy-900">Monthly Metered Usage</h3>

          <div className="space-y-4">
            {/* WhatsApp Messages */}
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="font-semibold text-navy-900">WhatsApp Messages</span>
                <span className="tabular-nums font-medium text-content-muted">450 / 2,500 messages (18%)</span>
              </div>
              <div className="w-full bg-surface-border/50 h-2 rounded-full overflow-hidden">
                <div className="bg-brand-600 h-full rounded-full" style={{ width: "18%" }} />
              </div>
            </div>

            {/* Email Dispatch */}
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="font-semibold text-navy-900">Email Dispatches</span>
                <span className="tabular-nums font-medium text-content-muted">1,240 / 10,000 emails (12%)</span>
              </div>
              <div className="w-full bg-surface-border/50 h-2 rounded-full overflow-hidden">
                <div className="bg-brand-600 h-full rounded-full" style={{ width: "12%" }} />
              </div>
            </div>

            {/* Voice Minutes */}
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="font-semibold text-navy-900">AI Voice Minutes</span>
                <span className="tabular-nums font-medium text-content-muted">0 / 200 minutes (0%)</span>
              </div>
              <div className="w-full bg-surface-border/50 h-2 rounded-full overflow-hidden">
                <div className="bg-brand-500 h-full rounded-full" style={{ width: "0%" }} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
