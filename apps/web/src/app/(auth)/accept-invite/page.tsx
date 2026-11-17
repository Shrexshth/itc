"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Building2, UserCheck, ArrowRight, ShieldCheck } from "lucide-react";

export default function AcceptInvitePage() {
  const router = useRouter();
  const [name, setName] = useState("Priya Sharma");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setTimeout(() => {
      setIsLoading(false);
      router.push("/dashboard");
    }, 600);
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-6 bg-surface-bg">
      <div className="w-full max-w-md rounded-2xl bg-surface-card p-8 shadow-sm border border-surface-border">
        <div className="mb-6 flex items-center gap-3 p-3 rounded-xl bg-brand-50 border border-brand-100">
          <Building2 className="w-8 h-8 text-brand-600 flex-shrink-0" />
          <div className="min-w-0 flex-1">
            <span className="text-[11px] text-brand-700 font-semibold block uppercase">
              Team Invitation
            </span>
            <span className="text-xs font-bold text-navy-900 block truncate">
              Acme Retail India Pvt Ltd
            </span>
          </div>
        </div>

        <h2 className="text-xl font-bold text-navy-900">Accept Workspace Invite</h2>
        <p className="text-xs text-content-muted mt-1 mb-6">
          You&apos;ve been invited as an <span className="font-semibold text-navy-900">Accounts Executive</span>. Set up your profile to join.
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1.5">
              Full Name
            </label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1.5">
              Create Password
            </label>
            <input
              type="password"
              required
              minLength={12}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Min 12 characters"
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
            />
          </div>

          <div className="flex items-center gap-2 text-[11px] text-content-muted pt-1">
            <ShieldCheck className="w-4 h-4 text-status-ok flex-shrink-0" />
            <span>Single-use token valid for 7 days (Case A03).</span>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-2.5 px-4 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-bold transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {isLoading ? "Setting up..." : "Accept & Enter Workspace"}
            <ArrowRight className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  );
}
