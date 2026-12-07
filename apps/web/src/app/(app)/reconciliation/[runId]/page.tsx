"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import { FilterBar } from "@/components/tables/FilterBar";
import {
  Download,
  Play,
  Layers,
  Info,
  ChevronLeft,
  ChevronRight,
  Loader2,
  GitCompare,
} from "lucide-react";
import { authService } from "@/lib/auth";

interface InvoiceSnap {
  id: string;
  gstin: string;
  pan: string;
  inv_no_raw: string;
  inv_no_norm: string;
  inv_date: string;
  taxable: string;
  igst: string;
  cgst: string;
  sgst: string;
  cess: string;
  total: string;
  doc_type: string;
}

interface ReconResultItem {
  id: string;
  run_id: string;
  category: string;
  reasons: string[];
  score: string | null;
  pass_no: number | null;
  diff: Record<string, unknown> | null;
  review_status: string;
  vendor_name: string | null;
  books_invoice: InvoiceSnap | null;
  gstr2b_invoice: InvoiceSnap | null;
}

interface VendorGroupSummary {
  gstin: string;
  pan: string;
  vendor_name: string;
  row_count: number;
  total_taxable: string;
  total_itc: string;
  total_amount: string;
}

interface ReconRunData {
  id: string;
  period: string;
  status: string;
  books_upload_version: number | null;
  gstr2b_upload_version: number | null;
  settings_snapshot: Record<string, unknown>;
  summary: Record<string, number | string> | null;
  created_at: string;
}

