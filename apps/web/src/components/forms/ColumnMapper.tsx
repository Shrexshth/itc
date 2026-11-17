"use client";

import React from "react";
import { ArrowRight, CheckCircle2, AlertCircle } from "lucide-react";

export interface TargetField {
  key: string;
  label: string;
  required: boolean;
  sampleDescription: string;
}

interface ColumnMapperProps {
  targets: TargetField[];
  detectedHeaders: string[];
  mapping: Record<string, string>;
  onMappingChange: (targetKey: string, headerName: string) => void;
  className?: string;
}

export const ColumnMapper: React.FC<ColumnMapperProps> = ({
  targets,
  detectedHeaders,
  mapping,
  onMappingChange,
  className = "",
}) => {
  return (
    <div className={`space-y-3 ${className}`}>
      <div className="grid grid-cols-12 gap-3 text-xs font-semibold text-content-muted border-b border-surface-border pb-2 px-2">
        <div className="col-span-5">Standard Portal Field</div>
        <div className="col-span-1 text-center"></div>
        <div className="col-span-6">Your File Column Header</div>
      </div>

      <div className="space-y-2">
        {targets.map((tgt) => {
          const selected = mapping[tgt.key] || "";
          const isMapped = !!selected;

          return (
            <div
              key={tgt.key}
              className={`grid grid-cols-12 items-center gap-3 p-2.5 rounded-lg border transition-colors ${
                isMapped
                  ? "bg-surface-card border-surface-border"
                  : tgt.required
                  ? "bg-status-warn/5 border-status-warn/30"
                  : "bg-surface-bg border-surface-border"
              }`}
            >
              <div className="col-span-5">
                <div className="flex items-center gap-1.5">
                  <span className="text-xs font-semibold text-navy-900">
                    {tgt.label}
                  </span>
                  {tgt.required ? (
                    <span className="text-[10px] text-status-bad font-bold">*</span>
                  ) : (
                    <span className="text-[10px] text-content-muted">(Optional)</span>
                  )}
                </div>
                <span className="text-[11px] text-content-muted block truncate">
                  {tgt.sampleDescription}
                </span>
              </div>

              <div className="col-span-1 flex justify-center text-content-muted">
                <ArrowRight className="w-3.5 h-3.5" />
              </div>

              <div className="col-span-6 flex items-center gap-2">
                <select
                  aria-label={`Map ${tgt.label} header`}
                  value={selected}
                  onChange={(e) => onMappingChange(tgt.key, e.target.value)}
                  className={`w-full text-xs rounded-md border p-2 bg-surface-card outline-none transition-colors ${
                    isMapped
                      ? "border-surface-border focus:border-brand-600"
                      : tgt.required
                      ? "border-status-warn focus:border-status-warn"
                      : "border-surface-border"
                  }`}
                >
                  <option value="">— Select matching header —</option>
                  {detectedHeaders.map((hdr) => (
                    <option key={hdr} value={hdr}>
                      {hdr}
                    </option>
                  ))}
                </select>

                {isMapped ? (
                  <CheckCircle2 className="w-4 h-4 text-status-ok flex-shrink-0" />
                ) : tgt.required ? (
                  <AlertCircle className="w-4 h-4 text-status-warn flex-shrink-0" />
                ) : null}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
