"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { FilterBar } from "@/components/tables/FilterBar";
import { Upload, Plus, Eye, Users } from "lucide-react";
import { mockVendors } from "../../../../tests/mocks/data";

interface VendorRow {
  id: string;
  name: string;
  gstin: string;
  pan: string;
  stateCode: string;
  status: string;
  filingFrequency: string;
  language: string;
  isSensitive: boolean;
  owner: string;
  contactsCount: number;
  reliabilityScore: number;
}

export default function VendorsPage() {
  const [vendors] = useState<VendorRow[]>(mockVendors);
  const [search, setSearch] = useState("");

  const filtered = vendors.filter(
    (v) =>
      search === "" ||
      v.name.toLowerCase().includes(search.toLowerCase()) ||
      v.gstin.toLowerCase().includes(search.toLowerCase())
  );

  const columns: ColumnDef<VendorRow>[] = [
    {
      key: "name",
      header: "Vendor Name",
      render: (row) => (
        <div>
          <span className="font-semibold text-navy-900 block">{row.name}</span>
          <span className="text-[10px] text-content-muted">Owner: {row.owner}</span>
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
      render: (row) => (
        <StatusPill status="ok" label={row.status} size="sm" />
      ),
    },
    {
      key: "filingFrequency",
      header: "Filing",
      render: (row) => (
        <span className="text-xs uppercase font-medium text-content-muted">
          {row.filingFrequency}
        </span>
      ),
    },
    {
      key: "language",
      header: "Language",
      render: (row) => (
        <span className="font-mono text-xs uppercase bg-brand-50 px-2 py-0.5 rounded text-brand-700">
          {row.language}
        </span>
      ),
    },
    {
      key: "reliabilityScore",
      header: "Reliability",
      render: (row) => (
        <div className="flex items-center gap-1.5">
          <div className="w-12 bg-surface-border rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-brand-600 h-full rounded-full"
              style={{ width: `${row.reliabilityScore}%` }}
            />
          </div>
          <span className="text-xs font-bold tabular-nums text-navy-900">
            {row.reliabilityScore}%
          </span>
        </div>
      ),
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

        <DataTable columns={columns} data={filtered} keyField="id" selectable />
      </div>
    </AppShell>
  );
}
