"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { DateTime } from "@/components/ui/DateTime";
import { Upload, Plus, FileSpreadsheet, Eye, History } from "lucide-react";
import { mockUploads } from "../../../../tests/mocks/data";

interface UploadRow {
  id: string;
  kind: string;
  period: string;
  version: number;
  status: string;
  rowCount: number;
  fileName: string;
  fileSize: string;
  uploadedBy: string;
  uploadedAt: string;
}

export default function UploadsPage() {
  const [uploads] = useState<UploadRow[]>(mockUploads);

  const columns: ColumnDef<UploadRow>[] = [
    {
      key: "fileName",
      header: "File Details",
      render: (row) => (
        <div className="flex items-center gap-2.5">
          <FileSpreadsheet className="w-5 h-5 text-brand-600 flex-shrink-0" />
          <div>
            <span className="font-semibold text-navy-900 block truncate max-w-[220px]">
              {row.fileName}
            </span>
            <span className="text-[10px] text-content-muted">
              {row.fileSize} • {row.rowCount.toLocaleString("en-IN")} rows
            </span>
          </div>
        </div>
      ),
    },
    {
      key: "kind",
      header: "Register Type",
      render: (row) => (
        <span className="font-mono text-xs font-semibold uppercase text-brand-700 bg-brand-50 px-2 py-0.5 rounded border border-brand-100">
          {row.kind === "books" ? "Tally Books" : "GSTR-2B"}
        </span>
      ),
    },
    {
      key: "period",
      header: "Return Period",
      render: (row) => <span className="font-medium text-navy-900">{row.period}</span>,
    },
    {
      key: "version",
      header: "Version",
      render: (row) => (
        <span className="inline-flex items-center gap-1 text-xs text-content-text">
          <History className="w-3.5 h-3.5 text-content-muted" /> v{row.version}
        </span>
      ),
    },
    {
      key: "status",
      header: "Status",
      render: (row) => (
        <StatusPill
          status={row.status === "parsed" ? "ok" : "warn"}
          label={row.status}
          size="sm"
        />
      ),
    },
    {
      key: "uploadedBy",
      header: "Uploaded By",
      render: (row) => (
        <div>
          <span className="text-xs text-navy-900 block">{row.uploadedBy}</span>
          <DateTime date={row.uploadedAt} includeTime className="text-[10px] text-content-muted block" />
        </div>
      ),
    },
    {
      key: "actions",
      header: "",
      className: "text-right",
      render: (row) => (
        <Link
          href={`/uploads/${row.id}`}
          className="inline-flex items-center gap-1 text-xs text-brand-600 hover:text-brand-700 font-semibold"
        >
          <Eye className="w-3.5 h-3.5" /> View
        </Link>
      ),
    },
  ];

  return (
    <AppShell>
      <PageHeader
        title="File Uploads & Registers"
        description="Manage ingested Tally purchase registers and auto-drafted GSTR-2B statements."
        actions={
          <Link
            href="/uploads/new"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            New Upload
          </Link>
        }
      />

      <DataTable
        columns={columns}
        data={uploads}
        keyField="id"
      />
    </AppShell>
  );
}
