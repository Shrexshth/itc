"use client";

import React, { Suspense, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Building2, ArrowRight, ShieldCheck, AlertCircle } from "lucide-react";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function AcceptInviteContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const tokenFromUrl = searchParams.get("token") || "";

  const [token, setToken] = useState(tokenFromUrl);
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) {
      setError("Invite token is required");
      return;
    }
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/invites/${token}/accept`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, password }),
      });

      const data = await res.json();
      if (!res.ok) {
        setError(data?.error?.message || "Failed to accept invite");
        return;
      }

      router.push("/login?accepted=true");
    } catch {
      setError("Network error. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="w-full max-w-md rounded-2xl bg-surface-card p-8 shadow-sm border border-surface-border">
      <div className="mb-6 flex items-center gap-3 p-3 rounded-xl bg-brand-50 border border-brand-100">
        <Building2 className="w-8 h-8 text-brand-600 flex-shrink-0" />
        <div className="min-w-0 flex-1">
          <span className="text-[11px] text-brand-700 font-semibold block uppercase">
            Team Invitation
          </span>
          <span className="text-xs font-bold text-navy-900 block truncate">
            7teen ITC Follow-up Workspace
          </span>
        </div>
      </div>

      <h2 className="text-xl font-bold text-navy-900">Accept Workspace Invite</h2>
      <p className="text-xs text-content-muted mt-1 mb-6">
        You&apos;ve been invited to join a corporate workspace. Complete your profile below.
      </p>

      {error && (
        <div className="mb-4 p-3 rounded-lg bg-status-bad/10 border border-status-bad/20 text-xs text-status-bad flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        {!tokenFromUrl && (
          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1.5">
              Invite Token
            </label>
            <input
              type="text"
              required
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="Paste token from invite link"
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
            />
          </div>
        )}

        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1.5">
            Full Name
          </label>
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Priya Sharma"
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
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Min 8 characters"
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
  );
}

export default function AcceptInvitePage() {
  return (
    <div className="flex min-h-screen items-center justify-center p-6 bg-surface-bg">
      <Suspense fallback={<div className="text-xs text-content-muted">Loading invite...</div>}>
        <AcceptInviteContent />
      </Suspense>
    </div>
  );
}
