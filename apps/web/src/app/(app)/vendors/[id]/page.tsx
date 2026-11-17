"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { Money } from "@/components/ui/Money";
import { ShieldCheck, Mail, Phone, Plus, AlertCircle, Edit2 } from "lucide-react";
import { mockVendors } from "../../../../../tests/mocks/data";

export default function VendorDetailPage({ params }: { params: { id: string } }) {
  const [vendor] = useState(mockVendors[0]);

  return (
    <AppShell>
      <PageHeader
        title={vendor.name}
        description={`GSTIN: ${vendor.gstin} • PAN Group: ${vendor.pan} (State: ${vendor.stateCode})`}
        breadcrumbs={[
          { label: "Vendors", href: "/vendors" },
          { label: vendor.name },
        ]}
        actions={
          <button className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs">
            <Edit2 className="w-3.5 h-3.5 text-brand-600" /> Edit Profile
          </button>
        }
      />

      {/* Profile Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Vendor Status</span>
          <StatusPill status="ok" label={vendor.status} className="mt-1" />
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Return Frequency</span>
          <span className="text-sm font-bold text-navy-900 mt-1 block uppercase">
            {vendor.filingFrequency}
          </span>
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Preferred Language</span>
          <span className="text-sm font-bold text-brand-700 mt-1 block uppercase">
            {vendor.language}
          </span>
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Reliability Score</span>
          <span className="text-sm font-bold text-navy-900 mt-1 block">
            {vendor.reliabilityScore}/100
          </span>
        </div>
      </div>

      {/* Verified Contacts & Consents per Section 6.2 & 9.4 */}
      <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm mb-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-navy-900">Communication Contacts & Consents (F33)</h3>
            <p className="text-xs text-content-muted">
              Audited delivery endpoints. Masked for viewer role (Section 7.3).
            </p>
          </div>
          <button className="inline-flex items-center gap-1 text-xs text-brand-600 hover:text-brand-700 font-semibold">
            <Plus className="w-3.5 h-3.5" /> Add Contact
          </button>
        </div>

        <div className="space-y-3">
          <div className="p-3.5 rounded-lg bg-surface-bg border border-surface-border flex items-center justify-between">
            <div className="flex items-center gap-3">
              <ChannelIcon channel="whatsapp" size="md" />
              <div>
                <span className="text-xs font-bold text-navy-900 block">
                  +91 98200 55441 (Primary WhatsApp)
                </span>
                <span className="text-[10px] text-content-muted">
                  Person: Rajesh Sharma (Accounts Head)
                </span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-[10px] bg-status-ok/10 text-status-ok px-2 py-0.5 rounded font-semibold border border-status-ok/20">
                Consent Granted (Import)
              </span>
              <StatusPill status="ok" label="Valid Number" size="sm" />
            </div>
          </div>

          <div className="p-3.5 rounded-lg bg-surface-bg border border-surface-border flex items-center justify-between">
            <div className="flex items-center gap-3">
              <ChannelIcon channel="email" size="md" />
              <div>
                <span className="text-xs font-bold text-navy-900 block">
                  accounts@westernsteel.in
                </span>
                <span className="text-[10px] text-content-muted">
                  Role: Central Finance Desk
                </span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-[10px] bg-status-ok/10 text-status-ok px-2 py-0.5 rounded font-semibold border border-status-ok/20">
                Consent Granted (Email Reply)
              </span>
              <StatusPill status="ok" label="Verified" size="sm" />
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
