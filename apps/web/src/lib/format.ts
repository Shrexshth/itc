/**
 * Formatting utilities for Indian Currency, Day-First Dates, and Quantities.
 * Strictly adheres to Section 2, 8.0, and 9.1 of MASTER.md.
 */

/**
 * Format money with standard Indian grouping (Lakhs & Crores):
 * e.g., 1234567.89 -> "₹12,34,567.89"
 */
export function formatINR(
  amount: number | string,
  options: { showSymbol?: boolean; decimals?: number } = {}
): string {
  const { showSymbol = true, decimals = 2 } = options;
  const num = typeof amount === "string" ? parseFloat(amount) : amount;
  if (isNaN(num)) return showSymbol ? "₹0.00" : "0.00";

  const isNegative = num < 0;
  const absNum = Math.abs(num);

  const parts = absNum.toFixed(decimals).split(".");
  let intPart = parts[0];
  const decPart = parts.length > 1 ? "." + parts[1] : "";

  // Indian number grouping regex: last 3 digits, then groups of 2
  if (intPart.length > 3) {
    const lastThree = intPart.substring(intPart.length - 3);
    const otherDigits = intPart.substring(0, intPart.length - 3);
    intPart = otherDigits.replace(/\B(?=(\d{2})+(?!\d))/g, ",") + "," + lastThree;
  }

  const sign = isNegative ? "-" : "";
  const symbol = showSymbol ? "₹" : "";
  return `${sign}${symbol}${intPart}${decPart}`;
}

/**
 * Shorthand Indian currency for dashboard cards:
 * e.g., 420000 -> "₹4.2L", 13000000 -> "₹1.3Cr", 45000 -> "₹45K"
 */
export function formatINRShorthand(amount: number | string): {
  display: string;
  exact: string;
} {
  const num = typeof amount === "string" ? parseFloat(amount) : amount;
  if (isNaN(num)) return { display: "₹0", exact: "₹0.00" };

  const exact = formatINR(num);
  const abs = Math.abs(num);
  const sign = num < 0 ? "-" : "";

  let display = "";
  if (abs >= 10000000) {
    display = `${sign}₹${(abs / 10000000).toFixed(1)}Cr`;
  } else if (abs >= 100000) {
    display = `${sign}₹${(abs / 100000).toFixed(1)}L`;
  } else if (abs >= 1000) {
    display = `${sign}₹${(abs / 1000).toFixed(1)}K`;
  } else {
    display = `${sign}₹${abs.toFixed(0)}`;
  }

  // Clean trailing .0 if present
  display = display.replace(".0", "");
  return { display, exact };
}

/**
 * Format date in IST day-first notation: "17 Nov 2026"
 */
export function formatISTDate(
  dateInput: string | Date | null | undefined,
  includeTime = false
): string {
  if (!dateInput) return "—";
  const date = typeof dateInput === "string" ? new Date(dateInput) : dateInput;
  if (isNaN(date.getTime())) return "—";

  const options: Intl.DateTimeFormatOptions = {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    year: "numeric",
    ...(includeTime && {
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }),
  };

  const formatted = new Intl.DateTimeFormat("en-IN", options).format(date);
  return includeTime ? `${formatted} IST` : formatted;
}

/**
 * Relative time with exact IST timestamp fallback
 */
export function formatRelativeTime(dateInput: string | Date): {
  relative: string;
  exact: string;
} {
  const date = typeof dateInput === "string" ? new Date(dateInput) : dateInput;
  const exact = formatISTDate(date, true);
  if (isNaN(date.getTime())) return { relative: "—", exact: "—" };

  const now = new Date();
  const diffMs = date.getTime() - now.getTime();
  const diffSec = Math.round(diffMs / 1000);
  const diffDays = Math.round(diffSec / 86400);

  const rtf = new Intl.RelativeTimeFormat("en", { numeric: "auto" });

  let relative = "";
  if (Math.abs(diffDays) >= 1) {
    relative = rtf.format(diffDays, "day");
  } else {
    const diffHours = Math.round(diffSec / 3600);
    if (Math.abs(diffHours) >= 1) {
      relative = rtf.format(diffHours, "hour");
    } else {
      const diffMins = Math.round(diffSec / 60);
      relative = rtf.format(diffMins, "minute");
    }
  }

  return { relative, exact };
}
