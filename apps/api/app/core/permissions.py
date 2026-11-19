"""
AUTO-GENERATED from config/permissions.json. DO NOT EDIT DIRECTLY.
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
    "dashboard_view",
    "audit_view",
    "platform_console",
]


def check_permission(
    role: str,
    action: PermissionAction,
    is_designated_approver: bool = False,
    is_assigned_vendor: bool = False,
) -> bool:
    """Evaluate whether a role has permission to execute an action."""
    if role == "platform_admin":
        return action == "platform_console"

    if role == "admin":
        return action != "platform_console"

    if action == "company_settings":
        return False

    if action == "templates_edit":
        return role == "accounts"

    if action == "rules_edit":
        return False

    if action == "uploads_reconcile":
        return role == "accounts"

    if action == "review_decisions":
        return role == "accounts" or role == "purchase" or role == "viewer"

    if action == "vendors_manage":
        return role == "accounts" or role == "purchase" or role == "viewer"

    if action == "campaigns_start":
        return role == "accounts"

    if action == "tasks_approve":
        return role == "accounts" and is_designated_approver

    if action == "case_override":
        return role == "accounts" or (role == "purchase" and is_assigned_vendor)

    if action == "inbox_reply":
        return role == "accounts" or (role == "purchase" and is_assigned_vendor) or role == "viewer"

    if action == "proof_view":
        return role == "accounts" or (role == "purchase" and is_assigned_vendor) or role == "viewer"

    if action == "proof_download":
        return role == "accounts"

    if action == "reports_view":
        return role == "accounts" or role == "purchase" or role == "viewer"

    if action == "dashboard_view":
        return role == "accounts" or role == "purchase" or role == "viewer"

    if action == "audit_view":
        return role == "viewer"

    if action == "platform_console":
        return False

    return False


def require_permission(
    role: str,
    action: PermissionAction,
    is_designated_approver: bool = False,
    is_assigned_vendor: bool = False,
) -> None:
    """Raise ForbiddenError if role lacks permission."""
    if not check_permission(role, action, is_designated_approver, is_assigned_vendor):
        raise ForbiddenError(f"Role '{role}' is not authorized to perform action '{action}'")
