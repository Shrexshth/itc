"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { FileDropzone } from "@/components/forms/FileDropzone";
import { Stepper } from "@/components/ui/Stepper";
import { Upload, ArrowRight, ArrowLeft, Download, CheckCircle2 } from "lucide-react";

export default function VendorImportWizardPage() {
  const router = useRouter();
  const [activeStep, setActiveStep] = useState(0);

  const steps = [
    { id: 0, label: "Select File", description: "Upload CSV/Excel" },
    { id: 1, label: "Validation & Deduplication", description: "GSTIN Checksum & PAN" },
    { id: 2, label: "Confirm & Commit", description: "Append to Master" },
  ];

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
        {activeStep === 0 && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Upload Vendor Directory File</h3>
            <p className="text-xs text-content-muted">
              File must contain columns: Vendor Name, GSTIN, Mobile/WhatsApp, Email, Preferred Language (en/hi/mr), Consent Source.
            </p>
            <FileDropzone onFileSelect={() => {}} />
          </div>
        )}

        {activeStep === 1 && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Validation & Duplicate Detection</h3>
            <div className="p-4 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs text-status-ok">
              <span className="font-bold block">40 Valid Vendors Detected</span>
              100% checksum valid GSTINs. Zero cross-PAN duplicates.
            </div>
          </div>
        )}

        {activeStep === 2 && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-navy-900">Commit to Vendor Master</h3>
            <p className="text-xs text-content-muted">
              40 vendor records and 58 verified contact endpoints will be created under your company workspace.
            </p>
          </div>
        )}

        <div className="mt-8 pt-6 border-t border-surface-border flex items-center justify-between">
          <button
            type="button"
            disabled={activeStep === 0}
            onClick={() => setActiveStep(activeStep - 1)}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md border border-surface-border text-content-muted hover:bg-surface-bg disabled:opacity-40"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back
          </button>

          <button
            type="button"
            onClick={() => {
              if (activeStep < steps.length - 1) setActiveStep(activeStep + 1);
              else router.push("/vendors");
            }}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-sm"
          >
            {activeStep === steps.length - 1 ? "Commit Vendors" : "Next Step"}
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </AppShell>
  );
}
