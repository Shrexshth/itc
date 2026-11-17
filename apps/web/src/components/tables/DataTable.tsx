"use client";

import React, { useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  ArrowUpDown,
  Download,
  Filter,
} from "lucide-react";

export interface ColumnDef<T> {
  key: string;
  header: string;
  render?: (row: T) => React.ReactNode;
  sortable?: boolean;
  className?: string;
}

interface DataTableProps<T> {
  columns: ColumnDef<T>[];
  data: T[];
  keyField: keyof T;
  isLoading?: boolean;
  emptyState?: React.ReactNode;
  onRowClick?: (row: T) => void;
  selectable?: boolean;
  selectedIds?: (string | number)[];
  onSelectionChange?: (ids: (string | number)[]) => void;
  pagination?: {
    currentPage: number;
    totalPages: number;
    pageSize: number;
    totalCount: number;
    onPageChange: (page: number) => void;
  };
  actions?: React.ReactNode;
}

export function DataTable<T extends Record<string, any>>({
  columns,
  data,
  keyField,
  isLoading = false,
  emptyState,
  onRowClick,
  selectable = false,
  selectedIds = [],
  onSelectionChange,
  pagination,
  actions,
}: DataTableProps<T>) {
  const [selected, setSelected] = useState<Set<string | number>>(new Set(selectedIds));

  const toggleSelectAll = () => {
    if (selected.size === data.length) {
      setSelected(new Set());
      onSelectionChange?.([]);
    } else {
      const allIds = new Set(data.map((item) => item[keyField]));
      setSelected(allIds);
      onSelectionChange?.(Array.from(allIds));
    }
  };

  const toggleSelectRow = (id: string | number, e: React.SyntheticEvent) => {
    e.stopPropagation();
    const next = new Set(selected);
    if (next.has(id)) {
      next.delete(id);
    } else {
      next.add(id);
    }
    setSelected(next);
    onSelectionChange?.(Array.from(next));
  };

  return (
    <div className="rounded-xl border border-surface-border bg-surface-card shadow-sm overflow-hidden flex flex-col">
      {/* Table Actions Header */}
      {actions && (
        <div className="p-4 border-b border-surface-border flex items-center justify-between gap-4 flex-wrap bg-surface-card">
          {actions}
        </div>
      )}

      {/* Table Body */}
      <div className="overflow-x-auto relative">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-brand-50/70 border-b border-surface-border sticky top-0 z-10 text-content-muted uppercase tracking-wider font-semibold">
            <tr>
              {selectable && (
                <th className="p-3 w-10 text-center">
                  <input
                    type="checkbox"
                    aria-label="Select all rows"
                    checked={data.length > 0 && selected.size === data.length}
                    onChange={toggleSelectAll}
                    className="rounded border-surface-border text-brand-600 focus:ring-brand-600 h-3.5 w-3.5"
                  />
                </th>
              )}
              {columns.map((col) => (
                <th
                  key={col.key}
                  className={`p-3 text-[11px] ${col.className || ""}`}
                >
                  <div className="flex items-center gap-1.5 cursor-default select-none">
                    <span>{col.header}</span>
                    {col.sortable && <ArrowUpDown className="w-3 h-3 text-content-muted/60" />}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-border">
            {isLoading ? (
              <tr>
                <td
                  colSpan={columns.length + (selectable ? 1 : 0)}
                  className="p-8 text-center text-content-muted"
                >
                  <div className="inline-block animate-spin h-5 w-5 border-2 border-brand-600 border-t-transparent rounded-full mb-2" />
                  <p className="text-xs">Loading records...</p>
                </td>
              </tr>
            ) : data.length === 0 ? (
              <tr>
                <td
                  colSpan={columns.length + (selectable ? 1 : 0)}
                  className="p-8 text-center"
                >
                  {emptyState || <p className="text-xs text-content-muted">No records found.</p>}
                </td>
              </tr>
            ) : (
              data.map((row) => {
                const id = row[keyField];
                const isSelected = selected.has(id);

                return (
                  <tr
                    key={String(id)}
                    onClick={() => onRowClick?.(row)}
                    className={`transition-colors hover:bg-brand-50/50 ${
                      onRowClick ? "cursor-pointer" : ""
                    } ${isSelected ? "bg-brand-100/40" : ""}`}
                  >
                    {selectable && (
                      <td className="p-3 text-center">
                        <input
                          type="checkbox"
                          aria-label={`Select row ${String(id)}`}
                          checked={isSelected}
                          onChange={(e) => toggleSelectRow(id, e)}
                          className="rounded border-surface-border text-brand-600 focus:ring-brand-600 h-3.5 w-3.5"
                        />
                      </td>
                    )}
                    {columns.map((col) => (
                      <td
                        key={col.key}
                        className={`p-3 text-content-text ${col.className || ""}`}
                      >
                        {col.render ? col.render(row) : String(row[col.key] ?? "—")}
                      </td>
                    ))}
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      {pagination && (
        <div className="p-3 border-t border-surface-border flex items-center justify-between text-xs text-content-muted bg-surface-bg/40">
          <div>
            Showing{" "}
            <span className="font-semibold text-navy-900">
              {Math.min((pagination.currentPage - 1) * pagination.pageSize + 1, pagination.totalCount)}
            </span>{" "}
            to{" "}
            <span className="font-semibold text-navy-900">
              {Math.min(pagination.currentPage * pagination.pageSize, pagination.totalCount)}
            </span>{" "}
            of <span className="font-semibold text-navy-900">{pagination.totalCount}</span> entries
          </div>

          <div className="flex items-center gap-1.5">
            <button
              onClick={() => pagination.onPageChange(pagination.currentPage - 1)}
              disabled={pagination.currentPage <= 1}
              className="p-1 rounded border border-surface-border bg-surface-card text-content-muted hover:bg-surface-bg disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="px-2 py-0.5 font-medium text-navy-900">
              Page {pagination.currentPage} of {pagination.totalPages || 1}
            </span>
            <button
              onClick={() => pagination.onPageChange(pagination.currentPage + 1)}
              disabled={pagination.currentPage >= pagination.totalPages}
              className="p-1 rounded border border-surface-border bg-surface-card text-content-muted hover:bg-surface-bg disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
