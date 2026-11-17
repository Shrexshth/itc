"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { Plus, UserPlus, Shield, UserX } from "lucide-react";

export default function TeamSettingsPage() {
  const [members] = useState([
    { id: "usr_01", name: "Amit Verma", email: "amit@acmeretail.in", role: "admin", isApprover: true },
    { id: "usr_02", name: "Priya Sharma", email: "priya@acmeretail.in", role: "accounts", isApprover: true },
    { id: "usr_03", name: "Kavita Rao", email: "kavita@acmeretail.in", role: "purchase", isApprover: false },
    { id: "usr_04", name: "Suresh Gupta (Auditor)", email: "suresh@auditfirm.in", role: "viewer", isApprover: false },
  ]);

  return (
    <AppShell>
      <PageHeader
        title="Team Members & Role-Based Access"
        description="Manage workspace users, roles, and designated task approvers per Section 7.3."
        actions={
          <button className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors">
            <UserPlus className="w-3.5 h-3.5" /> Invite Team Member
          </button>
        }
      />

      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-brand-600 border-b-2 border-brand-600 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">Plan & Usage Caps</Link>
      </div>

      <div className="rounded-xl bg-surface-card border border-surface-border overflow-hidden shadow-sm">
        <table className="w-full text-xs text-left">
          <thead className="bg-surface-bg text-content-muted border-b border-surface-border font-semibold">
            <tr>
              <th className="p-3">User Name</th>
              <th className="p-3">Email Address</th>
              <th className="p-3">Assigned Role</th>
              <th className="p-3">Designated Approver</th>
              <th className="p-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-border">
            {members.map((m) => (
              <tr key={m.id} className="hover:bg-brand-50/40">
                <td className="p-3 font-semibold text-navy-900">{m.name}</td>
                <td className="p-3 text-content-muted">{m.email}</td>
                <td className="p-3">
                  <span className="font-mono uppercase text-xs font-semibold px-2 py-0.5 rounded bg-brand-50 text-brand-700 border border-brand-100">
                    {m.role}
                  </span>
                </td>
                <td className="p-3">
                  {m.isApprover ? (
                    <StatusPill status="ok" label="Approver (F31)" size="sm" />
                  ) : (
                    <span className="text-content-muted text-[11px]">—</span>
                  )}
                </td>
                <td className="p-3 text-right">
                  <button className="text-xs text-content-muted hover:text-status-bad font-medium">
                    Deactivate (A05)
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
