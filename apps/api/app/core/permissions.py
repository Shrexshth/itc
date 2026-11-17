"""
Single-source RBAC enforcement per Section 7.3 of MASTER.md.
"""

from typing import Literal

from app.core.errors import ForbiddenError

Role = Literal["admin", "accounts", "purchase", "viewer", "platform_admin"]

PermissionAction = Literal[
    "company_settings",
    "templates_edit",
    "rules_edit",
    "uploads_reconcile",
    "review_decisions",
    "vendors_manage",
    "campaigns_start",
    "tasks_approve",
    "case_override",
    "inbox_reply",
    "proof_view",
    "proof_download",
    "reports_view",
    "audit_view",
    "platform_console",
]


def check_permission(
    role: str,
    action: PermissionAction,
    is_designated_approver: bool = False,
    is_assigned_vendor: bool = False,
) -> bool:
    if role == "admin":
        return True

    if action in ("company_settings", "rules_edit"):
        return role == "admin"

    if action in ("templates_edit", "uploads_reconcile", "campaigns_start", "proof_download"):
        return role in ("admin", "accounts")

    if action in ("review_decisions", "reports_view"):
        return True

    if action == "vendors_manage":
        return role != "viewer"

    if action == "tasks_approve":
        return role == "admin" or (role == "accounts" and is_designated_approver)

    if action in ("case_override", "inbox_reply"):
        if role in ("admin", "accounts"):
            return True
        return role == "purchase" and is_assigned_vendor

    if action == "proof_view":
        return True

    if action == "audit_view":
        return role in ("admin", "viewer")

    if action == "platform_console":
        return role == "platform_admin"

    return False


def require_permission(
    role: str,
    action: PermissionAction,
    is_designated_approver: bool = False,
    is_assigned_vendor: bool = False,
) -> None:
    if not check_permission(role, action, is_designated_approver, is_assigned_vendor):
        raise ForbiddenError(f"Action '{action}' is not permitted for role '{role}'")
