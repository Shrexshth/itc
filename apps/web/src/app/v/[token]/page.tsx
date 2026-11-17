"use client";

import React, { useState } from "react";
import { Money } from "@/components/ui/Money";
import {
  Calendar,
  CheckCircle2,
  FileCheck2,
  Upload,
  AlertCircle,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";

export default function VendorPublicPortalPage({ params }: { params: { token: string } }) {
  const [language, setLanguage] = useState<"en" | "hi" | "mr">("en");
  const [actionTab, setActionTab] = useState<"promise" | "filed">("promise");
  const [promisedDate, setPromisedDate] = useState("");
  const [arn, setArn] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [submittedType, setSubmittedType] = useState<"promise" | "filed">("promise");

  const invoices = [
    { invoiceNo: "SGL/2026/89", date: "04-11-2026", taxable: 500000, tax: 90000, total: 590000 },
    { invoiceNo: "SGL/2026/92", date: "08-11-2026", taxable: 800000, tax: 144000, total: 944000 },
    { invoiceNo: "SGL/2026/97", date: "12-11-2026", taxable: 480000, tax: 86000, total: 566000 },
  ];

  const totalTax = invoices.reduce((sum, inv) => sum + inv.tax, 0);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSubmittedType(actionTab);
    setSubmitted(true);
  };

  const todayStr = new Date().toISOString().split("T")[0];

  return (
    <div className="min-h-screen bg-surface-bg flex flex-col items-center p-4 md:p-6 lg:p-10">
      <div className="w-full max-w-xl space-y-6">
        {/* Top Header & Language Switcher per Section 9.5 */}
        <div className="rounded-2xl bg-surface-card border border-surface-border p-6 shadow-sm flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-navy-900 flex items-center justify-center font-bold text-white text-lg">
              17
            </div>
            <div>
              <span className="text-[11px] font-semibold text-content-muted block uppercase">
                GST ITC Reconciliation Desk
              </span>
              <h1 className="text-base font-bold text-navy-900">Acme Retail India Pvt Ltd</h1>
            </div>
          </div>

          {/* 3-Language Switcher */}
          <div className="flex rounded-lg border border-surface-border p-0.5 bg-surface-bg text-xs font-semibold">
            <button
              type="button"
              onClick={() => setLanguage("en")}
              className={`px-2.5 py-1 rounded-md transition-colors ${
                language === "en" ? "bg-brand-600 text-white" : "text-content-muted"
              }`}
            >
              EN
            </button>
            <button
              type="button"
              onClick={() => setLanguage("hi")}
              className={`px-2.5 py-1 rounded-md transition-colors ${
                language === "hi" ? "bg-brand-600 text-white" : "text-content-muted"
              }`}
            >
              हिन्दी
            </button>
            <button
              type="button"
              onClick={() => setLanguage("mr")}
              className={`px-2.5 py-1 rounded-md transition-colors ${
                language === "mr" ? "bg-brand-600 text-white" : "text-content-muted"
              }`}
            >
              मराठी
            </button>
          </div>
        </div>

        {submitted ? (
          /* Confirmation Screen */
          <div className="rounded-2xl bg-surface-card border border-surface-border p-8 shadow-sm text-center space-y-4">
            <div className="w-12 h-12 rounded-full bg-status-ok/10 text-status-ok flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-6 h-6" />
            </div>

            <h2 className="text-xl font-bold text-navy-900">
              {submittedType === "promise"
                ? "Filing Commitment Confirmed"
                : "Filing Acknowledgement Received"}
            </h2>

            <p className="text-xs text-content-muted leading-relaxed max-w-md mx-auto">
              {submittedType === "promise"
                ? `Thank you. We have recorded your commitment to file by ${promisedDate}. Our accounts team will verify once GSTR-2B updates.`
                : `Thank you for sharing your filing acknowledgement (ARN: ${arn || "Proof Uploaded"}). Our team will verify and resolve your open case.`}
            </p>

            <div className="pt-4 border-t border-surface-border text-xs text-content-muted">
              <span>Need to change your response? </span>
              <button
                onClick={() => setSubmitted(false)}
                className="text-brand-600 hover:underline font-semibold"
              >
                Update Response
              </button>
            </div>
          </div>
        ) : (
          <>
            {/* Invoice Summary Card */}
            <div className="rounded-2xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4">
              <div>
                <span className="text-xs font-semibold text-content-muted block">
                  Dear Supplier: <strong className="text-navy-900">Shree Ganesh Logistics Solutions</strong>
                </span>
                <p className="text-xs text-content-muted mt-1 leading-relaxed">
                  The following 3 invoice(s) dated for return period <strong>Nov 2026</strong> are currently not visible in our GSTR-2B.
                </p>
              </div>

              {/* Table of invoices */}
              <div className="rounded-xl border border-surface-border overflow-hidden">
                <table className="w-full text-xs text-left">
                  <thead className="bg-surface-bg text-content-muted border-b border-surface-border font-semibold">
                    <tr>
                      <th className="p-3">Invoice No</th>
                      <th className="p-3">Date</th>
                      <th className="p-3 text-right">Tax (ITC)</th>
                      <th className="p-3 text-right">Total Amount</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-surface-border">
                    {invoices.map((inv) => (
                      <tr key={inv.invoiceNo}>
                        <td className="p-3 font-mono font-semibold text-navy-900">{inv.invoiceNo}</td>
                        <td className="p-3 tabular-nums">{inv.date}</td>
                        <td className="p-3 text-right tabular-nums font-bold text-navy-900">
                          <Money amount={inv.tax} />
                        </td>
                        <td className="p-3 text-right tabular-nums">
                          <Money amount={inv.total} />
                        </td>
                      </tr>
                    ))}
                    <tr className="bg-brand-50/50 font-bold text-navy-900">
                      <td colSpan={2} className="p-3">Total Pending Tax Credit:</td>
                      <td className="p-3 text-right text-status-bad">
                        <Money amount={totalTax} />
                      </td>
                      <td className="p-3 text-right">
                        <Money amount={invoices.reduce((s, i) => s + i.total, 0)} />
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Action Form: Promise or Already Filed (Section 9.5) */}
            <div className="rounded-2xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-5">
              <div className="grid grid-cols-2 gap-3">
                <button
                  type="button"
                  onClick={() => setActionTab("promise")}
                  className={`p-3 rounded-xl border text-center font-bold text-xs transition-all ${
                    actionTab === "promise"
                      ? "bg-brand-50 border-brand-600 text-brand-700 shadow-xs ring-1 ring-brand-600"
                      : "bg-surface-card border-surface-border text-content-muted hover:bg-surface-bg"
                  }`}
                >
                  <Calendar className="w-4 h-4 mx-auto mb-1 text-brand-600" />
                  I will file by (Date)
                </button>
                <button
                  type="button"
                  onClick={() => setActionTab("filed")}
                  className={`p-3 rounded-xl border text-center font-bold text-xs transition-all ${
                    actionTab === "filed"
                      ? "bg-brand-50 border-brand-600 text-brand-700 shadow-xs ring-1 ring-brand-600"
                      : "bg-surface-card border-surface-border text-content-muted hover:bg-surface-bg"
                  }`}
                >
                  <FileCheck2 className="w-4 h-4 mx-auto mb-1 text-brand-600" />
                  Already filed in GSTR-1
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-4 pt-2">
                {actionTab === "promise" ? (
                  <div>
                    <label htmlFor="ptp-date" className="block text-xs font-semibold text-navy-900 mb-1.5">
                      Select date by which you will file these invoices in your GSTR-1:
                    </label>
                    <input
                      id="ptp-date"
                      aria-label="Promised filing date"
                      type="date"
                      required
                      min={todayStr}
                      value={promisedDate}
                      onChange={(e) => setPromisedDate(e.target.value)}
                      className="w-full px-3.5 py-2.5 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none"
                    />
                    <span className="text-[11px] text-content-muted mt-1 block">
                      Max 60 days. Our system will pause reminders until this date.
                    </span>
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div>
                      <label htmlFor="arn-input" className="block text-xs font-semibold text-navy-900 mb-1.5">
                        GSTR-1 ARN (Acknowledgement Reference Number)
                      </label>
                      <input
                        id="arn-input"
                        aria-label="GSTR-1 ARN"
                        type="text"
                        value={arn}
                        onChange={(e) => setArn(e.target.value)}
                        placeholder="e.g. AA2711261234567"
                        className="w-full px-3.5 py-2.5 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-brand-600 outline-none font-mono"
                      />
                    </div>
                    <div>
                      <label htmlFor="file-upload" className="block text-xs font-semibold text-navy-900 mb-1.5">
                        Upload Screenshot or Filing PDF (Optional)
                      </label>
                      <input
                        id="file-upload"
                        aria-label="Upload Screenshot or Filing PDF"
                        type="file"
                        accept=".pdf,.png,.jpg,.jpeg"
                        className="w-full text-xs text-content-muted file:mr-3 file:py-1.5 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-brand-50 file:text-brand-700"
                      />
                    </div>
                  </div>
                )}

                <button
                  type="submit"
                  className="w-full py-3 px-4 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-bold shadow-md shadow-brand-600/20 transition-all flex items-center justify-center gap-2"
                >
                  Confirm & Submit Response
                  <ArrowRight className="w-4 h-4" />
                </button>
              </form>
            </div>

            {/* Privacy & Opt-Out footer */}
            <div className="text-center space-y-1.5 text-[11px] text-content-muted">
              <div className="flex items-center justify-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-status-ok" />
                <span>Verified 7teen Security Link (Token single-session verified)</span>
              </div>
              <p>
                To stop receiving WhatsApp and email reminders:{" "}
                <button className="underline hover:text-navy-900">Opt-out here (Case F03)</button>
              </p>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
