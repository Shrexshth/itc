"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import { FilterBar } from "@/components/tables/FilterBar";
import {
  Download,
  Play,
  ArrowRight,
  Filter,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  XCircle,
  FileSpreadsheet,
} from "lucide-react";
import { mockReconResults } from "../../../../../tests/mocks/data";

interface ReconRecord {
  id: string;
  category: string;
  vendorName: string;
  gstin: string;
  invoiceNo: string;
  date: string;
  taxable: number;
  tax: number;
  total: number;
  reason: string;
  score: number;
  status: string;
}

export default function ReconciliationResultsPage() {
  const [activeTab, setActiveTab] = useState<
    "matched" | "missing_in_2b" | "missing_in_books" | "mismatch" | "probable" | "excluded" | "itc_not_available"
  >("missing_in_2b");
  const [search, setSearch] = useState("");

  const categories = mockReconResults.categories;

  const tabs = [
    { key: "missing_in_2b", label: "Missing in 2B", count: categories.missing_in_2b.count, itc: categories.missing_in_2b.itcTotal, color: "text-status-bad" },
    { key: "matched", label: "Matched", count: categories.matched.count, itc: categories.matched.itcTotal, color: "text-status-ok" },
    { key: "probable", label: "Probable Matches", count: categories.probable.count, itc: categories.probable.itcTotal, color: "text-brand-600" },
    { key: "mismatch", label: "Tax/Rate Mismatch", count: categories.mismatch.count, itc: categories.mismatch.itcTotal, color: "text-status-warn" },
    { key: "missing_in_books", label: "Missing in Books", count: categories.missing_in_books.count, itc: categories.missing_in_books.itcTotal, color: "text-content-muted" },
    { key: "excluded", label: "Excluded (RCM/ISD)", count: categories.excluded.count, itc: categories.excluded.itcTotal, color: "text-content-muted" },
  ];

  const filteredRecords = mockReconResults.records.filter(
    (r) => r.category === activeTab && (search === "" || r.vendorName.toLowerCase().includes(search.toLowerCase()) || r.gstin.toLowerCase().includes(search.toLowerCase()))
  );

  const columns: ColumnDef<ReconRecord>[] = [
    {
      key: "vendorName",
      header: "Vendor & GSTIN",
      render: (row) => (
        <div>
          <span className="font-semibold text-navy-900 block truncate max-w-[200px]">
            {row.vendorName}
          </span>
          <span className="text-[10px] font-mono text-content-muted block">{row.gstin}</span>
        </div>
      ),
    },
    {
      key: "invoiceNo",
      header: "Invoice No & Date",
      render: (row) => (
        <div>
          <span className="font-mono text-xs font-semibold text-navy-900 block">
            {row.invoiceNo}
          </span>
          <span className="text-[10px] text-content-muted tabular-nums block">{row.date}</span>
        </div>
      ),
    },
    {
      key: "taxable",
      header: "Taxable Value",
      render: (row) => <Money amount={row.taxable} />,
    },
    {
      key: "tax",
      header: "ITC Amount",
      render: (row) => <Money amount={row.tax} className="font-bold text-navy-900" />,
    },
    {
      key: "total",
      header: "Total",
      render: (row) => <Money amount={row.total} />,
    },
    {
      key: "reason",
      header: "Classification Reason",
      render: (row) => (
        <span className="text-xs text-content-muted block max-w-xs truncate" title={row.reason}>
          {row.reason}
        </span>
      ),
    },
    {
      key: "action",
      header: "",
      className: "text-right",
      render: (row) => (
        <Link
          href="/review"
          className="text-xs text-brand-600 hover:text-brand-700 font-semibold"
        >
          Review Pair
        </Link>
      ),
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title={`Reconciliation Results (${mockReconResults.period})`}
        description="Multi-pass reconciliation run complete. 2,450 books lines matched against 2,380 GSTR-2B lines."
        actions={
          <div className="flex items-center gap-2">
            <button
              type="button"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-surface-card border border-surface-border text-navy-900 rounded-md text-xs font-semibold hover:bg-surface-bg transition-colors"
            >
              <Download className="w-3.5 h-3.5" /> Export All (.xlsx)
            </button>
            <Link
              href="/followups"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
            >
              <Play className="w-3.5 h-3.5" /> Start Follow-up Campaign
            </Link>
          </div>
        }
      />

      {/* Tabs Bar with Counts & ITC values per Section 9.4 */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-6">
        {tabs.map((tab) => {
          const isActive = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as any)}
              className={`p-3 rounded-xl border text-left transition-all ${
                isActive
                  ? "bg-surface-card border-brand-600 shadow-sm ring-1 ring-brand-600"
                  : "bg-surface-card/60 border-surface-border hover:bg-surface-card"
              }`}
            >
              <span className="text-[11px] font-semibold text-content-muted block truncate">
                {tab.label}
              </span>
              <div className="flex items-baseline justify-between mt-1">
                <span className={`text-lg font-bold tabular-nums ${tab.color}`}>
                  {tab.count}
                </span>
                <Money amount={tab.itc} shorthand className="text-xs text-content-muted font-medium" />
              </div>
            </button>
          );
        })}
      </div>

      {/* Filter and Table */}
      <div className="space-y-4">
        <FilterBar
          searchValue={search}
          onSearchChange={setSearch}
          searchPlaceholder="Search within results by vendor name or GSTIN..."
          actions={
            activeTab === "missing_in_2b" && (
              <span className="text-xs font-bold text-status-bad">
                180 invoices pending follow-up (₹42.5L ITC at risk)
              </span>
            )
          }
        />

        <DataTable
          columns={columns}
          data={filteredRecords}
          keyField="id"
          selectable
        />
      </div>
    </AppShell>
  );
}
