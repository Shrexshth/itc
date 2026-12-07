"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Stepper } from "@/components/ui/Stepper";
import { FileDropzone } from "@/components/forms/FileDropzone";
import { ColumnMapper, TargetField } from "@/components/forms/ColumnMapper";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import {
  ArrowLeft,
  ArrowRight,
  Download,
  Play,
  AlertTriangle,
  CheckCircle2,
  AlertCircle,
  Loader2,
  FileSpreadsheet,
} from "lucide-react";
import { authService } from "@/lib/auth";

interface PreviewData {
  headers: string[];
  detected_mapping: Record<string, string>;
  detected_period?: string | null;
  period_matches: boolean;
  sheets: string[];
  total_rows: number;
  valid_rows_count: number;
  errors_count: number;
  missing_gstin_count: number;
  voucher_aggregated_count: number;
  preview_rows: Array<{
    row_number?: number;
    gstin?: string;
    pan?: string;
    inv_no_norm?: string;
    inv_no_raw?: string;
    inv_date?: string;
    taxable?: number | string;
    total?: number | string;
    doc_type?: string;
    flags?: string[];
  }>;
  errors: Array<{
    row_number: number;
    column: string;
    message: string;
    raw_value?: string | null;
  }>;
}

export default function NewUploadWizardPage() {
  const router = useRouter();
  const [activeStep, setActiveStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Step 0: Upload Details
  const [kind, setKind] = useState<"books" | "gstr2b">("books");
  const [period, setPeriod] = useState("2026-11-01");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadId, setUploadId] = useState<string | null>(null);

  // Step 1: Mapping & Preview Data
  const [preview, setPreview] = useState<PreviewData | null>(null);
  const [selectedSheet, setSelectedSheet] = useState<string>("");
  const [mapping, setMapping] = useState<Record<string, string>>({
    gstin: "Supplier GSTIN",
    inv_no: "Invoice No",
    inv_date: "Invoice Date",
    taxable: "Taxable Value",
    total: "Total Amount",
  });

  // Step 3: Options
  const [dryRun, setDryRun] = useState(false);
  const [aggregateVouchers, setAggregateVouchers] = useState(true);

  const steps = [
    { id: 0, label: "Choose & Upload", description: "Format & Period" },
    { id: 1, label: "Column Mapping", description: "Auto-guess & Presets" },
    { id: 2, label: "Validation Preview", description: "Row checks & Errors" },
    { id: 3, label: "Confirm & Run", description: "Launch Reconciliation" },
  ];

  const targetFields: TargetField[] = [
    { key: "gstin", label: "Supplier GSTIN", required: true, sampleDescription: "15-digit alphanumeric GST identification" },
    { key: "inv_no", label: "Invoice Number", required: true, sampleDescription: "Supplier invoice number (normalized)" },
    { key: "inv_date", label: "Invoice Date", required: true, sampleDescription: "Date of invoice (day-first: dd/mm/yyyy)" },
    { key: "taxable", label: "Taxable Value", required: true, sampleDescription: "Base purchase amount before GST" },
    { key: "total", label: "Total Amount", required: true, sampleDescription: "Gross invoice total including all taxes" },
    { key: "igst", label: "Integrated Tax (IGST)", required: false, sampleDescription: "Inter-state GST amount" },
    { key: "cgst", label: "Central Tax (CGST)", required: false, sampleDescription: "Intra-state central GST amount" },
    { key: "sgst", label: "State Tax (SGST)", required: false, sampleDescription: "Intra-state state GST amount" },
    { key: "cess", label: "Cess Amount", required: false, sampleDescription: "GST Compensation Cess" },
    { key: "voucher_no", label: "Voucher Number", required: false, sampleDescription: "Voucher / Bill reference (U10)" },
    { key: "party_name", label: "Party Name", required: false, sampleDescription: "Vendor / Supplier Trade Name" },
  ];

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const extractErrorMessage = (errBody: any, fallback: string): string => {
    if (!errBody) return fallback;
    if (typeof errBody.error?.message === "string") return errBody.error.message;
    if (typeof errBody.detail === "string") return errBody.detail;
    if (Array.isArray(errBody.detail)) {
      return errBody.detail
        .map((d: any) => d?.msg || JSON.stringify(d))
        .join("; ");
    }
    return fallback;
  };

  const fetchPreview = async (id: string, sheet?: string) => {
    const headers = authService.getAuthHeaders();
    const sheetQuery = sheet ? `?sheet=${encodeURIComponent(sheet)}` : "";
    const res = await fetch(`${API_BASE_URL}/api/v1/uploads/${id}/preview${sheetQuery}`, {
      headers,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => null);
      throw new Error(extractErrorMessage(err, "Preview generation failed"));
    }
    const data: PreviewData = await res.json();
    setPreview(data);
    if (data.sheets && data.sheets.length > 0 && !selectedSheet) {
      setSelectedSheet(data.sheets[0]);
    }
    if (data.detected_mapping && Object.keys(data.detected_mapping).length > 0) {
      setMapping((prev) => ({ ...prev, ...data.detected_mapping }));
    }
    return data;
  };

  const handleUploadAndProceed = async () => {
    if (!selectedFile) {
      setErrorMsg("Please select a file to upload.");
      return;
    }
    setLoading(true);
    setErrorMsg(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      formData.append("kind", kind);
      formData.append("period", period);

      const authHeaders = authService.getAuthHeaders();
      const multipartHeaders: Record<string, string> = {};
      if (authHeaders["Authorization"]) {
        multipartHeaders["Authorization"] = authHeaders["Authorization"];
      }
      if (authHeaders["X-Company-Id"]) {
        multipartHeaders["X-Company-Id"] = authHeaders["X-Company-Id"];
      }

      const res = await fetch(`${API_BASE_URL}/api/v1/uploads`, {
        method: "POST",
        headers: multipartHeaders,
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json().catch(() => null);
        if (res.status === 409) {
          throw new Error(
            extractErrorMessage(err, "Duplicate file detected for this filing period (Case U01).")
          );
        }
        throw new Error(extractErrorMessage(err, "Upload failed"));
      }

      const upload = await res.json();
      setUploadId(upload.id);

      await fetchPreview(upload.id);
      setActiveStep(1);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to process upload");
    } finally {
      setLoading(false);
    }
  };

  const handleCommitParse = async () => {
    if (!uploadId) return;
    setLoading(true);
    setErrorMsg(null);

    try {
      const authHeaders = authService.getAuthHeaders();
      const res = await fetch(`${API_BASE_URL}/api/v1/uploads/${uploadId}/parse`, {
        method: "POST",
        headers: {
          ...authHeaders,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          selected_sheet: selectedSheet || undefined,
          mapping: kind === "books" ? mapping : undefined,
          aggregate_vouchers: aggregateVouchers,
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Failed to parse and commit upload" }));
        throw new Error(err.detail || "Failed to parse upload");
      }

      const reconRes = await fetch(`${API_BASE_URL}/api/v1/recon/runs`, {
        method: "POST",
        headers: {
          ...authHeaders,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          period,
          books_upload_id: kind === "books" ? uploadId : undefined,
          gstr2b_upload_id: kind === "gstr2b" ? uploadId : undefined,
          dry_run: dryRun,
        }),
      });

      if (reconRes.ok) {
        const runData = await reconRes.json();
        if (!dryRun && runData.id) {
          router.push(`/reconciliation/${runData.id}`);
          return;
        }
      }

      router.push("/uploads");
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to commit upload");
    } finally {
      setLoading(false);
    }
  };

  const handleNext = async () => {
    if (activeStep === 0) {
      await handleUploadAndProceed();
    } else if (activeStep === 1) {
      setActiveStep(2);
    } else if (activeStep === 2) {
      setActiveStep(3);
    } else if (activeStep === 3) {
      await handleCommitParse();
    }
  };

  const handleBack = () => {
    setErrorMsg(null);
    if (activeStep > 0) setActiveStep(activeStep - 1);
  };

  return (
    <AppShell>
      <PageHeader
        title="Upload Register / GSTR-2B"
        description="Ingest purchase registers and 2B statements with automatic column mapping and validation."
        breadcrumbs={[
          { label: "Uploads", href: "/uploads" },
          { label: "New Upload Wizard" },
        ]}
      />

      {errorMsg && (
        <div className="mb-6 p-4 rounded-xl border border-status-bad/30 bg-status-bad/10 text-status-bad text-xs flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{errorMsg}</span>
          </div>
          <button
            type="button"
            onClick={() => setErrorMsg(null)}
            className="text-status-bad font-semibold hover:underline"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Stepper Card */}
      <div className="rounded-xl bg-surface-card p-6 border border-surface-border shadow-sm mb-6">
        <Stepper steps={steps} activeStep={activeStep} onStepClick={(step) => {
          if (step < activeStep) setActiveStep(step);
        }} />
      </div>

      {/* Step Container */}
      <div className="rounded-xl bg-surface-card p-6 lg:p-8 border border-surface-border shadow-sm">
        {/* Step 0: Upload & Details */}
        {activeStep === 0 && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                  Register Kind
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <button
                    type="button"
                    onClick={() => setKind("books")}
                    className={`p-3 rounded-lg border text-left transition-all ${
                      kind === "books"
                        ? "border-brand-600 bg-brand-50/50 text-navy-900 font-semibold shadow-xs"
                        : "border-surface-border bg-surface-card text-content-muted"
                    }`}
                  >
                    <span className="block text-xs">Tally Purchase Register</span>
                    <span className="text-[10px] text-content-muted">Excel / CSV export</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setKind("gstr2b")}
                    className={`p-3 rounded-lg border text-left transition-all ${
                      kind === "gstr2b"
                        ? "border-brand-600 bg-brand-50/50 text-navy-900 font-semibold shadow-xs"
                        : "border-surface-border bg-surface-card text-content-muted"
                    }`}
                  >
                    <span className="block text-xs">GSTR-2B Statement</span>
                    <span className="text-[10px] text-content-muted">Portal Excel / JSON</span>
                  </button>
                </div>
              </div>

              <div>
                <label htmlFor="period-select" className="block text-xs font-semibold text-navy-900 mb-1.5">
                  Return Filing Period
                </label>
                <select
                  id="period-select"
                  aria-label="Return Filing Period"
                  value={period}
                  onChange={(e) => setPeriod(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
                >
                  <option value="2026-11-01">November 2026</option>
                  <option value="2026-10-01">October 2026</option>
                  <option value="2026-09-01">September 2026</option>
                  <option value="2026-08-01">August 2026</option>
                  <option value="2026-07-01">July 2026</option>
                  <option value="2026-06-01">June 2026</option>
                  <option value="2026-05-01">May 2026</option>
                  <option value="2024-05-01">May 2024</option>
                </select>
                <span className="text-[11px] text-content-muted mt-1 block">
                  Dates falling outside selected period are detected and flagged (Case U03).
                </span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-navy-900 mb-2">
                Drop Excel, CSV, or Portal JSON File
              </label>
              <FileDropzone onFileSelect={(file) => setSelectedFile(file)} />
              {selectedFile && (
                <div className="mt-3 flex items-center gap-2 text-xs text-brand-700 bg-brand-50 p-2.5 rounded-lg border border-brand-100">
                  <FileSpreadsheet className="w-4 h-4" />
                  <span className="font-medium">{selectedFile.name}</span>
                  <span className="text-content-muted">({(selectedFile.size / 1024).toFixed(1)} KB)</span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Step 1: Mapping & Preview */}
        {activeStep === 1 && preview && (
          <div className="space-y-6">
            {/* Period Mismatch Warning (U03) */}
            {!preview.period_matches && preview.detected_period && (
              <div className="p-4 rounded-xl border border-status-warn/40 bg-status-warn/10 text-status-warn text-xs flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                  <span>
                    <strong>Period Mismatch (Case U03):</strong> File invoices are primarily from{" "}
                    <strong>{preview.detected_period}</strong>, but upload was registered for{" "}
                    <strong>{period}</strong>.
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setPeriod(preview.detected_period!)}
                  className="px-2.5 py-1 text-xs font-semibold rounded bg-status-warn text-white hover:bg-status-warn/90"
                >
                  Switch Period to {preview.detected_period}
                </button>
              </div>
            )}

            {/* Sheet Selector for Excel (U04) */}
            {preview.sheets && preview.sheets.length > 1 && (
              <div className="p-3 bg-surface-bg rounded-lg border border-surface-border">
                <label className="block text-xs font-semibold text-navy-900 mb-1">
                  Select Excel Sheet (Multiple sheets detected):
                </label>
                <select
                  value={selectedSheet}
                  onChange={(e) => {
                    const nextSheet = e.target.value;
                    setSelectedSheet(nextSheet);
                    if (uploadId) fetchPreview(uploadId, nextSheet);
                  }}
                  className="px-3 py-1.5 text-xs border border-surface-border rounded-lg bg-surface-card"
                >
                  {preview.sheets.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div>
              <h3 className="text-sm font-bold text-navy-900">Map Columns to Schema</h3>
              <p className="text-xs text-content-muted mt-0.5">
                Verify detected headers against 7teen core reconciliation targets.
              </p>
            </div>

            <ColumnMapper
              targets={targetFields}
              detectedHeaders={preview.headers}
              mapping={mapping}
              onMappingChange={(targetKey, headerName) =>
                setMapping((prev) => ({ ...prev, [targetKey]: headerName }))
              }
            />
          </div>
        )}

        {/* Step 2: Validation Preview */}
        {activeStep === 2 && preview && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-navy-900">Validation Summary & Preview</h3>
                <p className="text-xs text-content-muted mt-0.5">
                  Parsed first {preview.preview_rows.length} rows out of {preview.total_rows} total rows.
                </p>
              </div>

              {uploadId && (
                <a
                  href={`${API_BASE_URL}/api/v1/uploads/${uploadId}/errors`}
                  download
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border text-navy-900 bg-surface-card hover:bg-surface-bg shadow-xs"
                >
                  <Download className="w-3.5 h-3.5" /> Download Errors (.csv)
                </a>
              )}
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="p-3 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs">
                <span className="font-bold text-status-ok block">{preview.valid_rows_count} Rows Valid</span>
                <span className="text-[11px] text-content-muted">Ready for matching</span>
              </div>
              <div className="p-3 rounded-lg bg-status-warn/10 border border-status-warn/20 text-xs">
                <span className="font-bold text-status-warn block">{preview.missing_gstin_count} Missing GSTIN</span>
                <span className="text-[11px] text-content-muted">Quarantine bucket (U11)</span>
              </div>
              <div className="p-3 rounded-lg bg-brand-50 border border-brand-100 text-xs">
                <span className="font-bold text-brand-700 block">{preview.voucher_aggregated_count} Lines Merged</span>
                <span className="text-[11px] text-content-muted">Voucher aggregated (U10)</span>
              </div>
              <div className="p-3 rounded-lg bg-status-bad/10 border border-status-bad/20 text-xs">
                <span className="font-bold text-status-bad block">{preview.errors_count} Validation Errors</span>
                <span className="text-[11px] text-content-muted">Row errors flagged</span>
              </div>
            </div>

            {/* Table preview */}
            <div className="rounded-lg border border-surface-border overflow-hidden">
              <table className="w-full text-xs text-left">
                <thead className="bg-surface-bg text-content-muted border-b border-surface-border">
                  <tr>
                    <th className="p-2.5">Row #</th>
                    <th className="p-2.5">GSTIN</th>
                    <th className="p-2.5">Invoice No</th>
                    <th className="p-2.5">Date</th>
                    <th className="p-2.5">Taxable</th>
                    <th className="p-2.5">Total</th>
                    <th className="p-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-surface-border">
                  {preview.preview_rows.map((row, idx) => (
                    <tr key={idx} className={row.flags?.includes("missing_gstin") ? "bg-status-warn/5" : ""}>
                      <td className="p-2.5 tabular-nums text-content-muted">{row.row_number || idx + 1}</td>
                      <td className="p-2.5 font-mono">{row.gstin || "MISSING"}</td>
                      <td className="p-2.5 font-mono">{row.inv_no_norm || row.inv_no_raw || "-"}</td>
                      <td className="p-2.5 tabular-nums">{row.inv_date || "-"}</td>
                      <td className="p-2.5 tabular-nums">
                        <Money amount={Number(row.taxable || 0)} />
                      </td>
                      <td className="p-2.5 tabular-nums">
                        <Money amount={Number(row.total || 0)} />
                      </td>
                      <td className="p-2.5">
                        <StatusPill
                          status={row.flags?.includes("missing_gstin") ? "warn" : "ok"}
                          label={row.flags?.includes("missing_gstin") ? "Quarantine" : "Valid"}
                          size="sm"
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Step 3: Confirm & Launch */}
        {activeStep === 3 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-sm font-bold text-navy-900">Confirm & Launch Reconciliation</h3>
              <p className="text-xs text-content-muted mt-0.5">
                Review your configuration before initiating the matching job.
              </p>
            </div>

            <div className="p-5 rounded-xl bg-surface-bg border border-surface-border space-y-3 text-xs">
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Register Type</span>
                <span className="font-semibold text-navy-900 uppercase">
                  {kind === "books" ? "Tally Purchase Register" : "GSTR-2B Statement"}
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Period</span>
                <span className="font-semibold text-navy-900">{period}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Parsed Valid Rows</span>
                <span className="font-semibold text-navy-900 tabular-nums">
                  {preview?.valid_rows_count || 0} rows
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Voucher Aggregation (Case U10)</span>
                <span className="font-semibold text-brand-700">
                  {aggregateVouchers ? "Enabled (Multi-line invoices summed)" : "Disabled"}
                </span>
              </div>
              <div className="flex justify-between py-1">
                <span className="text-content-muted">Look-back Matching (Case R16)</span>
                <span className="font-semibold text-status-ok">Active (Last 6 Months)</span>
              </div>
            </div>

            {/* Dry-run option (Case R40) */}
            <div className="p-4 rounded-xl border border-brand-100 bg-brand-50/50 flex items-center justify-between">
              <div>
                <span className="text-xs font-bold text-navy-900 block">
                  Dry-Run Reconciliation (Case R40)
                </span>
                <span className="text-[11px] text-content-muted">
                  Simulate matching passes without creating cases or sending follow-ups.
                </span>
              </div>
              <input
                type="checkbox"
                checked={dryRun}
                onChange={(e) => setDryRun(e.target.checked)}
                className="h-4 w-4 rounded border-surface-border text-brand-600 focus:ring-brand-600"
              />
            </div>
          </div>
        )}

        {/* Navigation Footer */}
        <div className="mt-8 pt-6 border-t border-surface-border flex items-center justify-between">
          <button
            type="button"
            onClick={handleBack}
            disabled={activeStep === 0 || loading}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md border border-surface-border text-content-muted hover:bg-surface-bg disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back
          </button>

          <button
            type="button"
            onClick={handleNext}
            disabled={loading || (activeStep === 0 && !selectedFile)}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" /> Processing...
              </>
            ) : activeStep === steps.length - 1 ? (
              <>
                <Play className="w-3.5 h-3.5" /> Run Reconciliation
              </>
            ) : (
              <>
                Next Step <ArrowRight className="w-3.5 h-3.5" />
              </>
            )}
          </button>
        </div>
      </div>
    </AppShell>
  );
}
