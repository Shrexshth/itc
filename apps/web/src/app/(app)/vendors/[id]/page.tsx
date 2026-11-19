"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { ChannelIcon } from "@/components/ui/ChannelIcon";
import { ShieldCheck, Mail, Phone, Plus, AlertCircle, Edit2, ShieldAlert } from "lucide-react";
import { authService } from "@/lib/auth";

interface ContactConsent {
  id: string;
  channel: string;
  status: string;
  source: string;
  granted_at?: string | null;
  revoked_at?: string | null;
  evidence_ref?: string | null;
}

interface VendorContact {
  id: string;
  kind: string;
  value: string;
  person_name?: string | null;
  role?: string | null;
  is_primary: boolean;
  is_valid: boolean;
  invalid_reason?: string | null;
  consents: ContactConsent[];
}

interface VendorDetail {
  id: string;
  name: string;
  gstin: string;
  pan: string;
  state_code: string;
  status: string;
  filing_frequency: string;
  preferred_language: string;
  is_sensitive: boolean;
  notes?: string | null;
  contact_status: string;
  contacts: VendorContact[];
}

export default function VendorDetailPage({ params }: { params: { id: string } }) {
  const [vendor, setVendor] = useState<VendorDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [newStatus, setNewStatus] = useState("");
  const [showStatusModal, setShowStatusModal] = useState(false);
  const [statusReason, setStatusReason] = useState("");

  const fetchVendor = async () => {
    try {
      const headers = authService.getAuthHeaders();
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/vendors/${params.id}`, { headers });
      if (res.ok) {
        const data = await res.json();
        setVendor(data);
        setNewStatus(data.status);
      }
    } catch (err) {
      console.error("Failed to load vendor:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVendor();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.id]);

  const handleStatusChange = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newStatus || !statusReason) return;
    try {
      const headers = authService.getAuthHeaders();
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_BASE_URL}/api/v1/vendors/${params.id}/status`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus, reason: statusReason }),
      });
      if (res.ok) {
        setShowStatusModal(false);
        setStatusReason("");
        await fetchVendor();
      }
    } catch (err) {
      console.error("Failed to update status:", err);
    }
  };

  if (loading) {
    return (
      <AppShell>
        <div className="p-12 text-center text-sm text-content-muted">Loading vendor profile...</div>
      </AppShell>
    );
  }

  if (!vendor) {
    return (
      <AppShell>
        <div className="p-12 text-center text-sm text-content-muted">Vendor not found.</div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <PageHeader
        title={vendor.name}
        description={`GSTIN: ${vendor.gstin} • PAN Group: ${vendor.pan} (State: ${vendor.state_code})`}
        breadcrumbs={[
          { label: "Vendors", href: "/vendors" },
          { label: vendor.name },
        ]}
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowStatusModal(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-md border border-surface-border bg-surface-card text-navy-900 hover:bg-surface-bg shadow-xs"
            >
              <Edit2 className="w-3.5 h-3.5 text-brand-600" /> Change Status
            </button>
          </div>
        }
      />

      {/* Profile Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Vendor Status</span>
          <StatusPill
            status={vendor.status === "active" ? "ok" : vendor.status === "blocked" ? "bad" : "warn"}
            label={vendor.status}
            className="mt-1"
          />
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Return Frequency</span>
          <span className="text-sm font-bold text-navy-900 mt-1 block uppercase">
            {vendor.filing_frequency}
          </span>
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Preferred Language (F44)</span>
          <span className="text-sm font-bold text-brand-700 mt-1 block uppercase font-mono">
            {vendor.preferred_language}
          </span>
        </div>
        <div className="rounded-xl bg-surface-card p-4 border border-surface-border text-xs">
          <span className="text-content-muted block">Sensitive VIP Flag (F02)</span>
          <span className="text-sm font-bold text-navy-900 mt-1 block">
            {vendor.is_sensitive ? (
              <span className="text-amber-700 flex items-center gap-1">
                <ShieldAlert className="w-4 h-4 text-amber-600" /> Yes (Manual Approval)
              </span>
            ) : (
              "No"
            )}
          </span>
        </div>
      </div>

      {/* Verified Contacts & Consents per Section 6.2 & 9.4 */}
      <div className="rounded-xl bg-surface-card border border-surface-border p-6 shadow-sm mb-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-navy-900">Communication Contacts & Consents (F33)</h3>
            <p className="text-xs text-content-muted">
              Audited delivery endpoints. Masked for viewer role (Section 7.3).
            </p>
          </div>
        </div>

        {vendor.contacts.length === 0 ? (
          <div className="p-8 text-center text-xs text-content-muted bg-surface-bg rounded-lg border border-dashed border-surface-border">
            No contacts recorded. Automation is paused for this vendor (F01).
          </div>
        ) : (
          <div className="space-y-3">
            {vendor.contacts.map((c) => {
              const activeConsent = c.consents.find((cs) => cs.status === "granted");
              const isRevoked = c.consents.some((cs) => cs.status === "revoked");

              return (
                <div
                  key={c.id}
                  className="p-3.5 rounded-lg bg-surface-bg border border-surface-border flex items-center justify-between"
                >
                  <div className="flex items-center gap-3">
                    <ChannelIcon channel={c.kind === "whatsapp" ? "whatsapp" : "email"} size="md" />
                    <div>
                      <span className="text-xs font-bold text-navy-900 block font-mono">
                        {c.value} {c.is_primary && "(Primary)"}
                      </span>
                      <span className="text-[10px] text-content-muted">
                        Person: {c.person_name || "Finance Contact"} {c.role && `(${c.role})`}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    {activeConsent ? (
                      <span className="text-[10px] bg-status-ok/10 text-status-ok px-2 py-0.5 rounded font-semibold border border-status-ok/20">
                        Consent Granted ({activeConsent.source})
                      </span>
                    ) : isRevoked ? (
                      <span className="text-[10px] bg-status-critical/10 text-status-critical px-2 py-0.5 rounded font-semibold border border-status-critical/20">
                        Opted Out / Revoked (F03)
                      </span>
                    ) : (
                      <span className="text-[10px] bg-amber-50 text-amber-800 px-2 py-0.5 rounded font-semibold border border-amber-200">
                        Consent Pending (F33)
                      </span>
                    )}

                    <StatusPill
                      status={c.is_valid ? "ok" : "bad"}
                      label={c.is_valid ? "Valid" : c.invalid_reason || "Invalid"}
                      size="sm"
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Change Status Modal */}
      {showStatusModal && (
        <div className="fixed inset-0 z-50 bg-navy-900/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-surface-card rounded-xl border border-surface-border p-6 max-w-md w-full shadow-xl space-y-4">
            <h3 className="text-base font-bold text-navy-900">Change Vendor Status</h3>
            <form onSubmit={handleStatusChange} className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-navy-900 block mb-1">New Status</label>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value)}
                  className="w-full text-xs rounded-md border border-surface-border px-3 py-2 bg-surface-card"
                >
                  <option value="active">Active</option>
                  <option value="composition">Composition Scheme</option>
                  <option value="unregistered">Unregistered</option>
                  <option value="gstin_inactive">GSTIN Inactive</option>
                  <option value="blocked">Blocked</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-navy-900 block mb-1">Audit Reason</label>
                <textarea
                  value={statusReason}
                  onChange={(e) => setStatusReason(e.target.value)}
                  required
                  placeholder="Reason for modifying vendor status..."
                  rows={3}
                  className="w-full text-xs rounded-md border border-surface-border p-3 bg-surface-card"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowStatusModal(false)}
                  className="px-3 py-1.5 text-xs rounded-md border border-surface-border hover:bg-surface-bg font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-3.5 py-1.5 text-xs font-semibold rounded-md bg-brand-600 text-white hover:bg-brand-700 shadow-xs"
                >
                  Save Status
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </AppShell>
  );
}
