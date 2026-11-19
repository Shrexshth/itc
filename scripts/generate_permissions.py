#!/usr/bin/env python3
"""
Generate RBAC permissions code for both API (Python) and Web (TypeScript)
from config/permissions.json matching Section 7.3 of MASTER.md.
"""

import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT_DIR / "config" / "permissions.json"
PY_OUTPUT_FILE = ROOT_DIR / "apps" / "api" / "app" / "core" / "permissions.py"
TS_OUTPUT_FILE = ROOT_DIR / "apps" / "web" / "src" / "lib" / "permissions.ts"


def generate() -> None:
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    roles = data["roles"]
    matrix = data["matrix"]
    permission_keys = list(matrix.keys())

    # 1. Generate Python permissions.py
    py_code = [
        '"""',
        "AUTO-GENERATED from config/permissions.json. DO NOT EDIT DIRECTLY.",
        "Single-source RBAC enforcement per Section 7.3 of MASTER.md.",
        '"""',
        "",
        "from typing import Literal",
        "",
        "from app.core.errors import ForbiddenError",
        "",
        f'Role = Literal[{", ".join(f"{r!r}" for r in roles).replace(chr(39), chr(34))}]',
        "",
        "PermissionAction = Literal[",
    ]
    for k in permission_keys:
        py_code.append(f'    "{k}",')
    py_code.extend([
        "]",
        "",
        "",
        "def check_permission(",
        "    role: str,",
        "    action: PermissionAction,",
        "    is_designated_approver: bool = False,",
        "    is_assigned_vendor: bool = False,",
        ") -> bool:",
        '    """Evaluate whether a role has permission to execute an action."""',
        '    if role == "platform_admin":',
        '        return action == "platform_console"',
        "",
        '    if role == "admin":',
        '        return action != "platform_console"',
        "",
    ])

    for action, rules in matrix.items():
        py_code.append(f'    if action == "{action}":')
        # Check roles
        conditions = []
        for role, access in rules.items():
            if role in ("description", "admin", "platform_admin"):
                continue
            if access == "yes" or access == "read" or access == "read_masked":
                conditions.append(f'role == "{role}"')
            elif access == "designated_approvers":
                conditions.append(f'(role == "{role}" and is_designated_approver)')
            elif access == "assigned_vendors":
                conditions.append(f'(role == "{role}" and is_assigned_vendor)')

        if conditions:
            py_code.append(f"        return {' or '.join(conditions)}")
        else:
            py_code.append("        return False")
        py_code.append("")

    py_code.extend([
        "    return False",
        "",
        "",
        "def require_permission(",
        "    role: str,",
        "    action: PermissionAction,",
        "    is_designated_approver: bool = False,",
        "    is_assigned_vendor: bool = False,",
        ") -> None:",
        '    """Raise ForbiddenError if role lacks permission."""',
        "    if not check_permission(role, action, is_designated_approver, is_assigned_vendor):",
        "        raise ForbiddenError(",
        f'            f"Role \'{{role}}\' is not authorized to perform action \'{{action}}\'"',
        "        )",
        "",
    ])

    with open(PY_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(py_code))
    print(f"Generated {PY_OUTPUT_FILE}")

    # 2. Generate TypeScript permissions.ts
    ts_code = [
        "/**",
        " * AUTO-GENERATED from config/permissions.json. DO NOT EDIT DIRECTLY.",
        " * Single-source RBAC client enforcement per Section 7.3 of MASTER.md.",
        " */",
        "",
        f"export type Role = {' | '.join(repr(r) for r in roles)};",
        "",
        "export type PermissionAction =",
    ]
    for k in permission_keys:
        ts_code.append(f'  | "{k}"')
    ts_code.extend([
        ";",
        "",
        "export interface PermissionContext {",
        "  isDesignatedApprover?: boolean;",
        "  isAssignedVendor?: boolean;",
        "}",
        "",
        "export function hasPermission(",
        "  role: Role,",
        "  action: PermissionAction,",
        "  ctx?: PermissionContext",
        "): boolean {",
        '  if (role === "platform_admin") {',
        '    return action === "platform_console";',
        "  }",
        "",
        '  if (role === "admin") {',
        '    return action !== "platform_console";',
        "  }",
        "",
        "  switch (action) {",
    ])

    for action, rules in matrix.items():
        ts_code.append(f'    case "{action}":')
        conditions = []
        for role, access in rules.items():
            if role in ("description", "admin", "platform_admin"):
                continue
            if access == "yes" or access == "read" or access == "read_masked":
                conditions.append(f'role === "{role}"')
            elif access == "designated_approvers":
                conditions.append(f'(role === "{role}" && !!ctx?.isDesignatedApprover)')
            elif access == "assigned_vendors":
                conditions.append(f'(role === "{role}" && !!ctx?.isAssignedVendor)')

        if conditions:
            ts_code.append(f"      return {' || '.join(conditions)};")
        else:
            ts_code.append("      return false;")
        ts_code.append("")

    ts_code.extend([
        "    default:",
        "      return false;",
        "  }",
        "}",
        "",
    ])

    with open(TS_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(ts_code))
    print(f"Generated {TS_OUTPUT_FILE}")


if __name__ == "__main__":
    generate()
