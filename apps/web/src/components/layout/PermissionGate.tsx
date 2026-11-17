import React from "react";
import { Role, PermissionAction, PermissionContext, hasPermission } from "@/lib/permissions";

interface PermissionGateProps {
  role?: Role;
  action: PermissionAction;
  context?: PermissionContext;
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

export const PermissionGate: React.FC<PermissionGateProps> = ({
  role = "admin",
  action,
  context,
  children,
  fallback = null,
}) => {
  const allowed = hasPermission(role, action, context);
  if (!allowed) return <>{fallback}</>;
  return <>{children}</>;
};
