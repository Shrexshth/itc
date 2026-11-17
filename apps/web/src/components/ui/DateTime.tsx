import React from "react";
import { formatISTDate, formatRelativeTime } from "@/lib/format";

interface DateTimeProps {
  date: string | Date | null | undefined;
  relative?: boolean;
  includeTime?: boolean;
  className?: string;
}

export const DateTime: React.FC<DateTimeProps> = ({
  date,
  relative = false,
  includeTime = false,
  className = "",
}) => {
  if (!date) return <span className="text-content-muted">—</span>;

  if (relative) {
    const { relative: relText, exact } = formatRelativeTime(date);
    return (
      <span
        title={exact}
        className={`text-sm cursor-help hover:text-navy-900 transition-colors ${className}`}
      >
        {relText}
      </span>
    );
  }

  const formatted = formatISTDate(date, includeTime);
  return (
    <span className={`text-sm tabular-nums ${className}`}>
      {formatted}
    </span>
  );
};
