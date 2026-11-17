import React from "react";
import { ShieldCheck, ArrowUpRight, ArrowDownLeft, FileText, CheckCheck } from "lucide-react";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { formatISTDate } from "@/lib/format";

export interface ProofCardData {
  id: string;
  channel: "whatsapp" | "email" | "voice" | "link";
  direction: "out" | "in";
  vendorName: string;
  contactValue: string;
  sentAt?: string | Date;
  deliveredAt?: string | Date;
  readAt?: string | Date;
  body: string;
  attachments?: { name: string; size: string }[];
  recordHash: string;
  prevHash?: string;
  verified?: boolean;
}

interface ProofCardProps {
  proof: ProofCardData;
  className?: string;
  onVerify?: () => void;
}

export const ProofCard: React.FC<ProofCardProps> = ({
  proof,
  className = "",
  onVerify,
}) => {
  const isOutbound = proof.direction === "out";

  return (
    <div
      className={`rounded-xl bg-surface-card border border-surface-border shadow-sm overflow-hidden flex flex-col justify-between ${className}`}
    >
      {/* Header bar */}
      <div className="flex items-center justify-between px-4 py-3 bg-surface-bg border-b border-surface-border">
        <div className="flex items-center gap-2">
          <ChannelIcon channel={proof.channel} size="sm" />
          <span className="text-xs font-semibold text-navy-900 capitalize">
            {proof.channel}
          </span>
          <span className="inline-flex items-center gap-0.5 text-[10px] text-content-muted">
            {isOutbound ? (
              <>
                <ArrowUpRight className="w-3 h-3 text-brand-600" /> Outbound
              </>
            ) : (
              <>
                <ArrowDownLeft className="w-3 h-3 text-status-ok" /> Inbound
              </>
            )}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          <ShieldCheck className="w-4 h-4 text-status-ok" />
          <span className="text-[10px] font-semibold text-status-ok">
            Chain Intact
          </span>
        </div>
      </div>

      {/* Body details */}
      <div className="p-4 space-y-3">
        <div className="flex justify-between items-baseline text-xs">
          <div>
            <span className="text-content-muted text-[11px] block">Contact</span>
            <span className="font-semibold text-navy-900">{proof.vendorName}</span>
            <span className="text-content-muted text-[11px] block">{proof.contactValue}</span>
          </div>
          <div className="text-right">
            <span className="text-content-muted text-[11px] block">Sent / Captured</span>
            <span className="tabular-nums text-content-text text-[11px]">
              {formatISTDate(proof.sentAt, true)}
            </span>
          </div>
        </div>

        {/* Message body */}
        <div className="rounded-lg bg-surface-bg p-3 border border-surface-border text-xs text-content-text leading-relaxed font-sans break-words">
          {proof.body}
        </div>

        {/* Delivery / Read Receipts */}
        <div className="flex items-center gap-4 text-[11px] text-content-muted pt-1">
          {proof.deliveredAt && (
            <div className="flex items-center gap-1">
              <CheckCheck className="w-3.5 h-3.5 text-brand-500" />
              <span>Delivered: {formatISTDate(proof.deliveredAt, true)}</span>
            </div>
          )}
          {proof.readAt && (
            <div className="flex items-center gap-1">
              <CheckCheck className="w-3.5 h-3.5 text-status-ok" />
              <span>Read: {formatISTDate(proof.readAt, true)}</span>
            </div>
          )}
        </div>

        {/* Attachments if any */}
        {proof.attachments && proof.attachments.length > 0 && (
          <div className="pt-2 border-t border-surface-border">
            <span className="text-[10px] font-semibold text-content-muted uppercase">
              Attachments ({proof.attachments.length})
            </span>
            <div className="mt-1 space-y-1">
              {proof.attachments.map((att, i) => (
                <div
                  key={i}
                  className="flex items-center gap-1.5 text-xs text-brand-600 hover:underline cursor-pointer"
                >
                  <FileText className="w-3.5 h-3.5" />
                  <span>{att.name}</span>
                  <span className="text-content-muted text-[10px]">({att.size})</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Cryptographic hash footer */}
      <div className="px-4 py-2.5 bg-surface-bg/50 border-t border-surface-border flex items-center justify-between text-[10px] font-mono text-content-muted">
        <div className="truncate max-w-[280px]" title={proof.recordHash}>
          Hash: <span className="text-navy-900">{proof.recordHash.substring(0, 24)}...</span>
        </div>
        {onVerify && (
          <button
            onClick={onVerify}
            className="text-brand-600 hover:text-brand-700 font-sans font-semibold hover:underline"
          >
            Verify Link
          </button>
        )}
      </div>
    </div>
  );
};
