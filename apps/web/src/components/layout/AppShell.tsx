"use client";

import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  Upload,
  FileCheck2,
  ListFilter,
  CheckSquare,
  Clock,
  CheckCircle,
  Inbox,
  Users,
  ShieldCheck,
  BarChart3,
  ScrollText,
  Bell,
  Settings,
  ChevronDown,
  Search,
  Menu,
  X,
  LogOut,
  Building2,
  Calendar,
  HelpCircle,
  Sparkles,
  ShieldAlert,
} from "lucide-react";
import { Role, hasPermission, PermissionAction } from "@/lib/permissions";
import { authService, UserProfile, ActiveCompany } from "@/lib/auth";

interface NavItem {
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: string | number;
  permission?: PermissionAction;
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const navGroups: NavGroup[] = [
  {
    title: "Overview",
    items: [
      { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
    ],
  },
  {
    title: "Reconcile",
    items: [
      { label: "Uploads", href: "/uploads", icon: Upload, permission: "uploads_reconcile" },
      { label: "Results", href: "/reconciliation/run_01", icon: FileCheck2 },
      { label: "Review Queue", href: "/review", icon: ListFilter, badge: "3" },
    ],
  },
  {
    title: "Follow-up",
    items: [
      { label: "Cases", href: "/followups", icon: CheckSquare },
      { label: "Due Today", href: "/followups/due", icon: Clock, badge: "5" },
      { label: "Approvals", href: "/followups/approvals", icon: CheckCircle, badge: "2" },
      { label: "Inbox", href: "/inbox", icon: Inbox, badge: "4" },
    ],
  },
  {
    title: "Records",
    items: [
      { label: "Vendors", href: "/vendors", icon: Users },
      { label: "Proof Vault", href: "/proof", icon: ShieldCheck },
      { label: "Reports", href: "/reports", icon: BarChart3 },
      { label: "Audit Log", href: "/audit", icon: ScrollText, permission: "audit_view" },
      { label: "Notifications", href: "/notifications", icon: Bell },
    ],
  },
  {
    title: "Settings",
    items: [
      { label: "Company", href: "/settings/company", icon: Building2, permission: "company_settings" },
      { label: "Settings", href: "/settings/rules", icon: Settings, permission: "rules_edit" },
    ],
  },
];

interface AppShellProps {
  children: React.ReactNode;
  userRole?: Role;
  userName?: string;
  companyName?: string;
}

export const AppShell: React.FC<AppShellProps> = ({
  children,
  userRole = "admin",
  userName = "Shreshth Singh",
  companyName = "Acme Retail India Pvt Ltd",
}) => {
  const pathname = usePathname();
  const router = useRouter();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<UserProfile | null>(null);
  const [currentCompany, setCurrentCompany] = useState<ActiveCompany | null>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const user = authService.getUser();
    const comp = authService.getActiveCompany();
    if (user) setCurrentUser(user);
    if (comp) setCurrentCompany(comp);
  }, []);

  const activeRole: Role = (currentUser?.role as Role) || userRole;
  const activeUserName = currentUser?.name || userName;
  const activeCompanyName = currentCompany?.name || companyName;
  const activeGstin = currentCompany?.gstin || "27AABCA1234Z1Z9";
  const isImpersonating = Boolean(currentUser?.is_impersonating);

