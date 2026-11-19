"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusPill } from "@/components/status/StatusPill";
import { UserPlus, AlertCircle, CheckCircle2, RefreshCw, X, ArrowRight } from "lucide-react";
import { authService } from "@/lib/auth";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface TeamMember {
  user_id: string;
  name: string;
  email: string;
  phone?: string | null;
  role: string;
  status: string;
  created_at: string;
}

export default function TeamSettingsPage() {
  const [members, setMembers] = useState<TeamMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Invite Modal
  const [showInviteModal, setShowInviteModal] = useState(false);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("accounts");
  const [inviting, setInviting] = useState(false);

  // Reassign Modal (Case A05)
  const [showReassignModal, setShowReassignModal] = useState(false);
  const [reassignUserId, setReassignUserId] = useState<string | null>(null);
  const [reassignTargetId, setReassignTargetId] = useState<string>("");
  const [reassignErrorMsg, setReassignErrorMsg] = useState<string>("");
  const [deactivating, setDeactivating] = useState(false);

  const loadMembers = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/team`, {
        headers: authService.getAuthHeaders(),
      });
      if (!res.ok) {
        throw new Error("Failed to load team roster");
      }
      const data = await res.json();
      setMembers(data);
    } catch (err: any) {
      setError(err.message || "Failed to load team data");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMembers();
  }, []);

  const handleSendInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setInviting(true);
    setError(null);
    setSuccess(null);

    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/invites`, {
        method: "POST",
        headers: authService.getAuthHeaders(),
        body: JSON.stringify({ email: inviteEmail, role: inviteRole }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data?.error?.message || "Failed to send invitation");
      }

      setShowInviteModal(false);
      setInviteEmail("");
      setSuccess(`Single-use 7-day invite dispatched to ${inviteEmail} (Case A03).`);
      loadMembers();
    } catch (err: any) {
      setError(err.message);
    } finally {
      setInviting(false);
    }
  };

  const handleDeleteMember = async (userId: string, targetId?: string) => {
    setDeactivating(true);
    setError(null);
    setSuccess(null);

    try {
      const url = targetId
        ? `${API_BASE_URL}/api/v1/team/${userId}?reassign_to=${targetId}`
        : `${API_BASE_URL}/api/v1/team/${userId}`;

      const res = await fetch(url, {
        method: "DELETE",
        headers: authService.getAuthHeaders(),
      });

      const data = await res.json();

      if (res.status === 409) {
        // Case A05: User owns cases, trigger Reassign Modal
        setReassignUserId(userId);
        setReassignErrorMsg(data?.error?.message || "User owns open cases.");
        const otherMembers = members.filter((m) => m.user_id !== userId);
        if (otherMembers.length > 0) {
          setReassignTargetId(otherMembers[0].user_id);
        }
        setShowReassignModal(true);
        return;
      }

      if (!res.ok) {
        throw new Error(data?.error?.message || "Failed to remove member");
      }

      setShowReassignModal(false);
      setReassignUserId(null);
      setSuccess(data.message || "Team member removed successfully.");
      loadMembers();
    } catch (err: any) {
      setError(err.message);
    } finally {
      setDeactivating(false);
    }
  };

  return (
    <AppShell>
      <PageHeader
        title="Team Members & Role-Based Access"
        description="Manage workspace users, roles, and designated task approvers per Section 7.3."
        actions={
          <button
            onClick={() => setShowInviteModal(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md text-xs font-semibold shadow-sm transition-colors"
          >
            <UserPlus className="w-3.5 h-3.5" /> Invite Team Member
          </button>
        }
      />

      {/* Tabs */}
      <div className="flex border-b border-surface-border mb-6 gap-6 text-xs font-semibold">
        <Link href="/settings/company" className="text-content-muted hover:text-navy-900 pb-2">Company Profile</Link>
        <Link href="/settings/rules" className="text-content-muted hover:text-navy-900 pb-2">Rules & Matching</Link>
        <Link href="/settings/team" className="text-brand-600 border-b-2 border-brand-600 pb-2">Team & Approvers</Link>
        <Link href="/settings/templates" className="text-content-muted hover:text-navy-900 pb-2">Message Templates</Link>
        <Link href="/settings/holidays" className="text-content-muted hover:text-navy-900 pb-2">Holiday Calendar</Link>
        <Link href="/settings/integrations" className="text-content-muted hover:text-navy-900 pb-2">Integrations & Numbers</Link>
        <Link href="/settings/usage" className="text-content-muted hover:text-navy-900 pb-2">Plan & Usage Caps</Link>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-lg bg-status-bad/10 border border-status-bad/20 text-xs text-status-bad flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className="mb-4 p-3 rounded-lg bg-status-ok/10 border border-status-ok/20 text-xs text-status-ok flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
          <span>{success}</span>
        </div>
      )}

      <div className="rounded-xl bg-surface-card border border-surface-border overflow-hidden shadow-sm">
        <table className="w-full text-xs text-left">
          <thead className="bg-surface-bg text-content-muted border-b border-surface-border font-semibold">
            <tr>
              <th className="p-3">User Name</th>
              <th className="p-3">Email Address</th>
              <th className="p-3">Assigned Role</th>
              <th className="p-3">Designated Approver</th>
              <th className="p-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-border">
            {loading ? (
              <tr>
                <td colSpan={5} className="p-8 text-center text-content-muted">
                  <div className="flex items-center justify-center gap-2">
                    <RefreshCw className="w-4 h-4 animate-spin text-brand-600" />
                    <span>Loading team members...</span>
                  </div>
                </td>
              </tr>
            ) : members.length === 0 ? (
              <tr>
                <td colSpan={5} className="p-8 text-center text-content-muted">
                  No members found in this company workspace.
                </td>
              </tr>
            ) : (
              members.map((m) => (
                <tr key={m.user_id} className="hover:bg-brand-50/40">
                  <td className="p-3 font-semibold text-navy-900">{m.name}</td>
                  <td className="p-3 text-content-muted font-mono">{m.email}</td>
                  <td className="p-3">
                    <span className="font-mono uppercase text-xs font-semibold px-2 py-0.5 rounded bg-brand-50 text-brand-700 border border-brand-100">
                      {m.role}
                    </span>
                  </td>
                  <td className="p-3">
                    {m.role === "admin" || m.role === "accounts" ? (
                      <StatusPill status="ok" label="Approver (F31)" size="sm" />
                    ) : (
                      <span className="text-content-muted text-[11px]">—</span>
                    )}
                  </td>
                  <td className="p-3 text-right">
                    <button
                      onClick={() => handleDeleteMember(m.user_id)}
                      disabled={deactivating}
                      className="text-xs text-content-muted hover:text-status-bad font-medium transition-colors"
                    >
                      Deactivate (A05)
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Invite Member Modal */}
      {showInviteModal && (
        <div className="fixed inset-0 z-50 bg-navy-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md rounded-2xl bg-surface-card p-6 shadow-xl border border-surface-border">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-navy-900">Invite Team Member</h3>
              <button onClick={() => setShowInviteModal(false)} className="text-content-muted hover:text-navy-900">
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleSendInvite} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1">Email Address</label>
                <input
                  type="email"
                  required
                  value={inviteEmail}
                  onChange={(e) => setInviteEmail(e.target.value)}
                  placeholder="colleague@company.in"
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1">Role Assignment</label>
                <select
                  value={inviteRole}
                  onChange={(e) => setInviteRole(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
                >
                  <option value="admin">Admin (Full Control)</option>
                  <option value="accounts">Accounts (Reconciliation & Approvals)</option>
                  <option value="purchase">Purchase (Assigned Vendors)</option>
                  <option value="viewer">Viewer (Read-only Audit)</option>
                </select>
              </div>

              <div className="text-[11px] text-content-muted">
                Invites expire in 7 days and are single-use. Existing users are automatically added to this company workspace (Case A03).
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowInviteModal(false)}
                  className="px-3 py-1.5 rounded-lg border border-surface-border text-xs font-semibold text-content-muted"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={inviting}
                  className="px-4 py-1.5 rounded-lg bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold disabled:opacity-50"
                >
                  {inviting ? "Sending..." : "Send Invite"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Case A05: Reassign Workload Modal */}
      {showReassignModal && (
        <div className="fixed inset-0 z-50 bg-navy-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md rounded-2xl bg-surface-card p-6 shadow-xl border border-surface-border">
            <div className="flex items-center gap-2 text-status-warn font-bold text-sm mb-2">
              <AlertCircle className="w-4 h-4" />
              <span>Workload Reassignment Required (Case A05)</span>
            </div>
            <p className="text-xs text-content-muted mb-4">
              {reassignErrorMsg} Active follow-up cases cannot be orphaned. Please select a colleague to take over their workload:
            </p>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-navy-900 mb-1">Reassign Cases & Tasks To:</label>
                <select
                  value={reassignTargetId}
                  onChange={(e) => setReassignTargetId(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-surface-border rounded-lg bg-surface-card outline-none focus:border-brand-600"
                >
                  {members
                    .filter((m) => m.user_id !== reassignUserId)
                    .map((m) => (
                      <option key={m.user_id} value={m.user_id}>
                        {m.name} ({m.role.toUpperCase()})
                      </option>
                    ))}
                </select>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowReassignModal(false)}
                  className="px-3 py-1.5 rounded-lg border border-surface-border text-xs font-semibold text-content-muted"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={() => {
                    if (reassignUserId && reassignTargetId) {
                      handleDeleteMember(reassignUserId, reassignTargetId);
                    }
                  }}
                  disabled={deactivating}
                  className="px-4 py-1.5 rounded-lg bg-status-bad hover:bg-red-700 text-white text-xs font-semibold disabled:opacity-50 flex items-center gap-1.5"
                >
                  {deactivating ? "Reassigning..." : "Reassign & Deactivate"}
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
