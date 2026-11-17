import React from "react";
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Clock,
  HelpCircle,
  LucideIcon,
} from "lucide-react";

export type StatusType = "ok" | "warn" | "bad" | "idle";

interface StatusPillProps {
  status?: StatusType;
  label: string;
  icon?: LucideIcon;
  size?: "sm" | "md";
  className?: string;
}

const defaultIcons: Record<StatusType, LucideIcon> = {
  ok: CheckCircle2,
  warn: AlertTriangle,
  bad: XCircle,
  idle: Clock,
};

const styles: Record<StatusType, string> = {
  ok: "bg-[#DCFCE7] text-[#16A34A] border-[#BBF7D0]",
  warn: "bg-[#FEF3C7] text-[#D97706] border-[#FDE68A]",
  bad: "bg-[#FEE2E2] text-[#DC2626] border-[#FECACA]",
  idle: "bg-[#F1F5F9] text-[#64748B] border-[#E2E8F0]",
};

export const StatusPill: React.FC<StatusPillProps> = ({
  status = "idle",
  label,
  icon: CustomIcon,
  size = "md",
  className = "",
}) => {
  const Icon = CustomIcon || defaultIcons[status] || HelpCircle;
  const isSm = size === "sm";

  return (
    <span
      className={`inline-flex items-center gap-1.5 font-medium rounded-full border ${styles[status]} ${
        isSm ? "px-2 py-0.5 text-xs" : "px-2.5 py-1 text-xs"
      } ${className}`}
    >
      <Icon className={isSm ? "w-3 h-3 flex-shrink-0" : "w-3.5 h-3.5 flex-shrink-0"} />
      <span className="capitalize">{label}</span>
    </span>
  );
};