  // Keyboard navigation shortcuts per Section 9.2:
  // "/" focuses search, "g" then "d" navigates to dashboard, "?" shows shortcuts, Esc closes panels
  useEffect(() => {
    let lastKey = "";
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't trigger when typing in inputs/textareas
      const target = e.target as HTMLElement;
      if (["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)) {
        if (e.key === "Escape") {
          target.blur();
          setSearchOpen(false);
          setShortcutsOpen(false);
        }
        return;
      }

      if (e.key === "/") {
        e.preventDefault();
        setSearchOpen(true);
        setTimeout(() => searchInputRef.current?.focus(), 50);
      } else if (e.key === "?") {
        e.preventDefault();
        setShortcutsOpen((prev) => !prev);
      } else if (e.key === "Escape") {
        setSearchOpen(false);
        setShortcutsOpen(false);
        setMobileOpen(false);
      } else if (e.key === "d" && lastKey === "g") {
        e.preventDefault();
        router.push("/dashboard");
      }
      lastKey = e.key;
      setTimeout(() => {
        if (lastKey === e.key) lastKey = "";
      }, 500);
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [router]);

  return (
    <div className="flex h-screen overflow-hidden bg-surface-bg text-content-text">
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-navy-900/60 backdrop-blur-sm lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar (navy-900 per Section 9.1 & 9.2) */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex flex-col bg-navy-900 text-white transition-all duration-200 lg:static ${
          collapsed ? "w-16" : "w-60"
        } ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}`}
      >
        {/* Workspace Switcher */}
        <div className="flex h-16 items-center justify-between border-b border-white/10 px-4">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-lg bg-blue-600 font-bold text-white shadow-sm">
              17
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-1">
                  <span className="truncate text-xs font-semibold text-white">{activeCompanyName}</span>
                  <ChevronDown className="h-3.5 w-3.5 text-white/60 flex-shrink-0" />
                </div>
                <span className="text-[10px] text-white/50 block truncate">GSTIN: {activeGstin}</span>
              </div>
            )}
          </div>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="hidden text-white/60 hover:text-white lg:block p-1 rounded hover:bg-white/5"
            title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            <Menu className="h-4 w-4" />
          </button>
          <button
            onClick={() => setMobileOpen(false)}
            className="text-white/60 hover:text-white lg:hidden p-1"
            aria-label="Close navigation menu"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation List */}
        <div className="flex-1 overflow-y-auto px-3 py-4 space-y-6 scrollbar-thin">
          {navGroups.map((group) => {
            const visibleItems = group.items.filter((item) => {
              if (!item.permission) return true;
              return hasPermission(activeRole, item.permission);
            });

            if (visibleItems.length === 0) return null;

            return (
              <div key={group.title}>
                {!collapsed && (
                  <div className="px-3 text-[11px] font-semibold uppercase tracking-wider text-white/40 mb-2">
                    {group.title}
                  </div>
                )}
                <nav className="space-y-1">
                  {visibleItems.map((item) => {
                    const isActive = pathname === item.href || pathname.startsWith(`${item.href}/`);
                    const Icon = item.icon;

                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        onClick={() => setMobileOpen(false)}
                        className={`group flex items-center gap-3 rounded-md px-3 py-2 text-xs font-medium transition-colors ${
                          isActive
                            ? "bg-blue-700 text-white font-semibold"
                            : "text-white/70 hover:bg-white/10 hover:text-white"
                        }`}
                        title={collapsed ? item.label : undefined}
                      >
                        <Icon className="h-4 w-4 flex-shrink-0" />
                        {!collapsed && (
                          <div className="flex flex-1 items-center justify-between">
                            <span className="truncate">{item.label}</span>
                            {item.badge && (
                              <span className="ml-2 rounded-full bg-blue-600 px-1.5 py-0.5 text-[10px] font-semibold text-white">
                                {item.badge}
                              </span>
                            )}
                          </div>
                        )}
                      </Link>
                    );
                  })}
                </nav>
              </div>
            );
          })}
        </div>

        {/* User Card at bottom */}
        <div className="border-t border-white/10 p-3">
          <div className="flex items-center gap-3 rounded-lg bg-white/5 p-2">
            <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-blue-600 font-medium text-xs text-white">
              {activeUserName.split(" ").map((n) => n[0]).join("")}
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="truncate text-xs font-medium text-white">{activeUserName}</div>
                <div className="text-[10px] capitalize text-white/50">{activeRole}</div>
              </div>
            )}
            {!collapsed && (
              <button
                onClick={() => authService.logout()}
                className="text-white/40 hover:text-white p-1 rounded"
                title="Sign out"
                aria-label="Sign out"
              >
                <LogOut className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Impersonation Banner (Case A08) */}
        {isImpersonating && (
          <div className="bg-amber-500 text-navy-900 px-4 py-2 text-xs font-semibold flex items-center justify-between border-b border-amber-600 shadow-sm z-20">
            <div className="flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-navy-900 flex-shrink-0" />
              <span>
                <strong>Platform Impersonation (Case A08):</strong>{" "}
                {currentUser?.impersonation_reason || "Administrative review session in read-only mode"}
              </span>
            </div>
            <button
              onClick={() => authService.logout()}
              className="px-2.5 py-1 rounded bg-navy-900 text-white text-[11px] font-bold hover:bg-navy-800 transition-colors"
            >
              Exit Impersonation
            </button>
          </div>
        )}

        {/* Top Bar */}
        <header className="flex h-16 items-center justify-between border-b border-surface-border bg-surface-card px-4 lg:px-6 z-10">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="text-content-muted hover:text-navy-900 lg:hidden p-1.5"
              aria-label="Open navigation menu"
            >
              <Menu className="h-5 w-5" />
            </button>

            {/* Global Search Button */}
            <button
              onClick={() => {
                setSearchOpen(true);
                setTimeout(() => searchInputRef.current?.focus(), 50);
              }}
              className="flex items-center gap-2 rounded-lg border border-surface-border bg-surface-bg px-3 py-1.5 text-xs text-content-muted hover:border-brand-500 hover:text-navy-900 w-44 md:w-64 transition-all"
              aria-label="Search vendor, GSTIN, invoice"
            >
              <Search className="h-3.5 w-3.5 text-content-muted" />
              <span className="truncate">Search vendor, GSTIN, invoice...</span>
              <kbd className="ml-auto hidden rounded bg-surface-card px-1.5 py-0.5 text-[10px] font-mono text-content-muted border border-surface-border md:inline">
                /
              </kbd>
            </button>
          </div>

          <div className="flex items-center gap-3">
            {/* Period Selector */}
            <div className="flex items-center gap-1.5 rounded-lg border border-surface-border bg-surface-bg px-3 py-1.5 text-xs font-medium text-navy-900">
              <Calendar className="h-3.5 w-3.5 text-brand-600" />
              <span>Nov 2026</span>
              <ChevronDown className="h-3 w-3 text-content-muted ml-0.5" />
            </div>

            {/* Notifications Bell */}
            <Link
              href="/notifications"
              className="relative rounded-lg p-2 text-content-muted hover:bg-surface-bg hover:text-navy-900 transition-colors"
              title="Notifications"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
              <span className="absolute top-1.5 right-1.5 flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-status-warn opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-status-warn"></span>
              </span>
            </Link>

            {/* Help / Shortcuts Button */}
            <button
              onClick={() => setShortcutsOpen(true)}
              className="rounded-lg p-2 text-content-muted hover:bg-surface-bg hover:text-navy-900 transition-colors"
              title="Keyboard shortcuts (?)"
              aria-label="Keyboard shortcuts"
            >
              <HelpCircle className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto p-4 md:p-6 lg:p-8">
          <div className="mx-auto max-w-[1440px]">
            {children}
          </div>
        </main>
      </div>

      {/* Global Search Modal */}
      {searchOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 bg-navy-900/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-xl rounded-xl bg-surface-card shadow-2xl border border-surface-border overflow-hidden animate-in fade-in zoom-in-95 duration-100">
            <div className="flex items-center gap-3 px-4 border-b border-surface-border">
              <Search className="w-4 h-4 text-content-muted" />
              <input
                ref={searchInputRef}
                type="text"
                aria-label="Search query"
                placeholder="Search vendors, GSTINs, invoice numbers, cases..."
                className="w-full py-3.5 text-sm outline-none bg-transparent"
              />
              <button
                onClick={() => setSearchOpen(false)}
                className="text-xs text-content-muted hover:text-navy-900 bg-surface-bg px-2 py-1 rounded"
              >
                Esc
              </button>
            </div>
            <div className="p-4 text-xs text-content-muted">
              <div className="font-semibold text-navy-900 mb-2">Quick Navigation</div>
              <div className="space-y-1">
                <Link
                  href="/dashboard"
                  onClick={() => setSearchOpen(false)}
                  className="flex items-center gap-2 p-2 rounded hover:bg-surface-bg text-content-text"
                >
                  <LayoutDashboard className="w-4 h-4 text-brand-600" />
                  Dashboard
                </Link>
                <Link
                  href="/uploads/new"
                  onClick={() => setSearchOpen(false)}
                  className="flex items-center gap-2 p-2 rounded hover:bg-surface-bg text-content-text"
                >
                  <Upload className="w-4 h-4 text-brand-600" />
                  New Upload Wizard
                </Link>
                <Link
                  href="/followups"
                  onClick={() => setSearchOpen(false)}
                  className="flex items-center gap-2 p-2 rounded hover:bg-surface-bg text-content-text"
                >
                  <CheckSquare className="w-4 h-4 text-brand-600" />
                  Follow-up Cases
                </Link>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Keyboard Shortcuts Dialog */}
      {shortcutsOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-navy-900/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-md rounded-xl bg-surface-card p-6 shadow-2xl border border-surface-border">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-brand-600" />
                <h3 className="text-base font-bold text-navy-900">Keyboard Shortcuts</h3>
              </div>
              <button
                onClick={() => setShortcutsOpen(false)}
                className="text-content-muted hover:text-navy-900"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2 text-xs">
              <div className="flex justify-between py-1.5 border-b border-surface-border">
                <span className="text-content-muted">Global Search</span>
                <kbd className="px-2 py-0.5 bg-surface-bg rounded font-mono border border-surface-border">/</kbd>
              </div>
              <div className="flex justify-between py-1.5 border-b border-surface-border">
                <span className="text-content-muted">Go to Dashboard</span>
                <div className="flex gap-1 font-mono">
                  <kbd className="px-1.5 py-0.5 bg-surface-bg rounded border border-surface-border">g</kbd>
                  <kbd className="px-1.5 py-0.5 bg-surface-bg rounded border border-surface-border">d</kbd>
                </div>
              </div>
              <div className="flex justify-between py-1.5 border-b border-surface-border">
                <span className="text-content-muted">Close modal / panel</span>
                <kbd className="px-2 py-0.5 bg-surface-bg rounded font-mono border border-surface-border">Esc</kbd>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-content-muted">Show Shortcuts</span>
                <kbd className="px-2 py-0.5 bg-surface-bg rounded font-mono border border-surface-border">?</kbd>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
