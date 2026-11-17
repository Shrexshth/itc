import React from "react";
import { formatINR, formatINRShorthand } from "@/lib/format";

interface MoneyProps {
  amount: number | string;
  shorthand?: boolean;
  className?: string;
  showSymbol?: boolean;
  decimals?: number;
}

export const Money: React.FC<MoneyProps> = ({
  amount,
  shorthand = false,
  className = "",
  showSymbol = true,
  decimals = 2,
}) => {
  if (shorthand) {
    const { display, exact } = formatINRShorthand(amount);
    return (
      <span
        title={exact}
        className={`tabular-nums font-semibold tracking-tight cursor-help ${className}`}
      >
        {display}
      </span>
    );
  }

  const formatted = formatINR(amount, { showSymbol, decimals });
  return (
    <span className={`tabular-nums font-medium ${className}`}>
      {formatted}
    </span>
  );
};
