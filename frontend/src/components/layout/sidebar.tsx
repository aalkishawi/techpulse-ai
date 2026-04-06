"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Inbox,
  Search,
  PenSquare,
  Microscope,
  Send,
  BarChart3,
  Settings,
  ShieldCheck,
  ChevronLeft,
  ChevronRight,
  Zap,
  LogOut,
  User,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

const navItems = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { label: "Inbox", href: "/inbox", icon: Inbox },
  { label: "Analyze", href: "/analyze", icon: Search },
  { label: "Content Studio", href: "/studio", icon: PenSquare },
  { label: "Research Mode", href: "/research", icon: Microscope },
  { label: "Publishing", href: "/publishing", icon: Send },
  { label: "Analytics", href: "/analytics", icon: BarChart3 },
];

const bottomNavItems = [
  { label: "Settings", href: "/settings", icon: Settings },
  { label: "Admin", href: "/admin", icon: ShieldCheck },
];

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
}

export function Sidebar({ collapsed, onToggle }: SidebarProps) {
  const pathname = usePathname();
  const [showUserMenu, setShowUserMenu] = useState(false);

  const isActive = (href: string) => {
    if (href === "/dashboard") return pathname === "/dashboard";
    return pathname.startsWith(href);
  };

  return (
    <aside
      className={cn(
        "flex h-screen flex-col border-r border-surface-border bg-surface transition-all duration-300",
        collapsed ? "w-[68px]" : "w-[240px]"
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center border-b border-surface-border px-4">
        <Link href="/dashboard" className="flex items-center gap-3 overflow-hidden">
          <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-lg bg-accent-blue/20">
            <Zap className="h-5 w-5 text-accent-blue" />
          </div>
          {!collapsed && (
            <div className="flex flex-col overflow-hidden">
              <span className="truncate text-sm font-bold text-navy-50">
                TechPulse AI
              </span>
              <span className="truncate text-[10px] text-navy-400">
                Fortress NetGuard
              </span>
            </div>
          )}
        </Link>
      </div>

      {/* Main nav */}
      <nav className="flex-1 space-y-1 overflow-y-auto p-3">
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-200",
                active
                  ? "bg-accent-blue/15 text-accent-blue shadow-sm"
                  : "text-navy-300 hover:bg-surface-light hover:text-navy-100"
              )}
              title={collapsed ? item.label : undefined}
            >
              <Icon
                className={cn(
                  "h-5 w-5 flex-shrink-0",
                  active ? "text-accent-blue" : "text-navy-400"
                )}
              />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Bottom section */}
      <div className="space-y-1 border-t border-surface-border p-3">
        {bottomNavItems.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-200",
                active
                  ? "bg-accent-blue/15 text-accent-blue"
                  : "text-navy-300 hover:bg-surface-light hover:text-navy-100"
              )}
              title={collapsed ? item.label : undefined}
            >
              <Icon
                className={cn(
                  "h-5 w-5 flex-shrink-0",
                  active ? "text-accent-blue" : "text-navy-400"
                )}
              />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </Link>
          );
        })}

        {/* User menu */}
        <div className="relative pt-2">
          <button
            onClick={() => setShowUserMenu(!showUserMenu)}
            className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-navy-300 transition-colors hover:bg-surface-light hover:text-navy-100"
          >
            <div className="flex h-7 w-7 flex-shrink-0 items-center justify-center rounded-full bg-accent-blue/20">
              <User className="h-4 w-4 text-accent-blue" />
            </div>
            {!collapsed && (
              <div className="flex flex-col items-start overflow-hidden">
                <span className="truncate text-xs font-medium text-navy-100">
                  Admin User
                </span>
                <span className="truncate text-[10px] text-navy-400">
                  admin@fortress.io
                </span>
              </div>
            )}
          </button>

          {showUserMenu && (
            <div className="absolute bottom-full left-0 mb-2 w-48 rounded-lg border border-surface-border bg-surface-light p-1 shadow-xl">
              <Link
                href="/settings/profile"
                className="flex items-center gap-2 rounded-md px-3 py-2 text-sm text-navy-200 hover:bg-surface-lighter hover:text-navy-50"
                onClick={() => setShowUserMenu(false)}
              >
                <User className="h-4 w-4" />
                Profile
              </Link>
              <button
                onClick={() => {
                  localStorage.removeItem("access_token");
                  localStorage.removeItem("refresh_token");
                  window.location.href = "/login";
                }}
                className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm text-red-400 hover:bg-red-500/10"
              >
                <LogOut className="h-4 w-4" />
                Sign Out
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Collapse toggle */}
      <div className="border-t border-surface-border p-2">
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={onToggle}
          className="mx-auto flex"
        >
          {collapsed ? (
            <ChevronRight className="h-4 w-4" />
          ) : (
            <ChevronLeft className="h-4 w-4" />
          )}
        </Button>
      </div>
    </aside>
  );
}
