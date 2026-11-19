"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { FilterBar } from "@/components/tables/FilterBar";
import { Upload, Eye, ShieldAlert, AlertTriangle } from "lucide-react";
import { authService } from "@/lib/auth";

interface VendorRow {
  id: string;
  name: string;
  gstin: string;
  pan: string;
  state_code: string;
  status: string;
  filing_frequency: string;
  preferred_language: string;
  is_sensitive: boolean;
  contact_status: string;
  contacts_count: number;
  open_cases_count: number;
  created_at: string;
}

export default function VendorsPage() {
  const [vendors, setVendors] = useState<VendorRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");

  const fetchVendors = async () => {
    setLoading(true);
    try {
      const headers = authService.getAuthHeaders();
      const params = new URLSearchParams();
      if (search) params.set("q", search);
      if (statusFilter) params.set("status", statusFilter);

      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/vendors?${params.toString()}`, {
        headers,
      });

      if (res.ok) {
        const data = await res.json();
        setVendors(data);
      }
    } catch (err) {
      console.error("Failed to load vendors:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVendors();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, statusFilter]);

  const columns: ColumnDef<VendorRow>[] = [
    {
      key: "name",
      header: "Vendor Name",
      render: (row) => (
        <div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-navy-900 block">{row.name}</span>
            {row.is_sensitive && (
              <span className="inline-flex items-center gap-0.5 px-1.5 py-0.5 text-[10px] font-bold rounded bg-amber-50 text-amber-800 border border-amber-200">
                <ShieldAlert className="w-3 h-3 text-amber-600" /> Sensitive
              </span>
            )}
          </div>
          <span className="text-[10px] text-content-muted">State: {row.state_code}</span>
        </div>
      ),
    },
    {
      key: "gstin",
      header: "GSTIN / PAN",
      render: (row) => (
        <div>
          <span className="font-mono text-xs font-semibold text-navy-900 block">{row.gstin}</span>
          <span className="font-mono text-[10px] text-content-muted">PAN: {row.pan}</span>
        </div>
      ),
    },
    {
      key: "status",
      header: "Status",
      render: (row) => {
        const pillStatus = row.status === "active" ? "ok" : row.status === "blocked" ? "bad" : "warn";
        return <StatusPill status={pillStatus} label={row.status} size="sm" />;
      },
    },
    {
      key: "filing_frequency",
      header: "Filing",
      render: (row) => (
        <span className="text-xs uppercase font-medium text-content-muted">
          {row.filing_frequency}
        </span>
      ),
    },
    {
      key: "preferred_language",
      header: "Lang",
      render: (row) => (
        <span className="font-mono text-xs uppercase bg-brand-50 px-2 py-0.5 rounded text-brand-700 font-semibold">
          {row.preferred_language}
        </span>
      ),
    },
    {
      key: "contact_status",
      header: "Contact State",
      render: (row) => {
        if (row.contact_status === "no_valid_contact") {
          return (
            <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-status-critical bg-status-critical/10 px-2 py-0.5 rounded">
              <AlertTriangle className="w-3 h-3" /> No Contact
            </span>
          );
        }
        return (
          <span className="text-xs text-content-muted">
            {row.contacts_count} contact{row.contacts_count !== 1 ? "s" : ""}
          </span>
        );
      },
    },
    {
      key: "actions",
      header: "",
      className: "text-right",
      render: (row) => (
        <Link
          href={`/vendors/${row.id}`}
          className="text-xs text-brand-600 hover:text-brand-700 font-semibold inline-flex items-center gap-1"
        >
          <Eye className="w-3.5 h-3.5" /> View
        </Link>
      ),
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title="Vendor Master Directory"
        description="Manage supplier profiles, verified communication contacts, channel consents, and filing frequencies."
        actions={
          <div className="flex items-center gap-2">
            <Link
              href="/vendors/import"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-surface-card border border-surface-border text-navy-900 rounded-md text-xs font-semibold hover:bg-surface-bg shadow-xs transition-colors"
            >
              <Upload className="w-3.5 h-3.5" /> Import Vendors
            </Link>
          </div>
        }
      />

      <div className="space-y-4">
        <FilterBar
          searchValue={search}
          onSearchChange={setSearch}
          searchPlaceholder="Search by vendor name, GSTIN, or PAN..."
        />

        {loading ? (
          <div className="rounded-xl border border-surface-border bg-surface-card p-12 text-center text-sm text-content-muted">
            Loading vendors directory...
          </div>
        ) : (
          <DataTable columns={columns} data={vendors} keyField="id" selectable />
        )}
      </div>
    </AppShell>
  );
}
