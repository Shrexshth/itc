import React from "react";
import { ArrowUpRight, ArrowDownRight, LucideIcon } from "lucide-react";
import { Money } from "./Money";

interface StatCardProps {
  title: string;
  value: number | string;
  isCurrency?: boolean;
  shorthand?: boolean;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: {
    value: number;
    isPositiveGood?: boolean;
    label?: string;
  };
  className?: string;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  isCurrency = false,
  shorthand = true,
  subtitle,
  icon: Icon,
  trend,
  className = "",
}) => {
  return (
    <div
      className={`rounded-lg bg-surface-card p-5 border border-surface-border shadow-sm flex flex-col justify-between ${className}`}
    >
      <div className="flex items-center justify-between text-content-muted mb-2">
        <span className="text-xs font-semibold uppercase tracking-wider">{title}</span>
        {Icon && (
          <div className="w-8 h-8 rounded-md bg-brand-50 text-brand-600 flex items-center justify-center">
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>

      <div className="flex items-baseline gap-2 my-1">
        {isCurrency ? (
          <Money
            amount={value}
            shorthand={shorthand}
            className="text-2xl lg:text-3xl font-bold text-navy-900"
          />
        ) : (
          <span className="text-2xl lg:text-3xl font-bold text-navy-900 tabular-nums">
            {value}
          </span>
        )}
      </div>

      {(subtitle || trend) && (
        <div className="mt-2 flex items-center gap-2 text-xs">
          {trend && (
            <span
              className={`inline-flex items-center font-medium ${
                trend.value >= 0
                  ? trend.isPositiveGood !== false
                    ? "text-status-ok"
                    : "text-status-bad"
                  : trend.isPositiveGood !== false
                  ? "text-status-bad"
                  : "text-status-ok"
              }`}
            >
              {trend.value >= 0 ? (
                <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" />
              ) : (
                <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />
              )}
              {Math.abs(trend.value)}%
            </span>
          )}
          {subtitle && <span className="text-content-muted truncate">{subtitle}</span>}
        </div>
      )}
    </div>
  );
};
