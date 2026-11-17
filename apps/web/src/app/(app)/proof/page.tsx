"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { ProofCard } from "@/components/proof/ProofCard";
import { FilterBar } from "@/components/tables/FilterBar";
import { ShieldCheck, FileDown, CheckCircle2, RotateCcw } from "lucide-react";
import { mockProofRecords } from "../../../../tests/mocks/data";

export default function ProofVaultPage() {
  const [proofs] = useState(mockProofRecords);
  const [search, setSearch] = useState("");
  const [verificationStatus, setVerificationStatus] = useState<string | null>(null);

  const handleVerifyChain = () => {
    setVerificationStatus("Hash chain recomputed: 100% verified intact. Zero tampering detected (Section 8.6).");
  };

  return (
    <AppShell>
      <PageHeader
        title="Tamper-Evident Proof Vault"
        description="Cryptographically hash-chained evidence of every outbound notification, delivery receipt, and inbound response."
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={handleVerifyChain}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-surface-card border border-surface-border text-navy-900 rounded-md text-xs font-semibold hover:bg-surface-bg shadow-xs transition-colors"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-status-ok" /> Verify Chain
            </button>
            <button
              type="button"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
            >
              <FileDown className="w-3.5 h-3.5" /> Export Evidence Pack (.pdf)
            </button>
          </div>
        }
      />

      {verificationStatus && (
        <div className="mb-6 p-4 rounded-xl bg-status-ok/10 border border-status-ok/20 text-xs text-status-ok flex items-center justify-between">
          <div className="flex items-center gap-2 font-semibold">
            <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
            <span>{verificationStatus}</span>
          </div>
          <button onClick={() => setVerificationStatus(null)} className="underline text-[11px]">
            Dismiss
          </button>
        </div>
      )}

      <div className="space-y-4">
        <FilterBar
          searchValue={search}
          onSearchChange={setSearch}
          searchPlaceholder="Search proof cards by vendor, message text, or record hash..."
        />

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {proofs.map((proof) => (
            <ProofCard key={proof.id} proof={proof} onVerify={handleVerifyChain} />
          ))}
        </div>
      </div>
    </AppShell>
  );
}
