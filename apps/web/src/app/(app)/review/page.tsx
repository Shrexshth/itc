"use client";

import React, { useCallback, useEffect, useState } from "react";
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
  ChevronLeft,
  ChevronRight,
  Loader2,
  CheckCircle2,
} from "lucide-react";
import { authService } from "@/lib/auth";

interface InvoiceSnap {
  id: string;
  gstin: string;
  pan: string;
  inv_no_raw: string;
  inv_no_norm: string;
  inv_date: string;
  taxable: string;
  igst: string;
  cgst: string;
  sgst: string;
  cess: string;
  total: string;
}

interface ReviewPair {
  id: string;
  run_id: string;
  category: string;
  reasons: string[];
  score: string | null;
  review_status: string;
  vendor_name: string | null;
  books_invoice: InvoiceSnap | null;
  gstr2b_invoice: InvoiceSnap | null;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function ReviewQueuePage() {
  const [pairs, setPairs] = useState<ReviewPair[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [lastDecisionResultId, setLastDecisionResultId] = useState<string | null>(null);
  const [lastAction, setLastAction] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadQueue = useCallback(async () => {
    setLoading(true);
    try {
      const headers = authService.getAuthHeaders();
      const res = await fetch(`${API_BASE_URL}/api/v1/recon/review`, { headers });
      if (res.ok) {
        const data: ReviewPair[] = await res.json();
        setPairs(data);
        setCurrentIndex(0);
      }
    } catch (err) {
      console.error("Failed to fetch review queue:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadQueue();
  }, [loadQueue]);

  const current = pairs[currentIndex];

  const handleDecision = useCallback(
    async (decision: "match" | "not_match" | "duplicate" | "cancelled") => {
      if (!current || submitting) return;
      setSubmitting(true);
      setErrorMsg(null);
      try {
        const headers = authService.getAuthHeaders();
        const res = await fetch(`${API_BASE_URL}/api/v1/recon/results/${current.id}/decision`, {
          method: "POST",
          headers: { ...headers, "Content-Type": "application/json" },
          body: JSON.stringify({ decision }),
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({ detail: "Decision failed" }));
          throw new Error(err.detail || "Decision failed");
        }
        setLastDecisionResultId(current.id);
        setLastAction(`Marked as ${decision} (Case R33 - Persisted & Audited)`);
        setPairs((prev) => prev.filter((p) => p.id !== current.id));
        setCurrentIndex((idx) => Math.max(0, Math.min(idx, pairs.length - 2)));
      } catch (err: any) {
        setErrorMsg(err.message || "Failed to save decision");
      } finally {
        setSubmitting(false);
      }
    },
    [current, submitting, pairs.length]
  );

  const handleUndo = useCallback(async () => {
    if (!lastDecisionResultId || submitting) return;
    setSubmitting(true);
    try {
      const headers = authService.getAuthHeaders();
      const res = await fetch(
        `${API_BASE_URL}/api/v1/recon/results/${lastDecisionResultId}/undo`,
        { method: "POST", headers }
      );
      if (res.ok) {
        setLastAction(null);
        setLastDecisionResultId(null);
        await loadQueue();
      }
    } finally {
      setSubmitting(false);
    }
  }, [lastDecisionResultId, submitting, loadQueue]);

  // Keyboard shortcuts: C=Confirm, N=Not a match, D=Duplicate, X=Cancelled, Z=Undo, Arrows
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      const key = e.key.toLowerCase();
      if (key === "c") handleDecision("match");
      else if (key === "n") handleDecision("not_match");
      else if (key === "d") handleDecision("duplicate");
      else if (key === "x") handleDecision("cancelled");
      else if (key === "z") handleUndo();
      else if (e.key === "ArrowLeft") setCurrentIndex((i) => Math.max(0, i - 1));
      else if (e.key === "ArrowRight") setCurrentIndex((i) => Math.min(pairs.length - 1, i + 1));
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [handleDecision, handleUndo, pairs.length]);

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
                type="button"
                onClick={handleUndo}
                className="underline hover:text-navy-900 ml-1 inline-flex items-center gap-0.5"
              >
                <RotateCcw className="w-3 h-3" /> Undo (Z)
              </button>
            </div>
          )
        }
      />

      {errorMsg && (
        <div className="mb-4 p-3 rounded-lg bg-status-bad/10 border border-status-bad/30 text-status-bad text-xs">
          {errorMsg}
        </div>
      )}

      {loading ? (
        <div className="py-16 flex items-center justify-center text-xs text-content-muted gap-2">
          <Loader2 className="w-4 h-4 animate-spin" /> Loading review queue...
        </div>
      ) : !current ? (
        <div className="rounded-xl bg-surface-card border border-surface-border p-12 text-center">
          <CheckCircle2 className="w-10 h-10 text-status-ok mx-auto mb-3" />
          <h3 className="text-sm font-bold text-navy-900">Review Queue Empty</h3>
          <p className="text-xs text-content-muted mt-1">
            All probable and mismatch pairs have been reviewed.
          </p>
          <Link
            href="/reconciliation/latest"
            className="mt-4 inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700"
          >
            View Reconciliation Results
          </Link>
        </div>
      ) : (
        <>
          {/* Progress Bar */}
          <div className="flex items-center justify-between mb-4 text-xs text-content-muted">
            <span>
              Reviewing pair{" "}
              <strong className="text-navy-900">
                {currentIndex + 1} of {pairs.length}
              </strong>
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={currentIndex === 0}
                onClick={() => setCurrentIndex(currentIndex - 1)}
                className="p-1.5 rounded border border-surface-border bg-surface-card hover:bg-surface-bg disabled:opacity-40"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                type="button"
                disabled={currentIndex >= pairs.length - 1}
                onClick={() => setCurrentIndex(currentIndex + 1)}
                className="p-1.5 rounded border border-surface-border bg-surface-card hover:bg-surface-bg disabled:opacity-40"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Main Comparison Card */}
          <div className="rounded-xl bg-surface-card border border-surface-border shadow-sm overflow-hidden">
            <div className="p-4 lg:p-6 bg-surface-bg border-b border-surface-border flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-sm font-bold text-navy-900">
                    {current.vendor_name || current.books_invoice?.gstin || current.gstr2b_invoice?.gstin}
                  </h2>
                  <span className="font-mono text-xs text-content-muted">
                    {current.books_invoice?.gstin || current.gstr2b_invoice?.gstin}
                  </span>
                </div>
                <p className="text-xs text-content-muted mt-1 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-brand-600" />
                  <span>
                    Category: <strong>{current.category}</strong> &bull; Reasons:{" "}
                    {current.reasons.join(", ") || "none"}
                  </span>
                </p>
              </div>
              <StatusPill
                status={current.score && Number(current.score) >= 0.9 ? "ok" : "warn"}
                label={`Score: ${current.score ? (Number(current.score) * 100).toFixed(0) : 0}%`}
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-surface-border">
              {/* Left: Books */}
              <div className="p-5 lg:p-6">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-xs font-bold uppercase tracking-wider text-navy-900">
                    Your Purchase Books
                  </span>
                  <span className="text-[11px] font-mono bg-surface-bg px-2 py-0.5 rounded text-content-muted">
                    Tally / Ledger
                  </span>
                </div>
                {current.books_invoice ? (
                  <div className="space-y-3 text-xs">
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Invoice Number</span>
                      <span
                        className={`font-mono font-bold ${
                          current.books_invoice.inv_no_raw !== current.gstr2b_invoice?.inv_no_raw
                            ? "text-status-warn bg-status-warn/10 px-1.5 rounded"
                            : "text-navy-900"
                        }`}
                      >
                        {current.books_invoice.inv_no_raw}
                      </span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Invoice Date</span>
                      <span className="tabular-nums font-medium">{current.books_invoice.inv_date}</span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Taxable Value</span>
                      <Money amount={Number(current.books_invoice.taxable)} className="font-semibold" />
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">IGST / CGST / SGST</span>
                      <span className="tabular-nums">
                        <Money amount={Number(current.books_invoice.igst)} /> /{" "}
                        <Money amount={Number(current.books_invoice.cgst)} /> /{" "}
                        <Money amount={Number(current.books_invoice.sgst)} />
                      </span>
                    </div>
                    <div className="flex justify-between py-1.5 font-bold text-navy-900">
                      <span>Gross Total</span>
                      <Money amount={Number(current.books_invoice.total)} />
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-content-muted">No Books invoice linked.</p>
                )}
              </div>

              {/* Right: GSTR-2B */}
              <div className="p-5 lg:p-6 bg-surface-bg/30">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-xs font-bold uppercase tracking-wider text-brand-700">
                    GSTR-2B Portal Statement
                  </span>
                  <span className="text-[11px] font-mono bg-brand-50 px-2 py-0.5 rounded text-brand-700">
                    GSTN Auto-Drafted
                  </span>
                </div>
                {current.gstr2b_invoice ? (
                  <div className="space-y-3 text-xs">
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Invoice Number</span>
                      <span
                        className={`font-mono font-bold ${
                          current.books_invoice?.inv_no_raw !== current.gstr2b_invoice.inv_no_raw
                            ? "text-status-warn bg-status-warn/10 px-1.5 rounded"
                            : "text-navy-900"
                        }`}
                      >
                        {current.gstr2b_invoice.inv_no_raw}
                      </span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Invoice Date</span>
                      <span className="tabular-nums font-medium">{current.gstr2b_invoice.inv_date}</span>
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">Taxable Value</span>
                      <Money amount={Number(current.gstr2b_invoice.taxable)} className="font-semibold" />
                    </div>
                    <div className="flex justify-between py-1.5 border-b border-surface-border">
                      <span className="text-content-muted">IGST / CGST / SGST</span>
                      <span className="tabular-nums">
                        <Money amount={Number(current.gstr2b_invoice.igst)} /> /{" "}
                        <Money amount={Number(current.gstr2b_invoice.cgst)} /> /{" "}
                        <Money amount={Number(current.gstr2b_invoice.sgst)} />
                      </span>
                    </div>
                    <div className="flex justify-between py-1.5 font-bold text-navy-900">
                      <span>Gross Total</span>
                      <Money amount={Number(current.gstr2b_invoice.total)} />
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-content-muted">No GSTR-2B invoice linked.</p>
                )}
              </div>
            </div>

            {/* Action Bar */}
            <div className="p-4 lg:p-6 bg-surface-bg border-t border-surface-border flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDecision("match")}
                  className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-status-ok text-white hover:bg-status-ok/90 shadow-sm disabled:opacity-50"
                >
                  <Check className="w-3.5 h-3.5" /> Confirm Match (C)
                </button>
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDecision("not_match")}
                  className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold rounded-md bg-status-bad text-white hover:bg-status-bad/90 shadow-sm disabled:opacity-50"
                >
                  <X className="w-3.5 h-3.5" /> Not a Match (N)
                </button>
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDecision("duplicate")}
                  className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg disabled:opacity-50"
                >
                  <Copy className="w-3.5 h-3.5" /> Duplicate (D)
                </button>
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDecision("cancelled")}
                  className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg disabled:opacity-50"
                >
                  <Ban className="w-3.5 h-3.5" /> Cancelled (X)
                </button>
              </div>
              <span className="text-[11px] text-content-muted">
                Shortcuts: C, N, D, X, Z (Undo), &larr; / &rarr;
              </span>
            </div>
          </div>
        </>
      )}
    </AppShell>
  );
}
