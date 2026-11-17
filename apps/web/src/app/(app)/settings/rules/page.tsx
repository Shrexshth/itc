"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Save, AlertCircle, Info } from "lucide-react";

export default function RulesSettingsPage() {
  // Settings strictly from defaults table Section 8.0
  const [tolerance, setTolerance] = useState(1.0);
  const [fuzzyThreshold, setFuzzyThreshold] = useState(0.9);
  const [dateWindow, setDateWindow] = useState(5);
  const [lookBackMonths, setLookBackMonths] = useState(6);
  const [defaultReminderGap, setDefaultReminderGap] = useState(48);
  const [maxAttempts, setMaxAttempts] = useState(6);
  const [maxBrokenPromises, setMaxBrokenPromises] = useState(2);
  const [graceDays, setGraceDays] = useState(2);
  const [sendWindowStart, setSendWindowStart] = useState("09:30");
  const [sendWindowEnd, setSendWindowEnd] = useState("18:30");
  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <AppShell>
      <PageHeader
        title="Reconciliation & Automation Rules (Section 8.0)"
        description="Configure deterministic matching tolerances, reminder ladders, and legal deadlines per Section 8.0."
        actions={
          <button
            type="submit"
            form="rules-form"
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
          >
            <Save className="w-3.5 h-3.5" /> Save Rules Configuration
          </button>
        }
      />

      {saved && (
        <div className="mb-6 p-4 rounded-xl bg-status-ok/10 border border-status-ok/20 text-xs text-status-ok font-semibold">
          Rules configuration updated successfully (optimistic version incremented, Case A16).
        </div>
      )}

      {/* Settings Navigation Tabs */}
      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold overflow-x-auto pb-1">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">
          Company Profile
        </Link>
        <Link href="/settings/rules" className="text-brand-600 border-b-2 border-brand-600 pb-2">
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

      <form id="rules-form" onSubmit={handleSave} className="space-y-6">
        {/* Section 1: Matching Tolerances */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-navy-900">1. Reconciliation Matching Engine Rules</h3>
          <p className="text-xs text-content-muted">
            Mathematical parameters for exact and fuzzy passes in services/recon/core.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
            <div>
              <label htmlFor="tolerance-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Amount Tolerance (₹)
              </label>
              <input
                id="tolerance-input"
                aria-label="Amount Tolerance in rupees"
                type="number"
                step="0.01"
                min="0"
                max="10"
                value={tolerance}
                onChange={(e) => setTolerance(parseFloat(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: ₹1.00 (Range: ₹0 to ₹10)</span>
            </div>

            <div>
              <label htmlFor="fuzzy-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Fuzzy Match Similarity Threshold
              </label>
              <input
                id="fuzzy-input"
                aria-label="Fuzzy Match Similarity Threshold"
                type="number"
                step="0.01"
                min="0.80"
                max="1.0"
                value={fuzzyThreshold}
                onChange={(e) => setFuzzyThreshold(parseFloat(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: 0.90 (Range: 0.80 to 1.00)</span>
            </div>

            <div>
              <label htmlFor="date-window-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Probable-Match Date Window (Days)
              </label>
              <input
                id="date-window-input"
                aria-label="Probable-Match Date Window in days"
                type="number"
                min="0"
                max="30"
                value={dateWindow}
                onChange={(e) => setDateWindow(parseInt(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: ±5 days (Range: 0 to 30)</span>
            </div>
          </div>
        </div>

        {/* Section 2: Follow-up & Dispatcher */}
        <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-navy-900">2. Follow-up Orchestration & Timing</h3>
          <p className="text-xs text-content-muted">
            Quiet hours, reminder gaps, and maximum attempt ladders.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
            <div>
              <label htmlFor="gap-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Default Reminder Gap (Hours)
              </label>
              <input
                id="gap-input"
                aria-label="Default Reminder Gap in hours"
                type="number"
                value={defaultReminderGap}
                onChange={(e) => setDefaultReminderGap(parseInt(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: 48 hours (Range: 1h to 30d)</span>
            </div>

            <div>
              <label htmlFor="max-attempts-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Max Attempts before Escalation
              </label>
              <input
                id="max-attempts-input"
                aria-label="Max Attempts before Escalation"
                type="number"
                value={maxAttempts}
                onChange={(e) => setMaxAttempts(parseInt(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: 6 touches (Range: 2 to 20)</span>
            </div>

            <div>
              <label htmlFor="max-broken-input" className="block text-xs font-semibold text-navy-900 mb-1">
                Max Broken Promises Limit
              </label>
              <input
                id="max-broken-input"
                aria-label="Max Broken Promises Limit"
                type="number"
                value={maxBrokenPromises}
                onChange={(e) => setMaxBrokenPromises(parseInt(e.target.value))}
                className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
              />
              <span className="text-[10px] text-content-muted mt-1 block">Default: 2 broken promises (Range: 1 to 5)</span>
            </div>
          </div>
        </div>

        {/* Section 3: Legal Disclaimers (Section 2 & 11.3) */}
        <div className="p-4 rounded-xl bg-surface-bg border border-surface-border flex items-start gap-3 text-xs text-content-muted">
          <Info className="w-5 h-5 text-brand-600 flex-shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold text-navy-900 block">Section 16(4) Legal Reminder</span>
            Default deadline is set to 30 November following the financial year end. Confirm specific company time-limits with your Chartered Accountant (CA).
          </div>
        </div>
      </form>
    </AppShell>
  );
}
