"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Shield, Lock, Mail, ArrowRight, AlertCircle, Sparkles, KeyRound } from "lucide-react";
import { authService } from "@/lib/auth";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("admin_a@acme.com");
  const [password, setPassword] = useState("Password123!");
  const [totpCode, setTotpCode] = useState("");
  const [requiresTotp, setRequiresTotp] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    const res = await authService.login(email, password, requiresTotp ? totpCode : undefined);
    setIsLoading(false);

    if (res.requires_totp) {
      setRequiresTotp(true);
      setError(null);
      return;
    }

    if (!res.success) {
      setError(res.error || "Authentication failed");
      return;
    }

    router.push("/dashboard");
  };

  return (
    <div className="flex min-h-screen">
      {/* Left Glass Hero Panel per Section 9.1 & 9.4 */}
      <div className="hidden lg:flex lg:w-1/2 bg-navy-900 text-white flex-col justify-between p-12 relative overflow-hidden">
        <div className="absolute -top-32 -left-32 w-96 h-96 rounded-full bg-blue-600/30 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-32 -right-32 w-96 h-96 rounded-full bg-blue-500/20 blur-3xl pointer-events-none" />

        <div className="relative z-10">
          <div className="flex items-center gap-3 mb-10">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center font-bold text-white shadow-lg shadow-blue-600/40">
              17
            </div>
            <span className="text-xl font-bold tracking-tight">7teen ITC Follow-up</span>
          </div>

          <div className="space-y-4 max-w-md">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-white/10 text-blue-400 border border-white/10 backdrop-blur-md">
              <Sparkles className="w-3.5 h-3.5" /> Indian GST ITC Automation V1
            </span>
            <h1 className="text-3xl lg:text-4xl font-extrabold tracking-tight leading-tight">
              Protect your Input Tax Credit. Follow up automatically.
            </h1>
            <p className="text-sm text-white/70 leading-relaxed">
              Reconcile GSTR-2B against your purchase register in seconds, find missing invoices, and automate vendor follow-up over WhatsApp, email, and phone with tamper-evident proof.
            </p>
          </div>
        </div>

        {/* Feature highlight badges */}
        <div className="relative z-10 grid grid-cols-2 gap-4 border-t border-white/10 pt-8 text-xs text-white/80">
          <div>
            <span className="font-bold text-white block">Multi-Pass Matching</span>
            Exact, core fuzzy, amounts and look-back window.
          </div>
          <div>
            <span className="font-bold text-white block">Hash-Chained Proof</span>
            Court-admissible tamper-evident delivery cards.
          </div>
        </div>
      </div>

      {/* Right Login Form */}
      <div className="flex-1 flex items-center justify-center p-6 md:p-12 bg-surface-bg">
        <div className="w-full max-w-md rounded-2xl bg-surface-card p-8 shadow-sm border border-surface-border">
          <div className="mb-8">
            <div className="flex items-center gap-2 mb-3 lg:hidden">
              <div className="h-8 w-8 rounded-lg bg-navy-900 flex items-center justify-center font-bold text-white text-sm">
                17
              </div>
              <span className="font-bold text-navy-900">7teen ITC</span>
            </div>
            <h2 className="text-2xl font-bold text-navy-900">
              {requiresTotp ? "Two-Factor Authentication" : "Sign in to your portal"}
            </h2>
            <p className="text-xs text-content-muted mt-1">
              {requiresTotp
                ? "Enter the 6-digit TOTP verification code from your authenticator app."
                : "Enter your corporate credentials to access your GST workspace."}
            </p>
          </div>

          {error && (
            <div className="mb-6 p-3 rounded-lg bg-status-bad/10 border border-status-bad/20 text-xs text-status-bad flex items-center gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {!requiresTotp ? (
              <>
                <div>
                  <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                    Corporate Email Address
                  </label>
                  <div className="relative">
                    <Mail className="w-4 h-4 text-content-muted absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="email"
                      required
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="name@company.in"
                      className="w-full pl-9 pr-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between items-center mb-1.5">
                    <label className="text-xs font-semibold text-navy-900">
                      Password
                    </label>
                    <Link
                      href="/forgot"
                      className="text-xs text-blue-600 hover:text-blue-700 font-medium"
                    >
                      Forgot password?
                    </Link>
                  </div>
                  <div className="relative">
                    <Lock className="w-4 h-4 text-content-muted absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="password"
                      required
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="Enter your password"
                      className="w-full pl-9 pr-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
                    />
                  </div>
                </div>
              </>
            ) : (
              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1.5">
                  6-Digit Authenticator Code (TOTP)
                </label>
                <div className="relative">
                  <KeyRound className="w-4 h-4 text-content-muted absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    required
                    maxLength={6}
                    autoFocus
                    value={totpCode}
                    onChange={(e) => setTotpCode(e.target.value)}
                    placeholder="123456"
                    className="w-full pl-9 pr-3 py-2 text-center text-sm tracking-widest font-mono font-bold border border-surface-border rounded-lg bg-surface-card focus:border-blue-600 outline-none"
                  />
                </div>
              </div>
            )}

            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2.5 px-4 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white rounded-lg text-xs font-bold shadow-md shadow-blue-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {isLoading
                ? "Verifying..."
                : requiresTotp
                ? "Verify 2FA & Sign In"
                : "Sign In to Workspace"}
              <ArrowRight className="w-4 h-4" />
            </button>

            {requiresTotp && (
              <button
                type="button"
                onClick={() => setRequiresTotp(false)}
                className="w-full py-1 text-center text-xs text-content-muted hover:text-navy-900 font-medium"
              >
                Back to credentials
              </button>
            )}
          </form>

          <div className="mt-6 pt-6 border-t border-surface-border flex items-center justify-between text-xs text-content-muted">
            <span>Don&apos;t have an invite?</span>
            <Link href="/onboarding" className="text-blue-600 hover:text-blue-700 font-semibold">
              Onboard Company
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
