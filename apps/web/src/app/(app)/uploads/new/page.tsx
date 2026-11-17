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
  FileCheck2,
  AlertTriangle,
  Download,
  Play,
  RotateCcw,
} from "lucide-react";

export default function NewUploadWizardPage() {
  const router = useRouter();
  const [activeStep, setActiveStep] = useState(0);

  // Step 1: Upload Details
  const [kind, setKind] = useState<"books" | "gstr2b">("books");
  const [period, setPeriod] = useState("2026-11-01");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  // Step 2: Mapping
  const [mapping, setMapping] = useState<Record<string, string>>({
    gstin: "Supplier GSTIN",
    invoice_no: "Invoice No",
    date: "Invoice Date",
    taxable: "Taxable Value",
    total: "Total Amount",
  });

  // Step 4: Dry-run flag (R40)
  const [dryRun, setDryRun] = useState(false);

  const steps = [
    { id: 0, label: "Choose & Upload", description: "Format & Period" },
    { id: 1, label: "Column Mapping", description: "Auto-guess & Presets" },
    { id: 2, label: "Validation Preview", description: "Row checks & Errors" },
    { id: 3, label: "Confirm & Run", description: "Launch Reconciliation" },
  ];

  const targetFields: TargetField[] = [
    { key: "gstin", label: "Supplier GSTIN", required: true, sampleDescription: "15-digit alphanumeric GST identification" },
    { key: "invoice_no", label: "Invoice Number", required: true, sampleDescription: "Supplier invoice number (normalized)" },
    { key: "date", label: "Invoice Date", required: true, sampleDescription: "Date of invoice (day-first: dd/mm/yyyy)" },
    { key: "taxable", label: "Taxable Value", required: true, sampleDescription: "Base purchase amount before GST" },
    { key: "total", label: "Total Amount", required: true, sampleDescription: "Gross invoice total including all taxes" },
    { key: "igst", label: "Integrated Tax (IGST)", required: false, sampleDescription: "Inter-state GST amount" },
    { key: "cgst", label: "Central Tax (CGST)", required: false, sampleDescription: "Intra-state central GST amount" },
    { key: "sgst", label: "State Tax (SGST)", required: false, sampleDescription: "Intra-state state GST amount" },
  ];

  const detectedHeaders = [
    "Supplier GSTIN",
    "Party Name",
    "Invoice No",
    "Invoice Date",
    "Voucher Type",
    "Taxable Value",
    "IGST Amount",
    "CGST Amount",
    "SGST Amount",
    "Total Amount",
  ];

  const previewRows = [
    { gstin: "27AAACW5544K1Z8", party: "Western Steel Corp", invoice: "WS/24-25/1042", date: "04-11-2026", taxable: 1500000, total: 1770000, status: "valid" },
    { gstin: "27AAACB1234F1Z5", party: "Bharat Electronics Ltd", invoice: "BES-9821", date: "08-11-2026", taxable: 800000, total: 944000, status: "valid" },
    { gstin: "27AABCS9876C1Z2", party: "Shree Ganesh Logistics", invoice: "SGL/2026/89", date: "10-11-2026", taxable: 500000, total: 590000, status: "valid" },
    { gstin: "INVALID_GSTIN", party: "Local Hardware Store", invoice: "LHS-101", date: "12-11-2026", taxable: 25000, total: 29500, status: "error", error: "Missing/invalid GSTIN (U11)" },
  ];

  const handleNext = () => {
    if (activeStep < steps.length - 1) {
      setActiveStep(activeStep + 1);
    } else {
      router.push("/reconciliation/run_01");
    }
  };

  const handleBack = () => {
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

      {/* Stepper Card */}
      <div className="rounded-xl bg-surface-card p-6 border border-surface-border shadow-sm mb-6">
        <Stepper steps={steps} activeStep={activeStep} onStepClick={setActiveStep} />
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
                </select>
                <span className="text-[11px] text-content-muted mt-1 block">
                  Dates falling outside selected period are detected (Case U03).
                </span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-navy-900 mb-2">
                Drop Excel, CSV, or Portal JSON File
              </label>
              <FileDropzone onFileSelect={(file) => setSelectedFile(file)} />
            </div>
          </div>
        )}

        {/* Step 1: Mapping */}
        {activeStep === 1 && (
          <div className="space-y-6">
            <div>
              <h3 className="text-sm font-bold text-navy-900">Map Columns to Schema</h3>
              <p className="text-xs text-content-muted mt-0.5">
                Verify detected headers against 7teen core reconciliation targets.
              </p>
            </div>

            <ColumnMapper
              targets={targetFields}
              detectedHeaders={detectedHeaders}
              mapping={mapping}
              onMappingChange={(targetKey, headerName) =>
                setMapping((prev) => ({ ...prev, [targetKey]: headerName }))
              }
            />
          </div>
        )}

        {/* Step 2: Validation Preview */}
        {activeStep === 2 && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-navy-900">Validation Summary & Preview</h3>
                <p className="text-xs text-content-muted mt-0.5">
                  Parsed first 4 rows out of 2,450 rows. 1 error flagged.
                </p>
              </div>

              <button
                type="button"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border text-navy-900 bg-surface-card hover:bg-surface-bg shadow-xs"
              >
                <Download className="w-3.5 h-3.5" /> Download Errors (.xlsx)
              </button>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="p-3 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs">
                <span className="font-bold text-status-ok block">2,449 Rows Valid</span>
                <span className="text-[11px] text-content-muted">Ready for matching</span>
              </div>
              <div className="p-3 rounded-lg bg-status-warn/10 border border-status-warn/20 text-xs">
                <span className="font-bold text-status-warn block">1 Missing GSTIN</span>
                <span className="text-[11px] text-content-muted">Routed to quarantine (U11)</span>
              </div>
              <div className="p-3 rounded-lg bg-brand-50 border border-brand-100 text-xs">
                <span className="font-bold text-brand-700 block">Day-First Parsed</span>
                <span className="text-[11px] text-content-muted">dd/mm/yyyy verified (U05)</span>
              </div>
            </div>

            {/* Table preview */}
            <div className="rounded-lg border border-surface-border overflow-hidden">
              <table className="w-full text-xs text-left">
                <thead className="bg-surface-bg text-content-muted border-b border-surface-border">
                  <tr>
                    <th className="p-2.5">GSTIN</th>
                    <th className="p-2.5">Party</th>
                    <th className="p-2.5">Invoice No</th>
                    <th className="p-2.5">Date</th>
                    <th className="p-2.5">Taxable</th>
                    <th className="p-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-surface-border">
                  {previewRows.map((row, idx) => (
                    <tr key={idx} className={row.status === "error" ? "bg-status-bad/5" : ""}>
                      <td className="p-2.5 font-mono">{row.gstin}</td>
                      <td className="p-2.5">{row.party}</td>
                      <td className="p-2.5 font-mono">{row.invoice}</td>
                      <td className="p-2.5 tabular-nums">{row.date}</td>
                      <td className="p-2.5 tabular-nums">
                        <Money amount={row.taxable} />
                      </td>
                      <td className="p-2.5">
                        <StatusPill
                          status={row.status === "valid" ? "ok" : "bad"}
                          label={row.status === "valid" ? "Passed" : "Flagged"}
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
                <span className="font-semibold text-navy-900">November 2026</span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">File Rows</span>
                <span className="font-semibold text-navy-900 tabular-nums">2,450 rows</span>
              </div>
              <div className="flex justify-between py-1">
                <span className="text-content-muted">Look-back Matching (R16)</span>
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
            disabled={activeStep === 0}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md border border-surface-border text-content-muted hover:bg-surface-bg disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back
          </button>

          <button
            type="button"
            onClick={handleNext}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-sm"
          >
            {activeStep === steps.length - 1 ? (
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
