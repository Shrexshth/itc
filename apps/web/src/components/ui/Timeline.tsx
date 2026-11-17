import React from "react";
import { LucideIcon, CheckCircle2, MessageSquare, AlertCircle, Phone, Clock, FileText } from "lucide-react";
import { formatISTDate } from "@/lib/format";

export interface TimelineEvent {
  id: string;
  type: string;
  title: string;
  description?: string;
  timestamp: string | Date;
  actor?: string;
  actorType?: "system" | "user" | "vendor" | "ai";
  icon?: LucideIcon;
  badge?: string;
}

interface TimelineProps {
  events: TimelineEvent[];
  className?: string;
}

export const Timeline: React.FC<TimelineProps> = ({ events, className = "" }) => {
  const getEventIcon = (type: string): LucideIcon => {
    switch (type) {
      case "message_sent":
      case "message_received":
        return MessageSquare;
      case "call_made":
        return Phone;
      case "promise_made":
      case "resolved":
        return CheckCircle2;
      case "dispute":
      case "escalated":
        return AlertCircle;
      case "upload":
        return FileText;
      default:
        return Clock;
    }
  };

  return (
    <div className={`relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-surface-border ${className}`}>
      {events.map((evt) => {
        const Icon = evt.icon || getEventIcon(evt.type);
        return (
          <div key={evt.id} className="relative group">
            <div className="absolute -left-6 mt-1 flex h-5 w-5 items-center justify-center rounded-full bg-brand-50 border border-brand-500 text-brand-600 group-hover:scale-110 transition-transform">
              <Icon className="h-3 w-3" />
            </div>
            <div className="rounded-lg bg-surface-card border border-surface-border p-3 shadow-2xs">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-navy-900">{evt.title}</span>
                <span className="text-[10px] text-content-muted tabular-nums">
                  {formatISTDate(evt.timestamp, true)}
                </span>
              </div>
              {evt.description && (
                <p className="text-xs text-content-muted mt-1 leading-relaxed">
                  {evt.description}
                </p>
              )}
              {evt.actor && (
                <div className="mt-2 flex items-center gap-2">
                  <span className="text-[10px] text-content-muted">
                    By <span className="font-semibold text-content-text">{evt.actor}</span>
                  </span>
                  {evt.badge && (
                    <span className="rounded bg-surface-bg px-1.5 py-0.5 text-[9px] font-semibold text-brand-700 border border-brand-100">
                      {evt.badge}
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};
