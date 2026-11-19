/**
 * AUTO-GENERATED from config/permissions.json. DO NOT EDIT DIRECTLY.
 * Single-source RBAC client enforcement per Section 7.3 of MASTER.md.
 */

export type Role = 'admin' | 'accounts' | 'purchase' | 'viewer' | 'platform_admin';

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
  | "dashboard_view"
  | "audit_view"
  | "platform_console"
;

export interface PermissionContext {
  isDesignatedApprover?: boolean;
  isAssignedVendor?: boolean;
}

export function hasPermission(
  role: Role,
  action: PermissionAction,
  ctx?: PermissionContext
): boolean {
  if (role === "platform_admin") {
    return action === "platform_console";
  }

  if (role === "admin") {
    return action !== "platform_console";
  }

  switch (action) {
    case "company_settings":
      return false;

    case "templates_edit":
      return role === "accounts";

    case "rules_edit":
      return false;

    case "uploads_reconcile":
      return role === "accounts";

    case "review_decisions":
      return role === "accounts" || role === "purchase" || role === "viewer";

    case "vendors_manage":
      return role === "accounts" || role === "purchase" || role === "viewer";

    case "campaigns_start":
      return role === "accounts";

    case "tasks_approve":
      return (role === "accounts" && !!ctx?.isDesignatedApprover);

    case "case_override":
      return role === "accounts" || (role === "purchase" && !!ctx?.isAssignedVendor);

    case "inbox_reply":
      return role === "accounts" || (role === "purchase" && !!ctx?.isAssignedVendor) || role === "viewer";

    case "proof_view":
      return role === "accounts" || (role === "purchase" && !!ctx?.isAssignedVendor) || role === "viewer";

    case "proof_download":
      return role === "accounts";

    case "reports_view":
      return role === "accounts" || role === "purchase" || role === "viewer";

    case "dashboard_view":
      return role === "accounts" || role === "purchase" || role === "viewer";

    case "audit_view":
      return role === "viewer";

    case "platform_console":
      return false;

    default:
      return false;
  }
}
