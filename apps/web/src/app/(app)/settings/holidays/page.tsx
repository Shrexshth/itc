"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Calendar, Download, Plus, Trash2 } from "lucide-react";

export default function HolidaysSettingsPage() {
  const [holidays, setHolidays] = useState([
    { id: "h_01", date: "2026-01-26", name: "Republic Day" },
    { id: "h_02", date: "2026-08-15", name: "Independence Day" },
    { id: "h_03", date: "2026-10-02", name: "Mahatma Gandhi Jayanti" },
    { id: "h_04", date: "2026-11-08", name: "Diwali (Lakshmi Puja)" },
  ]);

  return (
    <AppShell>
      <PageHeader
        title="Company Holiday Calendar"
        description="Configure non-working days. Automated dispatch and phone calls are automatically deferred to the next working day (Case F16)."
        actions={
          <div className="flex items-center gap-2">
            <button className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs">
              <Download className="w-3.5 h-3.5 text-brand-600" /> Import Indian Public Holidays
            </button>
            <button className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm">
              <Plus className="w-3.5 h-3.5" /> Add Custom Holiday
            </button>
          </div>
        }
      />

      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-brand-600 border-b-2 border-brand-600 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">Plan & Usage Caps</Link>
      </div>

      <div className="rounded-xl bg-surface-card border border-surface-border overflow-hidden shadow-sm max-w-2xl">
        <table className="w-full text-xs text-left">
          <thead className="bg-surface-bg text-content-muted border-b border-surface-border font-semibold">
            <tr>
              <th className="p-3">Date (dd/mm/yyyy)</th>
              <th className="p-3">Holiday Name</th>
              <th className="p-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-border">
            {holidays.map((h) => (
              <tr key={h.id} className="hover:bg-brand-50/40">
                <td className="p-3 font-semibold text-navy-900 tabular-nums">{h.date}</td>
                <td className="p-3 text-content-text">{h.name}</td>
                <td className="p-3 text-right">
                  <button className="text-content-muted hover:text-status-bad p-1">
                    <Trash2 className="w-3.5 h-3.5" />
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
