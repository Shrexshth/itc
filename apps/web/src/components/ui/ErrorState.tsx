import React from "react";
import { AlertCircle, RotateCcw } from "lucide-react";

interface ErrorStateProps {
  title?: string;
  message?: string;
  requestId?: string;
  onRetry?: () => void;
  className?: string;
}

export const ErrorState: React.FC<ErrorStateProps> = ({
  title = "Something went wrong",
  message = "An unexpected error occurred while loading this section. Please try again.",
  requestId,
  onRetry,
  className = "",
}) => {
  return (
    <div
      className={`rounded-xl border border-status-bad/20 bg-status-bad/5 p-6 flex flex-col items-center text-center ${className}`}
    >
      <div className="w-10 h-10 rounded-full bg-status-bad/10 text-status-bad flex items-center justify-center mb-3">
        <AlertCircle className="w-5 h-5" />
      </div>
      <h3 className="text-base font-bold text-navy-900">{title}</h3>
      <p className="text-xs text-content-muted mt-1 max-w-md">{message}</p>

      {requestId && (
        <span className="mt-2 text-[11px] font-mono text-content-muted/70 bg-surface-bg px-2 py-0.5 rounded border border-surface-border">
          Request ID: {requestId}
        </span>
      )}

      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-4 inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-surface-card border border-surface-border rounded-md text-xs font-medium text-navy-900 hover:bg-surface-bg transition-colors shadow-xs"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          Retry
        </button>
      )}
    </div>
  );
};
