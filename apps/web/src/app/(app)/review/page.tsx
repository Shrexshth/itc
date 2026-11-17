"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { Money } from "@/components/ui/Money";
import {
  Check,
  X,
  Copy,
  Ban,
  RotateCcw,
  Sparkles,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

export default function ReviewQueuePage() {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [lastAction, setLastAction] = useState<string | null>(null);

  const samplePairs = [
    {
      id: "pair_01",
      vendorName: "Apex Packaging Industries",
      gstin: "27AAACA4433P1Z1",
      confidence: 0.88,
      reason: "Invoice number format variation: Books has 'AP/INV/044', GSTR-2B reports '44'. Taxable amounts match exactly.",
      books: {
        invoiceNo: "AP/INV/044",
        date: "10-11-2026",
        taxable: 450000.0,
        igst: 81000.0,
        cgst: 0.0,
        sgst: 0.0,
        total: 531000.0,
      },
      gstr2b: {
        invoiceNo: "44",
        date: "10-11-2026",
        taxable: 450000.0,
        igst: 81000.0,
        cgst: 0.0,
        sgst: 0.0,
        total: 531000.0,
      },
    },
    {
      id: "pair_02",
      vendorName: "Delta Industrial Supplies",
      gstin: "27AAACD8877L1Z3",
      confidence: 0.95,
      reason: "Tax Head Mismatch (R04): Same gross total (₹2,36,000), but Books posted under IGST while 2B reflects CGST+SGST.",
      books: {
        invoiceNo: "DIS-2026-11",
        date: "02-11-2026",
        taxable: 200000.0,
        igst: 36000.0,
        cgst: 0.0,
        sgst: 0.0,
        total: 236000.0,
      },
      gstr2b: {
        invoiceNo: "DIS-2026-11",
        date: "02-11-2026",
        taxable: 200000.0,
        igst: 0.0,
        cgst: 18000.0,
        sgst: 18000.0,
        total: 236000.0,
      },
    },
  ];

  const current = samplePairs[currentIndex] || samplePairs[0];

  const handleDecision = (decision: string) => {
    setLastAction(`Marked as ${decision} (Case R33 - Decision persists)`);
    if (currentIndex < samplePairs.length - 1) {
      setCurrentIndex(currentIndex + 1);
    }
  };

  return (
    <AppShell>
      <PageHeader
        title="Probable Matches & Review Queue"
        description="Verify side-by-side invoice pairs. Decisions persist across future uploads and re-runs (Case R33)."
        actions={
          lastAction && (
            <div className="flex items-center gap-2 text-xs bg-status-ok/10 text-status-ok border border-status-ok/20 px-3 py-1.5 rounded-md">
              <span>{lastAction}</span>
              <button
                onClick={() => setLastAction(null)}
                className="underline hover:text-navy-900 ml-1 inline-flex items-center gap-0.5"
              >
                <RotateCcw className="w-3 h-3" /> Undo
              </button>
            </div>
          )
        }
      />

      {/* Side-by-side Review Card */}
      <div className="rounded-xl bg-surface-card border border-surface-border shadow-sm overflow-hidden mb-6">
        {/* Header bar */}
        <div className="p-4 bg-surface-bg border-b border-surface-border flex items-center justify-between">
          <div>
            <span className="text-xs font-bold text-navy-900 block">{current.vendorName}</span>
            <span className="text-[11px] font-mono text-content-muted">GSTIN: {current.gstin}</span>
          </div>

          <div className="flex items-center gap-3">
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-brand-50 text-brand-700 border border-brand-100">
              <Sparkles className="w-3.5 h-3.5" />
              {(current.confidence * 100).toFixed(0)}% Match Confidence
            </span>
            <span className="text-xs text-content-muted font-medium">
              Pair {currentIndex + 1} of {samplePairs.length}
            </span>
          </div>
        </div>

        {/* AI Difference Analysis */}
        <div className="p-4 bg-brand-50/40 border-b border-brand-100 text-xs text-brand-700 flex items-start gap-2">
          <Sparkles className="w-4 h-4 text-brand-600 flex-shrink-0 mt-0.5" />
          <span>{current.reason}</span>
        </div>

        {/* Side-by-Side Comparison Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-surface-border">
          {/* Books Entry */}
          <div className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-navy-900 uppercase tracking-wider">
                Tally Purchase Register (Books)
              </span>
              <StatusPill status="idle" label="Your Books" size="sm" />
            </div>

            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Invoice Number</span>
                <span className="font-mono font-bold text-navy-900 bg-brand-50 px-2 py-0.5 rounded">
                  {current.books.invoiceNo}
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Invoice Date</span>
                <span className="tabular-nums font-medium">{current.books.date}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Taxable Value</span>
                <Money amount={current.books.taxable} />
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">IGST</span>
                <Money amount={current.books.igst} />
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">CGST + SGST</span>
                <Money amount={current.books.cgst + current.books.sgst} />
              </div>
              <div className="flex justify-between py-1.5 font-bold text-navy-900">
                <span>Total Amount</span>
                <Money amount={current.books.total} className="text-sm" />
              </div>
            </div>
          </div>

          {/* GSTR-2B Counterpart */}
          <div className="p-6 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-navy-900 uppercase tracking-wider">
                GSTR-2B Statement (Portal)
              </span>
              <StatusPill status="ok" label="Supplier Return" size="sm" />
            </div>

            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Invoice Number</span>
                <span className="font-mono font-bold text-navy-900 bg-brand-50 px-2 py-0.5 rounded">
                  {current.gstr2b.invoiceNo}
                </span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Invoice Date</span>
                <span className="tabular-nums font-medium">{current.gstr2b.date}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">Taxable Value</span>
                <Money amount={current.gstr2b.taxable} />
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">IGST</span>
                <Money amount={current.gstr2b.igst} />
              </div>
              <div className="flex justify-between py-1 border-b border-surface-border">
                <span className="text-content-muted">CGST + SGST</span>
                <Money amount={current.gstr2b.cgst + current.gstr2b.sgst} />
              </div>
              <div className="flex justify-between py-1.5 font-bold text-navy-900">
                <span>Total Amount</span>
                <Money amount={current.gstr2b.total} className="text-sm" />
              </div>
            </div>
          </div>
        </div>

        {/* Review Action Buttons */}
        <div className="p-4 bg-surface-bg border-t border-surface-border flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleDecision("match")}
              className="inline-flex items-center gap-1.5 px-4 py-2 bg-status-ok hover:bg-status-ok/90 text-white rounded-md text-xs font-bold shadow-xs transition-colors"
            >
              <Check className="w-4 h-4" /> Confirm Match (1)
            </button>
            <button
              onClick={() => handleDecision("not_match")}
              className="inline-flex items-center gap-1.5 px-4 py-2 bg-surface-card border border-surface-border text-navy-900 hover:bg-surface-bg rounded-md text-xs font-semibold shadow-xs transition-colors"
            >
              <X className="w-4 h-4 text-status-bad" /> Not a Match (2)
            </button>
            <button
              onClick={() => handleDecision("duplicate")}
              className="inline-flex items-center gap-1.5 px-3 py-2 bg-surface-card border border-surface-border text-content-muted hover:bg-surface-bg rounded-md text-xs font-medium transition-colors"
            >
              <Copy className="w-3.5 h-3.5" /> Duplicate (3)
            </button>
            <button
              onClick={() => handleDecision("cancelled")}
              className="inline-flex items-center gap-1.5 px-3 py-2 bg-surface-card border border-surface-border text-content-muted hover:bg-surface-bg rounded-md text-xs font-medium transition-colors"
            >
              <Ban className="w-3.5 h-3.5" /> Cancelled in Books (4)
            </button>
          </div>

          <div className="flex items-center gap-1.5 text-xs text-content-muted">
            <button
              disabled={currentIndex <= 0}
              onClick={() => setCurrentIndex(currentIndex - 1)}
              aria-label="Previous item"
              className="p-1 rounded border border-surface-border bg-surface-card text-content-muted hover:bg-surface-bg disabled:opacity-40"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button
              disabled={currentIndex >= samplePairs.length - 1}
              onClick={() => setCurrentIndex(currentIndex + 1)}
              aria-label="Next item"
              className="p-1 rounded border border-surface-border bg-surface-card text-content-muted hover:bg-surface-bg disabled:opacity-40"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
