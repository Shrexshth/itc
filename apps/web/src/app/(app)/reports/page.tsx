"use client";

import React, { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Money } from "@/components/ui/Money";
import { Download, BarChart3, TrendingUp, Calendar, FileSpreadsheet } from "lucide-react";

export default function ReportsPage() {
  const [selectedReport, setSelectedReport] = useState("itc_recovery");

  const reports = [
    { id: "itc_recovery", name: "ITC Recovery Trend", desc: "Month-on-month value of invoices resolved after automated chase" },
    { id: "vendor_reliability", name: "Vendor Reliability Index", desc: "Late filing frequency, broken promises, and dispute rankings" },
    { id: "cases_ageing", name: "Open Cases Ageing Analysis", desc: "Exposure bucketed by 30, 60, 90, and 180-day intervals" },
    { id: "channel_performance", name: "Channel Conversion & ROI", desc: "Delivery rates, reply rates, and promise completion per channel" },
  ];

  return (
    <AppShell>
      <PageHeader
        title="Analytical Reports & Intelligence"
        description="Comprehensive audit-ready reports covering ITC recovery velocity, vendor compliance, and channel ROI."
        actions={
          <button className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors">
            <Download className="w-3.5 h-3.5" /> Export Selected (.xlsx)
          </button>
        }
      />

      {/* Report Picker Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {reports.map((rep) => {
          const isSelected = selectedReport === rep.id;
          return (
            <button
              key={rep.id}
              onClick={() => setSelectedReport(rep.id)}
              className={`p-4 rounded-xl border text-left transition-all ${
                isSelected
                  ? "bg-surface-card border-brand-600 shadow-sm ring-1 ring-brand-600"
                  : "bg-surface-card/60 border-surface-border hover:bg-surface-card"
              }`}
            >
              <BarChart3 className={`w-5 h-5 mb-2 ${isSelected ? "text-brand-600" : "text-content-muted"}`} />
              <h3 className="text-xs font-bold text-navy-900 block">{rep.name}</h3>
              <p className="text-[11px] text-content-muted mt-1 leading-snug">{rep.desc}</p>
            </button>
          );
        })}
      </div>

      {/* Selected Report Visualization & Table */}
      <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between pb-4 border-b border-surface-border">
          <div>
            <h3 className="text-sm font-bold text-navy-900">ITC Recovery by Financial Period</h3>
            <p className="text-xs text-content-muted">FY 2026-27 (April to November 2026)</p>
          </div>
          <span className="text-xs font-bold text-status-ok bg-status-ok/10 px-2.5 py-1 rounded-full">
            Total Recovered: ₹84,50,000
          </span>
        </div>

        {/* Visual monthly bars */}
        <div className="space-y-3 pt-2">
          {[
            { month: "Nov 2026", recovered: 1280000, percentage: 85 },
            { month: "Oct 2026", recovered: 1640000, percentage: 92 },
            { month: "Sep 2026", recovered: 1420000, percentage: 78 },
            { month: "Aug 2026", recovered: 1100000, percentage: 65 },
          ].map((item) => (
            <div key={item.month} className="space-y-1 text-xs">
              <div className="flex justify-between">
                <span className="font-semibold text-navy-900">{item.month}</span>
                <Money amount={item.recovered} className="font-bold text-navy-900" />
              </div>
              <div className="w-full bg-surface-border/50 h-2 rounded-full overflow-hidden">
                <div
                  className="bg-brand-600 h-full rounded-full transition-all"
                  style={{ width: `${item.percentage}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
