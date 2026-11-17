"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Save, Building2, Lock } from "lucide-react";

export default function CompanySettingsPage() {
  const [legalName, setLegalName] = useState("Acme Retail India Pvt Ltd");
  const [gstin] = useState("27AABCA1234Z1Z9");
  const [pan] = useState("AABCA1234Z");
  const [timezone] = useState("Asia/Kolkata (IST - Locked per Section 9.1)");

  return (
    <AppShell>
      <PageHeader
        title="Company Workspace Profile"
        description="Manage corporate entity identity, GST registration, and legal branding."
        actions={
          <button className="inline-flex items-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors">
            <Save className="w-3.5 h-3.5" /> Save Changes
          </button>
        }
      />

      {/* Tabs */}
      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-brand-600 border-b-2 border-brand-600 pb-2">
          Company Profile
        </Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">
          Rules & Matching
        </Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">
          Team & Approvers
        </Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">
          Message Templates
        </Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">
          Holiday Calendar
        </Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">
          Integrations & Numbers
        </Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">
          Plan & Usage Caps
        </Link>
      </div>

      <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4 max-w-2xl">
        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1">Legal Business Name</label>
          <input
            type="text"
            value={legalName}
            onChange={(e) => setLegalName(e.target.value)}
            className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1">Corporate GSTIN</label>
            <input
              type="text"
              readOnly
              value={gstin}
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-bg font-mono cursor-not-allowed text-content-muted"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1">Corporate PAN</label>
            <input
              type="text"
              readOnly
              value={pan}
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-bg font-mono cursor-not-allowed text-content-muted"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1">Workspace Timezone</label>
          <div className="flex items-center gap-2 px-3 py-2 border border-surface-border rounded-lg bg-surface-bg text-xs text-content-muted">
            <Lock className="w-3.5 h-3.5 text-content-muted flex-shrink-0" />
            <span>{timezone}</span>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
