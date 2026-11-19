"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { Save, Lock, AlertCircle, CheckCircle2 } from "lucide-react";
import { authService } from "@/lib/auth";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function CompanySettingsPage() {
  const [name, setName] = useState("");
  const [legalName, setLegalName] = useState("");
  const [gstin, setGstin] = useState("");
  const [pan, setPan] = useState("");
  const [timezone, setTimezone] = useState("Asia/Kolkata (IST - Locked)");
  const [version, setVersion] = useState<number | null>(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadCompany = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/company`, {
        headers: authService.getAuthHeaders(),
      });
      if (!res.ok) {
        throw new Error("Failed to load company profile");
      }
      const data = await res.json();
      setName(data.name);
      setLegalName(data.legal_name);
      setGstin(data.gstin);
      setPan(data.pan);
      setTimezone(`${data.timezone} (IST - Locked per Section 9.1)`);
      setVersion(data.version);
    } catch (err: any) {
      setError(err.message || "Failed to load company data");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCompany();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (version === null) return;

    setSaving(true);
    setError(null);
    setSuccess(null);

    try {
      const headers = authService.getAuthHeaders();
      headers["If-Match"] = `"${version}"`;

      const res = await fetch(`${API_BASE_URL}/api/v1/company`, {
        method: "PATCH",
        headers,
        body: JSON.stringify({
          name,
          legal_name: legalName,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        if (res.status === 409 || res.status === 412) {
          setError(
            "Optimistic lock conflict (Case A16): Settings have been modified by another admin. Please reload to view latest changes."
          );
        } else {
          setError(data?.error?.message || "Failed to update company");
        }
        return;
      }

      setVersion(data.version);
      setSuccess("Company profile updated successfully.");
    } catch {
      setError("Network error while updating company settings");
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell>
      <PageHeader
        title="Company Workspace Profile"
        description="Manage corporate entity identity, GST registration, and legal branding."
        actions={
          <button
            onClick={handleSave}
            disabled={saving || loading}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors disabled:opacity-50"
          >
            <Save className="w-3.5 h-3.5" /> {saving ? "Saving..." : "Save Changes"}
          </button>
        }
      />

      {/* Tabs */}
      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-brand-600 border-b-2 border-brand-600 pb-2">
          Company Profile
        </Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">
          Rules & Matching
        </Link>
        <Link href="/settings/team" className="text-content-muted hover:text-navy-900 pb-2">
          Team & Approvers
        </Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">
          Message Templates
        </Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">
          Holiday Calendar
        </Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">
          Integrations & Numbers
        </Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">
          Plan & Usage Caps
        </Link>
      </div>

      {error && (
        <div className="mb-4 max-w-2xl p-3 rounded-lg bg-status-bad/10 border border-status-bad/20 text-xs text-status-bad flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
          <button
            onClick={loadCompany}
            className="underline font-semibold hover:text-status-bad"
          >
            Reload
          </button>
        </div>
      )}

      {success && (
        <div className="mb-4 max-w-2xl p-3 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs text-status-ok flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
          <span>{success}</span>
        </div>
      )}

      <form onSubmit={handleSave} className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm space-y-4 max-w-2xl">
        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1">Company Trade Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            disabled={loading}
            className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1">Legal Business Name</label>
          <input
            type="text"
            value={legalName}
            onChange={(e) => setLegalName(e.target.value)}
            disabled={loading}
            className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1">Corporate GSTIN</label>
            <input
              type="text"
              readOnly
              value={gstin}
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-bg font-mono cursor-not-allowed text-content-muted"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-navy-900 mb-1">Corporate PAN</label>
            <input
              type="text"
              readOnly
              value={pan}
              className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-bg font-mono cursor-not-allowed text-content-muted"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-navy-900 mb-1">Workspace Timezone</label>
          <div className="flex items-center gap-2 px-3 py-2 border border-surface-border rounded-lg bg-surface-bg text-xs text-content-muted">
            <Lock className="w-3.5 h-3.5 text-content-muted flex-shrink-0" />
            <span>{timezone}</span>
          </div>
        </div>

        <div className="pt-2 text-[11px] text-content-muted flex items-center justify-between">
          <span>Config Version: #{version ?? "—"} (Optimistic lock token A16)</span>
        </div>
      </form>
    </AppShell>
  );
}
