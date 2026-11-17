"use client";

import React, { useEffect } from "react";
import { AlertCircle, RotateCcw } from "lucide-react";

export default function GlobalErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Application error boundary triggered:", error);
  }, [error]);

  return (
    <div className="flex min-h-screen items-center justify-center p-6 bg-surface-bg">
      <div className="w-full max-w-md rounded-2xl bg-surface-card p-8 shadow-sm border border-surface-border text-center">
        <div className="w-12 h-12 rounded-full bg-status-bad/10 text-status-bad flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-6 h-6" />
        </div>
        <h1 className="text-xl font-bold text-navy-900">500: Server Error</h1>
        <p className="text-xs text-content-muted mt-2 leading-relaxed">
          An unexpected server error occurred while processing this request. Our engineering team has been notified.
        </p>
        {error.digest && (
          <p className="mt-2 text-[11px] font-mono text-content-muted bg-surface-bg py-1 px-2 rounded border border-surface-border">
            Request Digest: {error.digest}
          </p>
        )}
        <div className="mt-6">
          <button
            onClick={() => reset()}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Try Again
          </button>
        </div>
      </div>
    </div>
  );
}
