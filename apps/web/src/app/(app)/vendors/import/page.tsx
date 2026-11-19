"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { FileDropzone } from "@/components/forms/FileDropzone";
import { Stepper } from "@/components/ui/Stepper";
import { Upload, ArrowRight, ArrowLeft, Download, CheckCircle2, AlertTriangle } from "lucide-react";
import { authService } from "@/lib/auth";

interface ImportError {
  row_number: number;
  column: string;
  message: string;
  raw_value?: string | null;
}

interface ImportPreview {
  import_id: string;
  total_rows: number;
  valid_rows_count: number;
  error_rows_count: number;
  duplicate_rows_count: number;
  pan_groups_count: number;
  preview_rows: any[];
  errors: ImportError[];
}

export default function VendorImportWizardPage() {
  const router = useRouter();
  const [activeStep, setActiveStep] = useState(0);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [preview, setPreview] = useState<ImportPreview | null>(null);
  const [errorMessage, setErrorMessage] = useState("");

  const steps = [
    { id: 0, label: "Select File", description: "Upload CSV/Excel" },
    { id: 1, label: "Validation & Deduplication", description: "GSTIN Checksum & PAN" },
    { id: 2, label: "Confirm & Commit", description: "Append to Master" },
  ];

  const handleFileSelect = async (selected: File) => {
    if (!selected) return;
    setFile(selected);
    setUploading(true);
    setErrorMessage("");

    try {
      const headers = authService.getAuthHeaders();
      const formData = new FormData();
      formData.append("file", selected);

      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/vendors/import/preview`, {
        method: "POST",
        headers: {
          Authorization: headers["Authorization"] || "",
          "X-Company-Id": headers["X-Company-Id"] || "",
        },
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        setErrorMessage(err.error?.message || "Failed to process import file");
        return;
      }

      const data = await res.json();
      setPreview(data);
      setActiveStep(1);
    } catch (err: any) {
      setErrorMessage(err.message || "Network error while uploading file");
    } finally {
      setUploading(false);
    }
  };

  const handleCommit = async () => {
    if (!preview) return;
    setCommitting(true);
    setErrorMessage("");

    try {
      const headers = authService.getAuthHeaders();
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/vendors/import/commit`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({ import_id: preview.import_id }),
      });

      if (!res.ok) {
        const err = await res.json();
        setErrorMessage(err.error?.message || "Failed to commit vendors");
        return;
      }

      router.push("/vendors");
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to commit vendors");
    } finally {
      setCommitting(false);
    }
  };

  const downloadErrorReport = () => {
    if (!preview) return;
    const headers = authService.getAuthHeaders();
    const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    window.open(`${API_BASE_URL}/api/v1/vendors/import/${preview.import_id}/errors`, "_blank");
  };

  return (
    <AppShell>
      <PageHeader
        title="Import Vendors"
        description="Batch import suppliers with live checksum validation, contact verification, and consent classification (F33)."
        breadcrumbs={[
          { label: "Vendors", href: "/vendors" },
          { label: "Import" },
        ]}
      />

      <div className="rounded-xl bg-surface-card p-6 border border-surface-border shadow-sm mb-6">
        <Stepper steps={steps} activeStep={activeStep} onStepClick={setActiveStep} />
      </div>

      <div className="rounded-xl bg-surface-card p-8 border border-surface-border shadow-sm">
        {errorMessage && (
          <div className="mb-6 p-4 rounded-lg bg-status-critical/10 border border-status-critical/20 text-xs text-status-critical flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{errorMessage}</span>
          </div>
        )}

        {activeStep === 0 && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Upload Vendor Directory File</h3>
            <p className="text-xs text-content-muted">
              File must contain columns: Vendor Name, GSTIN, Mobile/WhatsApp, Email, Preferred Language (en/hi/mr), Consent Source.
            </p>
            {uploading ? (
              <div className="p-12 text-center text-xs text-content-muted">Processing and validating rows...</div>
            ) : (
              <FileDropzone onFileSelect={handleFileSelect} />
            )}
          </div>
        )}

        {activeStep === 1 && preview && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-navy-900">Validation & Duplicate Detection</h3>
                <p className="text-xs text-content-muted">
                  Inspected {preview.total_rows} rows. Verified against Section 2 GSTIN checksums and database duplicates.
                </p>
              </div>

              {preview.error_rows_count > 0 && (
                <button
                  onClick={downloadErrorReport}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
                >
                  <Download className="w-3.5 h-3.5" /> Download Error File
                </button>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="p-4 rounded-lg bg-surface-bg border border-surface-border text-xs">
                <span className="text-content-muted block">Total Rows</span>
                <span className="text-base font-bold text-navy-900 block mt-1">{preview.total_rows}</span>
              </div>
              <div className="p-4 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs">
                <span className="text-status-ok block font-semibold">Valid Vendors</span>
                <span className="text-base font-bold text-status-ok block mt-1">{preview.valid_rows_count}</span>
              </div>
              <div className="p-4 rounded-lg bg-status-critical/10 border border-status-critical/20 text-xs">
                <span className="text-status-critical block font-semibold">Validation Errors</span>
                <span className="text-base font-bold text-status-critical block mt-1">{preview.error_rows_count}</span>
              </div>
              <div className="p-4 rounded-lg bg-amber-50 border border-amber-200 text-xs">
                <span className="text-amber-800 block font-semibold">Duplicates Detected</span>
                <span className="text-base font-bold text-amber-800 block mt-1">{preview.duplicate_rows_count}</span>
              </div>
            </div>

            {preview.errors.length > 0 && (
              <div className="border border-surface-border rounded-lg overflow-hidden">
                <div className="bg-surface-bg px-4 py-2 border-b border-surface-border text-xs font-bold text-navy-900">
                  Sample Errors (First {preview.errors.length})
                </div>
                <div className="max-h-60 overflow-y-auto divide-y divide-surface-border text-xs">
                  {preview.errors.map((e, idx) => (
                    <div key={idx} className="p-3 flex items-center justify-between">
                      <span className="font-mono text-content-muted">Row {e.row_number} [{e.column}]</span>
                      <span className="text-status-critical font-medium">{e.message}</span>
                      {e.raw_value && <span className="font-mono text-content-muted text-[11px]">{e.raw_value}</span>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="flex items-center justify-between pt-4 border-t border-surface-border">
              <button
                onClick={() => setActiveStep(0)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-md border border-surface-border font-medium hover:bg-surface-bg"
              >
                <ArrowLeft className="w-3.5 h-3.5" /> Back
              </button>
              <button
                onClick={() => setActiveStep(2)}
                disabled={preview.valid_rows_count === 0}
                className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-xs disabled:opacity-50"
              >
                Continue to Commit <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}

        {activeStep === 2 && preview && (
          <div className="space-y-6">
            <div>
              <h3 className="text-sm font-bold text-navy-900">Confirm & Commit to Master</h3>
              <p className="text-xs text-content-muted">
                You are about to import {preview.valid_rows_count} valid vendors. All imported contacts will receive initial consent records with source &apos;import&apos; (F33).
              </p>
            </div>

            <div className="p-4 rounded-lg bg-surface-bg border border-surface-border text-xs space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-content-muted">Vendors to Append:</span>
                <span className="font-bold text-navy-900">{preview.valid_rows_count}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-content-muted">Skipped (Errors or Duplicates):</span>
                <span className="font-bold text-status-critical">
                  {preview.total_rows - preview.valid_rows_count}
                </span>
              </div>
            </div>

            <div className="flex items-center justify-between pt-4 border-t border-surface-border">
              <button
                onClick={() => setActiveStep(1)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-md border border-surface-border font-medium hover:bg-surface-bg"
              >
                <ArrowLeft className="w-3.5 h-3.5" /> Back
              </button>
              <button
                onClick={handleCommit}
                disabled={committing}
                className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-xs disabled:opacity-50"
              >
                <CheckCircle2 className="w-4 h-4" /> {committing ? "Importing..." : "Commit Import"}
              </button>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