interface ReconDiffData {
  previous_run_id: string | null;
  newly_matched: number;
  newly_missing_in_2b: number;
  resolved_count: number;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function ReconciliationResultsPage() {
  const params = useParams<{ runId: string }>();
  const rawRunId = params?.runId || "latest";

  const [resolvedRunId, setResolvedRunId] = useState<string | null>(null);
  const [runData, setRunData] = useState<ReconRunData | null>(null);
  const [diffData, setDiffData] = useState<ReconDiffData | null>(null);
  const [items, setItems] = useState<ReconResultItem[]>([]);
  const [vendorGroups, setVendorGroups] = useState<VendorGroupSummary[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);

  const [activeTab, setActiveTab] = useState<string>("missing_in_2b");
  const [search, setSearch] = useState("");
  const [groupByVendor, setGroupByVendor] = useState(false);

  const loadRun = useCallback(async () => {
    const headers = authService.getAuthHeaders();
    try {
      let targetId = rawRunId;
      if (rawRunId === "latest" || rawRunId === "run_01") {
        const listRes = await fetch(`${API_BASE_URL}/api/v1/recon/runs`, { headers });
        if (listRes.ok) {
          const runs: ReconRunData[] = await listRes.json();
          if (runs.length > 0) {
            targetId = runs[0].id;
            setRunData(runs[0]);
            setResolvedRunId(runs[0].id);
          } else {
            setLoading(false);
            return;
          }
        }
      } else {
        const runRes = await fetch(`${API_BASE_URL}/api/v1/recon/runs/${targetId}`, { headers });
        if (runRes.ok) {
          const r: ReconRunData = await runRes.json();
          setRunData(r);
          setResolvedRunId(r.id);
        }
      }

      if (targetId && targetId !== "latest" && targetId !== "run_01") {
        const dRes = await fetch(`${API_BASE_URL}/api/v1/recon/runs/${targetId}/diff`, { headers });
        if (dRes.ok) {
          setDiffData(await dRes.json());
        }
      }
    } catch (err) {
      console.error("Failed to load recon run:", err);
    }
  }, [rawRunId]);

  const loadResults = useCallback(async () => {
    if (!resolvedRunId) return;
    setLoading(true);
    try {
      const headers = authService.getAuthHeaders();
      const qs = new URLSearchParams({
        category: activeTab,
        page: String(page),
        page_size: "25",
        group_by_vendor: String(groupByVendor),
      });
      if (search.trim()) qs.set("q", search.trim());

      const res = await fetch(
        `${API_BASE_URL}/api/v1/recon/runs/${resolvedRunId}/results?${qs.toString()}`,
        { headers }
      );
      if (res.ok) {
        const data = await res.json();
        setItems(data.items || []);
        setTotal(data.total || 0);
        setTotalPages(data.total_pages || 1);
        setVendorGroups(data.grouped_by_vendor || []);
      }
    } catch (err) {
      console.error("Failed to load recon results:", err);
    } finally {
      setLoading(false);
    }
  }, [resolvedRunId, activeTab, page, search, groupByVendor]);

  useEffect(() => {
    loadRun();
  }, [loadRun]);

  useEffect(() => {
    loadResults();
  }, [loadResults]);

  const summary = runData?.summary || {};
  const tabs = [
    { key: "missing_in_2b", label: "Missing in 2B", count: Number(summary.missing_in_2b || 0), color: "text-status-bad" },
    { key: "matched", label: "Matched", count: Number(summary.matched || 0), color: "text-status-ok" },
    { key: "probable", label: "Probable", count: Number(summary.probable || 0), color: "text-brand-600" },
    { key: "mismatch", label: "Mismatch", count: Number(summary.mismatch || 0), color: "text-status-warn" },
    { key: "missing_in_books", label: "Missing in Books", count: Number(summary.missing_in_books || 0), color: "text-content-muted" },
    { key: "itc_not_available", label: "ITC Unavailable", count: Number(summary.itc_not_available || 0), color: "text-status-warn" },
    { key: "excluded", label: "Excluded", count: Number(summary.excluded || 0), color: "text-content-muted" },
    { key: "duplicate", label: "Duplicates", count: Number(summary.duplicate || 0), color: "text-status-bad" },
    { key: "not_due", label: "Not Due", count: Number(summary.not_due || 0), color: "text-content-muted" },
  ];

  const handleExport = async () => {
    if (!resolvedRunId) return;
    const headers = authService.getAuthHeaders();
    const res = await fetch(`${API_BASE_URL}/api/v1/recon/runs/${resolvedRunId}/export`, { headers });
    if (!res.ok) return;
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `recon_${runData?.period || "export"}.xlsx`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const columns: ColumnDef<ReconResultItem>[] = [
    {
      key: "vendor_name",
      header: "Vendor & GSTIN",
      render: (row) => {
        const inv = row.books_invoice || row.gstr2b_invoice;
        return (
          <div>
            <span className="font-semibold text-navy-900 block truncate max-w-[200px]">
              {row.vendor_name || inv?.gstin || "Unknown"}
            </span>
            <span className="text-[10px] font-mono text-content-muted block">
              {inv?.gstin || "-"}
            </span>
          </div>
        );
      },
    },
    {
      key: "books_invoice_id",
      header: "Invoice No & Date",
      render: (row) => {
        const inv = row.books_invoice || row.gstr2b_invoice;
        return (
          <div>
            <span className="font-mono text-xs font-semibold text-navy-900 block">
              {inv?.inv_no_raw || "-"}
            </span>
            <span className="text-[10px] text-content-muted tabular-nums block">
              {inv?.inv_date || "-"}
            </span>
          </div>
        );
      },
    },
    {
      key: "taxable",
      header: "Taxable Value",
      render: (row) => {
        const inv = row.books_invoice || row.gstr2b_invoice;
        return <Money amount={Number(inv?.taxable || 0)} />;
      },
    },
    {
      key: "itc",
      header: "ITC Amount",
      render: (row) => {
        const inv = row.books_invoice || row.gstr2b_invoice;
        const itc = inv
          ? Number(inv.igst) + Number(inv.cgst) + Number(inv.sgst) + Number(inv.cess)
          : 0;
        return <Money amount={itc} className="font-bold text-navy-900" />;
      },
    },
    {
      key: "total",
      header: "Total",
      render: (row) => {
        const inv = row.books_invoice || row.gstr2b_invoice;
        return <Money amount={Number(inv?.total || 0)} />;
      },
    },
    {
      key: "reasons",
      header: "Reasons & Score",
      render: (row) => (
        <div className="flex flex-wrap items-center gap-1.5">
          <StatusPill
            status={
              row.category === "matched"
                ? "ok"
                : row.category === "probable" ||
                    row.category === "mismatch" ||
                    row.category === "itc_not_available"
                  ? "warn"
                  : row.category === "excluded" || row.category === "not_due"
                    ? "idle"
                    : "bad"
            }
            label={row.reasons[0] || row.category}
            size="sm"
          />
          {row.score && Number(row.score) > 0 && (
            <span className="text-[10px] font-mono text-content-muted">
              {(Number(row.score) * 100).toFixed(0)}%
            </span>
          )}
        </div>
      ),
    },
  ];

  const groupColumns: ColumnDef<VendorGroupSummary>[] = [
    {
      key: "vendor_name",
      header: "Vendor & PAN/GSTIN",
      render: (g) => (
        <div>
          <span className="font-semibold text-navy-900 block">{g.vendor_name}</span>
          <span className="text-[10px] font-mono text-content-muted">
            {g.gstin} (PAN: {g.pan})
          </span>
        </div>
      ),
    },
    {
      key: "row_count",
      header: "Invoices",
      render: (g) => <span className="font-semibold tabular-nums">{g.row_count}</span>,
    },
    {
      key: "total_taxable",
      header: "Taxable",
      render: (g) => <Money amount={Number(g.total_taxable)} />,
    },
    {
      key: "total_itc",
      header: "Total ITC",
      render: (g) => <Money amount={Number(g.total_itc)} className="font-bold text-navy-900" />,
    },
    {
      key: "total_amount",
      header: "Gross Total",
      render: (g) => <Money amount={Number(g.total_amount)} />,
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title={`Reconciliation Results${runData ? ` — ${runData.period}` : ""}`}
        description="Deterministic 4-pass + look-back matching output with server-side filtering and vendor grouping."
        breadcrumbs={[
          { label: "Uploads", href: "/uploads" },
          { label: "Reconciliation Results" },
        ]}
        actions={
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={handleExport}
              disabled={!resolvedRunId}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border text-navy-900 bg-surface-card hover:bg-surface-bg shadow-xs disabled:opacity-50"
            >
              <Download className="w-3.5 h-3.5" /> Export (.xlsx)
            </button>
            <Link
              href="/review"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-brand-200 text-brand-700 bg-brand-50 hover:bg-brand-100 shadow-xs"
            >
              Review Queue
            </Link>
            {activeTab === "missing_in_2b" && (
              <Link
                href="/followups"
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-sm"
              >
                <Play className="w-3.5 h-3.5" /> Start Follow-up
              </Link>
            )}
          </div>
        }
      />

      {/* Run Info & Version Diff Banner (R34) */}
      {runData && (
        <div className="mb-4 grid grid-cols-1 lg:grid-cols-2 gap-3">
          <div className="p-3.5 rounded-xl bg-surface-card border border-surface-border text-xs flex items-center justify-between">
            <div className="flex items-center gap-2 text-content-muted">
              <Info className="w-4 h-4 text-brand-600" />
              <span>
                Books v{runData.books_upload_version ?? "-"} &bull; GSTR-2B v
                {runData.gstr2b_upload_version ?? "-"} &bull; Tolerance ₹
                {String(runData.settings_snapshot?.amount_tolerance_total ?? "1.00")}
              </span>
            </div>
            <span className="font-semibold text-navy-900">
              ITC at Risk: <Money amount={Number(summary.total_itc_at_risk || 0)} />
            </span>
          </div>

          {diffData?.previous_run_id && (
            <div className="p-3.5 rounded-xl bg-brand-50/60 border border-brand-200 text-xs flex items-center justify-between">
              <div className="flex items-center gap-2 text-brand-800">
                <GitCompare className="w-4 h-4" />
                <span>
                  <strong>Revised Run Diff (R34):</strong> {diffData.newly_matched} newly matched
                  &bull; {diffData.resolved_count} resolved &bull; {diffData.newly_missing_in_2b}{" "}
                  newly missing
                </span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Summary Category Tabs */}
      <div className="grid grid-cols-3 md:grid-cols-5 lg:grid-cols-9 gap-2.5 mb-6">
        {tabs.map((tab) => {
          const isActive = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              onClick={() => {
                setActiveTab(tab.key);
                setPage(1);
              }}
              className={`p-3 rounded-xl border text-left transition-all ${
                isActive
                  ? "bg-surface-card border-brand-600 ring-1 ring-brand-600 shadow-sm"
                  : "bg-surface-card border-surface-border hover:bg-surface-bg"
              }`}
            >
              <span className="text-[11px] font-semibold text-content-muted block truncate">
                {tab.label}
              </span>
              <span className={`text-lg font-bold tabular-nums mt-0.5 block ${tab.color}`}>
                {tab.count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Filters + Group By Vendor */}
      <FilterBar
        searchPlaceholder="Search by GSTIN or invoice number..."
        searchValue={search}
        onSearchChange={(val) => {
          setSearch(val);
          setPage(1);
        }}
        actions={
          <button
            type="button"
            onClick={() => setGroupByVendor((prev) => !prev)}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border transition-colors ${
              groupByVendor
                ? "bg-brand-600 text-white border-brand-600"
                : "bg-surface-card text-navy-900 border-surface-border hover:bg-surface-bg"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Group by Vendor
          </button>
        }
      />

      {loading ? (
        <div className="py-12 flex items-center justify-center text-content-muted text-xs gap-2">
          <Loader2 className="w-4 h-4 animate-spin" /> Loading reconciliation results...
        </div>
      ) : groupByVendor ? (
        <DataTable<VendorGroupSummary>
          columns={groupColumns}
          data={vendorGroups}
          keyField="gstin"
          emptyState={
            <div className="py-10 text-center text-xs text-content-muted">
              No grouped vendor rows in this category.
            </div>
          }
        />
      ) : (
        <>
          <DataTable<ReconResultItem>
            columns={columns}
            data={items}
            keyField="id"
            emptyState={
              <div className="py-10 text-center text-xs text-content-muted">
                No reconciliation records match the current filter.
              </div>
            }
          />
          {total > 0 && (
            <div className="mt-4 flex items-center justify-between text-xs text-content-muted">
              <span>
                Showing page {page} of {totalPages} ({total} total rows)
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded border border-surface-border bg-surface-card disabled:opacity-40"
                >
                  <ChevronLeft className="w-3.5 h-3.5" /> Prev
                </button>
                <button
                  type="button"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded border border-surface-border bg-surface-card disabled:opacity-40"
                >
                  Next <ChevronRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </AppShell>
  );
}
