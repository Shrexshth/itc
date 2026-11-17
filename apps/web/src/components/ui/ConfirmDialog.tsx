"use client";

import React, { useState } from "react";
import { AlertTriangle } from "lucide-react";

interface ConfirmDialogProps {
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmWord?: string; // Required exact text match for irreversible actions
  confirmButtonText?: string;
  isDestructive?: boolean;
}

export const ConfirmDialog: React.FC<ConfirmDialogProps> = ({
  open,
  onClose,
  onConfirm,
  title,
  message,
  confirmWord,
  confirmButtonText = "Confirm",
  isDestructive = false,
}) => {
  const [typedInput, setTypedInput] = useState("");

  if (!open) return null;

  const canConfirm = !confirmWord || typedInput.trim() === confirmWord.trim();

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-navy-900/60 backdrop-blur-sm p-4">
      <div className="w-full max-w-md rounded-xl bg-surface-card p-6 shadow-2xl border border-surface-border">
        <div className="flex items-start gap-4">
          <div
            className={`p-2 rounded-lg flex-shrink-0 ${
              isDestructive
                ? "bg-status-bad/10 text-status-bad"
                : "bg-brand-50 text-brand-600"
            }`}
          >
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div className="flex-1">
            <h3 className="text-base font-bold text-navy-900">{title}</h3>
            <p className="text-xs text-content-muted mt-1 leading-relaxed">{message}</p>

            {confirmWord && (
              <div className="mt-4">
                <label className="block text-xs font-medium text-content-text mb-1">
                  Type <span className="font-mono font-bold">{confirmWord}</span> to confirm:
                </label>
                <input
                  type="text"
                  value={typedInput}
                  onChange={(e) => setTypedInput(e.target.value)}
                  placeholder={confirmWord}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-md bg-surface-bg focus:border-brand-600 outline-none"
                />
              </div>
            )}

            <div className="mt-6 flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={onClose}
                className="px-3.5 py-1.5 text-xs font-medium rounded-md border border-surface-border text-content-muted hover:bg-surface-bg hover:text-navy-900 transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={!canConfirm}
                onClick={() => {
                  onConfirm();
                  onClose();
                }}
                className={`px-3.5 py-1.5 text-xs font-medium rounded-md text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed ${
                  isDestructive
                    ? "bg-status-bad hover:bg-status-bad/90"
                    : "bg-brand-600 hover:bg-brand-700"
                }`}
              >
                {confirmButtonText}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
