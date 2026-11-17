"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Stepper } from "@/components/ui/Stepper";
import { CheckCircle2, AlertCircle, ArrowRight, ArrowLeft } from "lucide-react";

export default function OnboardingPage() {
  const router = useRouter();
  const [activeStep, setActiveStep] = useState(0);

  // Step 1: Company Profile
  const [legalName, setLegalName] = useState("Acme Retail India Pvt Ltd");
  const [gstin, setGstin] = useState("27AABCA1234Z1Z9");
  const [fyStartMonth, setFyStartMonth] = useState("4"); // April

  // Live GSTIN checksum check per Section 2
  const isGstinValid = (val: string): boolean => {
    if (val.length !== 15) return false;
    const chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    let sum = 0;
    for (let i = 0; i < 14; i++) {
      const v = chars.indexOf(val[i]);
      if (v === -1) return false;
      const factor = i % 2 === 0 ? 1 : 2;
      const p = v * factor;
      sum += Math.floor(p / 36) + (p % 36);
    }
    const check = chars[(36 - (sum % 36)) % 36];
    return check === val[14] && val[13] === "Z";
  };

  const steps = [
    { id: 0, label: "Company Profile", description: "GSTIN & Financial Year" },
    { id: 1, label: "Channels Checklist", description: "WhatsApp & Email" },
    { id: 2, label: "Invite Team", description: "Accounts & Purchase" },
    { id: 3, label: "Vendor Master", description: "Import initial list" },
  ];

  const handleNext = () => {
    if (activeStep < steps.length - 1) {
      setActiveStep(activeStep + 1);
    } else {
      router.push("/dashboard");
    }
  };

  const handleBack = () => {
    if (activeStep > 0) setActiveStep(activeStep - 1);
  };

  return (
    <div className="min-h-screen bg-surface-bg p-6 lg:p-12 flex flex-col items-center">
      <div className="w-full max-w-3xl">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-lg bg-navy-900 flex items-center justify-center font-bold text-white text-base">
              17
            </div>
            <div>
              <h1 className="text-xl font-bold text-navy-900">Workspace Onboarding</h1>
              <p className="text-xs text-content-muted">Set up your tenant in 4 quick steps</p>
            </div>
          </div>
          <Link
            href="/dashboard"
            className="text-xs text-brand-600 hover:text-brand-700 font-medium"
          >
            Skip to Dashboard
          </Link>
        </div>

        {/* Stepper */}
        <div className="rounded-xl bg-surface-card p-6 border border-surface-border shadow-sm mb-6">
          <Stepper steps={steps} activeStep={activeStep} onStepClick={setActiveStep} />
        </div>

        {/* Step Content */}
        <div className="rounded-xl bg-surface-card p-8 border border-surface-border shadow-sm">
          {activeStep === 0 && (
            <div className="space-y-4">
              <h2 className="text-base font-bold text-navy-900">Step 1: Company Profile</h2>
              <p className="text-xs text-content-muted">
                Enter your registered corporate details. GSTIN format and checksum are validated live.
              </p>

              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                  Legal Business Name
                </label>
                <input
                  type="text"
                  value={legalName}
                  onChange={(e) => setLegalName(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                  15-Digit GSTIN
                </label>
                <input
                  type="text"
                  maxLength={15}
                  value={gstin}
                  onChange={(e) => setGstin(e.target.value.toUpperCase())}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none font-mono uppercase"
                />
                <div className="mt-1 flex items-center gap-1.5 text-[11px]">
                  {isGstinValid(gstin) ? (
                    <span className="text-status-ok flex items-center gap-1">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Valid GSTIN checksum (Section 2)
                    </span>
                  ) : (
                    <span className="text-status-warn flex items-center gap-1">
                      <AlertCircle className="w-3.5 h-3.5" /> Invalid or incomplete GSTIN
                    </span>
                  )}
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                  Financial Year Start Month
                </label>
                <select
                  value={fyStartMonth}
                  onChange={(e) => setFyStartMonth(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
                >
                  <option value="4">April (Standard Indian Financial Year: April - March)</option>
                  <option value="1">January (Calendar Year)</option>
                </select>
              </div>
            </div>
          )}

          {activeStep === 1 && (
            <div className="space-y-4">
              <h2 className="text-base font-bold text-navy-900">Step 2: Communication Channels</h2>
              <p className="text-xs text-content-muted">
                Configure your approved sending identities for automated follow-up.
              </p>

              <div className="space-y-3">
                <div className="p-4 rounded-lg border border-surface-border bg-surface-bg flex items-center justify-between">
                  <div>
                    <h3 className="text-xs font-bold text-navy-900">WhatsApp Business API</h3>
                    <p className="text-[11px] text-content-muted">
                      Shared 7teen Sender Number or Custom BSP Cloud API
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-status-ok/10 text-status-ok">
                    Ready (Mock)
                  </span>
                </div>

                <div className="p-4 rounded-lg border border-surface-border bg-surface-bg flex items-center justify-between">
                  <div>
                    <h3 className="text-xs font-bold text-navy-900">Corporate Email Domain</h3>
                    <p className="text-[11px] text-content-muted">
                      SPF, DKIM, and DMARC verified sender domain
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-status-ok/10 text-status-ok">
                    Ready (Resend)
                  </span>
                </div>
              </div>
            </div>
          )}

          {activeStep === 2 && (
            <div className="space-y-4">
              <h2 className="text-base font-bold text-navy-900">Step 3: Invite Team Members</h2>
              <p className="text-xs text-content-muted">
                Add your accounts and purchase colleagues with role-based permissions.
              </p>

              <div className="p-4 rounded-lg border border-dashed border-surface-border text-center">
                <p className="text-xs text-content-muted">
                  You can invite team members now or later from Settings &gt; Team.
                </p>
              </div>
            </div>
          )}

          {activeStep === 3 && (
            <div className="space-y-4">
              <h2 className="text-base font-bold text-navy-900">Step 4: Initial Vendor Master</h2>
              <p className="text-xs text-content-muted">
                Import your initial supplier directory from Excel/CSV or let it auto-populate from your first purchase register upload.
              </p>

              <div className="p-6 rounded-lg bg-brand-50/50 border border-brand-100 text-center">
                <p className="text-xs font-semibold text-brand-700">
                  Ready to start reconciliation!
                </p>
                <p className="text-[11px] text-content-muted mt-1">
                  You can upload your GSTR-2B and Tally register directly from the dashboard.
                </p>
              </div>
            </div>
          )}

          {/* Navigation Buttons */}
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
              {activeStep === steps.length - 1 ? "Complete Onboarding" : "Next Step"}
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
