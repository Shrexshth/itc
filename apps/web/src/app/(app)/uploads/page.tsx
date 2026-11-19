"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { DataTable, ColumnDef } from "@/components/tables/DataTable";
import { StatusPill } from "@/components/status/StatusPill";
import { DateTime } from "@/components/ui/DateTime";
import { Upload as UploadIcon, Plus, FileSpreadsheet, Eye, History } from "lucide-react";
import { authService } from "@/lib/auth";

interface UploadRow {
  id: string;
  kind: string;
  period: string;
  version: number;
  status: string;
  row_count?: number | null;
  file_path: string;
  size_bytes: number;
  uploaded_by?: string | null;
  created_at: string;
}

export default function UploadsPage() {
  const [uploads, setUploads] = useState<UploadRow[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchUploads = async () => {
    try {
      const headers = authService.getAuthHeaders();
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/uploads`, { headers });
      if (res.ok) {
        const data = await res.json();
        setUploads(data);
      }
    } catch (err) {
      console.error("Failed to fetch uploads:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUploads();
  }, []);

  const columns: ColumnDef<UploadRow>[] = [
    {
      key: "file_path",
      header: "File Details",
      render: (row) => {
        const fileName = row.file_path.split("/").pop() || "upload";
        const sizeMb = (row.size_bytes / (1024 * 1024)).toFixed(2);
        return (
          <div className="flex items-center gap-2.5">
            <FileSpreadsheet className="w-5 h-5 text-brand-600 flex-shrink-0" />
            <div>
              <span className="font-semibold text-navy-900 block truncate max-w-[220px]">
                {fileName}
              </span>
              <span className="text-[10px] text-content-muted">
                {sizeMb} MB • {(row.row_count || 0).toLocaleString("en-IN")} rows
              </span>
            </div>
          </div>
        );
      },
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
      render: (row) => {
        const pillStatus =
          row.status === "parsed"
            ? "ok"
            : row.status === "failed"
            ? "bad"
            : row.status === "superseded"
            ? "idle"
            : "warn";
        return <StatusPill status={pillStatus} label={row.status} size="sm" />;
      },
    },
    {
      key: "created_at",
      header: "Uploaded At",
      render: (row) => (
        <DateTime date={row.created_at} includeTime className="text-xs text-content-muted block" />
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

      {loading ? (
        <div className="rounded-xl border border-surface-border bg-surface-card p-12 text-center text-xs text-content-muted">
          Loading uploads...
        </div>
      ) : (
        <DataTable columns={columns} data={uploads} keyField="id" />
      )}
    </AppShell>
  );
}
