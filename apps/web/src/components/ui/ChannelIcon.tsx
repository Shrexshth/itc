import React from "react";
import { MessageSquare, Mail, PhoneCall, Link2 } from "lucide-react";

export type ChannelType = "whatsapp" | "email" | "voice" | "call" | "link";

interface ChannelIconProps {
  channel: ChannelType | string;
  size?: "sm" | "md" | "lg";
  className?: string;
  showLabel?: boolean;
}

export const ChannelIcon: React.FC<ChannelIconProps> = ({
  channel,
  size = "md",
  className = "",
  showLabel = false,
}) => {
  const norm = channel.toLowerCase();
  let Icon = MessageSquare;
  let label = "WhatsApp";
  let color = "text-status-ok bg-status-ok/10";

  if (norm === "email") {
    Icon = Mail;
    label = "Email";
    color = "text-brand-600 bg-brand-50";
  } else if (norm === "voice" || norm === "call") {
    Icon = PhoneCall;
    label = "Voice Call";
    color = "text-brand-500 bg-brand-100/50";
  } else if (norm === "link") {
    Icon = Link2;
    label = "Vendor Link";
    color = "text-navy-900 bg-surface-border/50";
  }

  const iconSizes = {
    sm: "w-3.5 h-3.5",
    md: "w-4 h-4",
    lg: "w-5 h-5",
  };

  const containerSizes = {
    sm: "p-1 rounded",
    md: "p-1.5 rounded-md",
    lg: "p-2 rounded-lg",
  };

  return (
    <div className={`inline-flex items-center gap-1.5 ${className}`}>
      <span className={`${containerSizes[size]} ${color} inline-flex items-center justify-center flex-shrink-0`}>
        <Icon className={iconSizes[size]} />
      </span>
      {showLabel && <span className="text-xs font-medium capitalize">{label}</span>}
    </div>
  );
};
