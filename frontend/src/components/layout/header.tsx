"use client";

import { useState } from "react";
import { usePathname } from "next/navigation";
import {
  Bell,
  Search,
  User,
  Settings,
  LogOut,
  ChevronDown,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const pageTitles: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/inbox": "Inbox",
  "/analyze": "Analyze",
  "/studio": "Content Studio",
  "/research": "Research Mode",
  "/publishing": "Publishing",
  "/analytics": "Analytics",
  "/settings": "Settings",
  "/admin": "Admin",
};

export function Header() {
  const pathname = usePathname();
  const [searchOpen, setSearchOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);

  const pageTitle =
    Object.entries(pageTitles).find(([path]) =>
      pathname.startsWith(path)
    )?.[1] || "TechPulse AI";

  return (
    <header className="flex h-16 items-center justify-between border-b border-surface-border bg-surface px-6">
      {/* Page title */}
      <div>
        <h1 className="text-lg font-semibold text-navy-50">{pageTitle}</h1>
      </div>

      {/* Right section */}
      <div className="flex items-center gap-2">
        {/* Search */}
        <div className="relative">
          {searchOpen ? (
            <div className="flex items-center gap-2">
              <input
                autoFocus
                type="text"
                placeholder="Search intelligence, content..."
                className="h-9 w-64 rounded-lg border border-surface-border bg-surface-light px-3 text-sm text-navy-50 placeholder:text-navy-400 focus:border-accent-blue focus:outline-none focus:ring-1 focus:ring-accent-blue"
                onBlur={() => setSearchOpen(false)}
                onKeyDown={(e) => e.key === "Escape" && setSearchOpen(false)}
              />
            </div>
          ) : (
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setSearchOpen(true)}
            >
              <Search className="h-5 w-5" />
            </Button>
          )}
        </div>

        {/* Notifications */}
        <div className="relative">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => {
              setNotifOpen(!notifOpen);
              setUserOpen(false);
            }}
            className="relative"
          >
            <Bell className="h-5 w-5" />
            <span className="absolute right-1.5 top-1.5 flex h-4 w-4 items-center justify-center rounded-full bg-red-500 text-[10px] font-bold text-white">
              3
            </span>
          </Button>

          {notifOpen && (
            <div className="absolute right-0 top-full mt-2 w-80 rounded-xl border border-surface-border bg-surface-light shadow-2xl shadow-black/30">
              <div className="border-b border-surface-border p-3">
                <h3 className="text-sm font-semibold text-navy-50">
                  Notifications
                </h3>
              </div>
              <div className="max-h-80 overflow-y-auto">
                {[
                  {
                    title: "New breakthrough detected",
                    message: "Quantum computing milestone scored 92",
                    time: "2m ago",
                    type: "breakthrough" as const,
                  },
                  {
                    title: "Content ready for review",
                    message: "3 blog posts generated and ready",
                    time: "15m ago",
                    type: "content_ready" as const,
                  },
                  {
                    title: "Monitor triggered",
                    message: "AI regulation keyword match found",
                    time: "1h ago",
                    type: "trend" as const,
                  },
                ].map((notif, i) => (
                  <div
                    key={i}
                    className="border-b border-surface-border/50 p-3 transition-colors hover:bg-surface-lighter"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1">
                        <p className="text-sm font-medium text-navy-100">
                          {notif.title}
                        </p>
                        <p className="mt-0.5 text-xs text-navy-400">
                          {notif.message}
                        </p>
                      </div>
                      <span className="text-[10px] text-navy-500 whitespace-nowrap">
                        {notif.time}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
              <div className="p-2">
                <a href="/inbox" className="block w-full rounded-lg py-2 text-center text-xs font-medium text-accent-blue hover:bg-accent-blue/10">
                  View all notifications
                </a>
              </div>
            </div>
          )}
        </div>

        {/* User avatar dropdown */}
        <div className="relative">
          <button
            onClick={() => {
              setUserOpen(!userOpen);
              setNotifOpen(false);
            }}
            className="flex items-center gap-2 rounded-lg px-2 py-1.5 transition-colors hover:bg-surface-light"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-blue/20">
              <User className="h-4 w-4 text-accent-blue" />
            </div>
            <ChevronDown className="h-3.5 w-3.5 text-navy-400" />
          </button>

          {userOpen && (
            <div className="absolute right-0 top-full mt-2 w-56 rounded-xl border border-surface-border bg-surface-light shadow-2xl shadow-black/30">
              <div className="border-b border-surface-border p-3">
                <p className="text-sm font-medium text-navy-50">Admin User</p>
                <p className="text-xs text-navy-400">admin@fortress.io</p>
              </div>
              <div className="p-1">
                <a href="/settings" className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-navy-200 hover:bg-surface-lighter hover:text-navy-50">
                  <User className="h-4 w-4" />
                  Profile
                </a>
                <a href="/settings" className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-navy-200 hover:bg-surface-lighter hover:text-navy-50">
                  <Settings className="h-4 w-4" />
                  Settings
                </a>
                <div className="my-1 border-t border-surface-border" />
                <button
                  onClick={() => {
                    localStorage.removeItem("access_token");
                    localStorage.removeItem("refresh_token");
                    window.location.href = "/login";
                  }}
                  className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-red-400 hover:bg-red-500/10"
                >
                  <LogOut className="h-4 w-4" />
                  Sign Out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
