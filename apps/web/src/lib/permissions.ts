/**
 * Single-source RBAC client enforcement per Section 7.3 of MASTER.md.
 */

export type Role = "admin" | "accounts" | "purchase" | "viewer" | "platform_admin";

export type PermissionAction =
  | "company_settings"
  | "templates_edit"
  | "rules_edit"
  | "uploads_reconcile"
  | "review_decisions"
  | "vendors_manage"
  | "campaigns_start"
  | "tasks_approve"
  | "case_override"
  | "inbox_reply"
  | "proof_view"
  | "proof_download"
  | "reports_view"
  | "audit_view"
  | "platform_console";

export interface PermissionContext {
  isDesignatedApprover?: boolean;
  isAssignedVendor?: boolean;
}

export function hasPermission(
  role: Role,
  action: PermissionAction,
  ctx?: PermissionContext
): boolean {
  if (role === "admin") return true;

  switch (action) {
    case "company_settings":
    case "rules_edit":
      return false; // Only admin can access these; admin already returned true

    case "templates_edit":
    case "uploads_reconcile":
    case "campaigns_start":
    case "proof_download":
      return role === "accounts";

    case "review_decisions":
    case "reports_view":
      return true; // all roles can at least view

    case "vendors_manage":
      return role !== "viewer";

    case "tasks_approve":
      return role === "accounts" && !!ctx?.isDesignatedApprover;

    case "case_override":
    case "inbox_reply":
      if (role === "accounts") return true;
      if (role === "purchase" && ctx?.isAssignedVendor) return true;
      return false;

    case "proof_view":
      return true;

    case "audit_view":
      return role === "viewer";

    case "platform_console":
      return role === "platform_admin";

    default:
      return false;
  }
}
