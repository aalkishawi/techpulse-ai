"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Bell,
  BellOff,
  Check,
  CheckCheck,
  ChevronDown,
  ChevronUp,
  Clock,
  FileText,
  Flame,
  Info,
  Inbox,
  Loader2,
  Settings,
  Zap,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn, formatRelativeDate } from "@/lib/utils";
import { axiosInstance as api } from "@/lib/api";

// ---------- Mock Data (fallback) ----------
const mockNotifications = [
  {
    id: "n-1",
    type: "breakthrough" as const,
    severity: "critical" as const,
    title: "Critical Breakthrough: Post-Quantum Cryptography Standards Finalized",
    message:
      "NIST has officially finalized its post-quantum cryptography standards, marking a pivotal moment in cybersecurity. CRYSTALS-Kyber has been selected as the primary key encapsulation mechanism, while CRYSTALS-Dilithium serves as the main digital signature scheme. This affects all organizations relying on traditional RSA and ECC encryption. Immediate assessment of cryptographic assets is recommended.",
    is_read: false,
    created_at: "2026-04-05T08:30:00Z",
    action_url: "/studio/1",
  },
  {
    id: "n-2",
    type: "breakthrough" as const,
    severity: "high" as const,
    title: "High-Score Item: GPT-5 Reasoning Benchmark Results",
    message:
      "A new intelligence item has been scored at 92/100. GPT-5 has achieved human-level performance on the ARC reasoning benchmark, representing a significant milestone in artificial general intelligence research. Content generation has been automatically triggered for this item.",
    is_read: false,
    created_at: "2026-04-04T16:45:00Z",
    action_url: "/studio/2",
  },
  {
    id: "n-3",
    type: "digest" as const,
    severity: "medium" as const,
    title: "Weekly Digest: April 1-5 Technology Intelligence Summary",
    message:
      "Your weekly intelligence digest is ready. This week: 127 items analyzed, 42 content pieces generated, 8 high-scoring breakthroughs detected. Top categories: AI & ML (35%), Cybersecurity (22%), Biotech (18%). Average breakthrough score: 67.4 (+2.8 from last week).",
    is_read: false,
    created_at: "2026-04-04T08:00:00Z",
    action_url: "/analytics",
  },
  {
    id: "n-4",
    type: "system" as const,
    severity: "low" as const,
    title: "Content Generation Complete: Solid-State Battery Report",
    message:
      'Content generation for "Solid-State Batteries: The Road to 500 Wh/kg" has been completed. A blog post and research brief are now available for review in the Content Studio.',
    is_read: true,
    created_at: "2026-04-03T14:20:00Z",
    action_url: "/studio/5",
  },
  {
    id: "n-5",
    type: "breakthrough" as const,
    severity: "high" as const,
    title: "New Breakthrough: CRISPR Gene Therapy Phase 3 Success",
    message:
      "CRISPR-based gene therapy has successfully completed Phase 3 clinical trials for sickle cell disease, showing a 94% cure rate. This represents the most significant gene therapy milestone to date and could revolutionize treatment for genetic disorders.",
    is_read: true,
    created_at: "2026-04-03T11:15:00Z",
    action_url: "/studio/3",
  },
  {
    id: "n-6",
    type: "system" as const,
    severity: "low" as const,
    title: "Source Crawler: 3 New Sources Added",
    message:
      "The automated source crawler has discovered and added 3 new high-quality sources: MIT Technology Review AI Section, Nature Quantum Information, and IEEE Spectrum Robotics. These sources will be included in future intelligence gathering cycles.",
    is_read: true,
    created_at: "2026-04-02T19:00:00Z",
    action_url: "/research",
  },
  {
    id: "n-7",
    type: "digest" as const,
    severity: "medium" as const,
    title: "Monthly Report: March 2026 Intelligence Overview",
    message:
      "Your March 2026 intelligence report is ready. Total items analyzed: 512. Content generated: 189. Top breakthrough: Room-temperature superconductor replication (score: 96). Most active category: AI & ML with 178 items.",
    is_read: true,
    created_at: "2026-04-01T08:00:00Z",
    action_url: "/analytics",
  },
  {
    id: "n-8",
    type: "system" as const,
    severity: "medium" as const,
    title: "Database Performance Advisory",
    message:
      "PostgreSQL response times have increased to 128ms (above the 100ms threshold). The operations team has been notified and is investigating. Current system performance remains within acceptable parameters but may be degraded for batch operations.",
    is_read: true,
    created_at: "2026-03-31T22:45:00Z",
    action_url: "/admin",
  },
];

type FilterTab = "all" | "breakthroughs" | "digests" | "system";

const filterTabs: { id: FilterTab; label: string; icon: React.ReactNode }[] = [
  { id: "all", label: "All", icon: <Bell className="h-4 w-4" /> },
  { id: "breakthroughs", label: "Breakthroughs", icon: <Zap className="h-4 w-4" /> },
  { id: "digests", label: "Digests", icon: <FileText className="h-4 w-4" /> },
  { id: "system", label: "System", icon: <Settings className="h-4 w-4" /> },
];

const severityConfig = {
  critical: {
    icon: <Flame className="h-4 w-4" />,
    color: "text-red-400",
    bgColor: "bg-red-500/10",
    borderColor: "border-red-500/30",
    label: "Critical",
  },
  high: {
    icon: <AlertTriangle className="h-4 w-4" />,
    color: "text-orange-400",
    bgColor: "bg-orange-500/10",
    borderColor: "border-orange-500/30",
    label: "High",
  },
  medium: {
    icon: <Info className="h-4 w-4" />,
    color: "text-yellow-400",
    bgColor: "bg-yellow-500/10",
    borderColor: "border-yellow-500/30",
    label: "Medium",
  },
  low: {
    icon: <Clock className="h-4 w-4" />,
    color: "text-gray-400",
    bgColor: "bg-gray-500/10",
    borderColor: "border-gray-500/30",
    label: "Low",
  },
};

const typeFilterMap: Record<FilterTab, string | null> = {
  all: null,
  breakthroughs: "breakthrough",
  digests: "digest",
  system: "system",
};

export default function InboxPage() {
  const queryClient = useQueryClient();
  const [activeFilter, setActiveFilter] = useState<FilterTab>("all");
  const [notifications, setNotifications] = useState(mockNotifications);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  // Fetch alerts from API
  const { data: alertsData, isLoading } = useQuery({
    queryKey: ["inbox-alerts"],
    queryFn: () => api.get("/api/v1/alerts").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch unread count
  const { data: unreadData } = useQuery({
    queryKey: ["alerts-unread-count"],
    queryFn: () => api.get("/api/v1/alerts/unread-count").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Mark-read mutation
  const markReadMutation = useMutation({
    mutationFn: (ids: string[]) => api.post("/api/v1/alerts/mark-read", { ids }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["inbox-alerts"] });
      queryClient.invalidateQueries({ queryKey: ["alerts-unread-count"] });
    },
  });

  // Sync API data into local state when available
  useEffect(() => {
    const apiItems = alertsData?.items ?? alertsData?.results ?? (Array.isArray(alertsData) ? alertsData : null);
    if (apiItems && apiItems.length > 0) {
      setNotifications(apiItems);
    }
  }, [alertsData]);

  const filteredNotifications = notifications.filter((n: any) => {
    const typeFilter = typeFilterMap[activeFilter];
    if (typeFilter && n.type !== typeFilter) return false;
    return true;
  });

  const unreadCount = unreadData?.count ?? notifications.filter((n: any) => !n.is_read).length;

  const markAsRead = (id: string) => {
    // Optimistic local update
    setNotifications((prev) =>
      prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
    );
    // Fire API call
    markReadMutation.mutate([id]);
  };

  const markAllRead = () => {
    const unreadIds = notifications.filter((n) => !n.is_read).map((n) => n.id);
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    if (unreadIds.length > 0) {
      markReadMutation.mutate(unreadIds);
    }
  };

  const toggleExpand = (id: string) => {
    setExpandedId((prev) => (prev === id ? null : id));
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-navy-50">Inbox</h2>
          <p className="mt-1 text-sm text-navy-400">
            {unreadCount > 0
              ? `${unreadCount} unread notification${unreadCount > 1 ? "s" : ""}`
              : "All caught up"}
          </p>
        </div>
        {unreadCount > 0 && (
          <Button variant="secondary" size="sm" onClick={markAllRead}>
            <CheckCheck className="h-3.5 w-3.5" />
            Mark All Read
          </Button>
        )}
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-1 rounded-lg border border-surface-border bg-surface p-1">
        {filterTabs.map((tab) => {
          const tabCount = notifications.filter((n: any) => {
            const typeFilter = typeFilterMap[tab.id];
            if (typeFilter && n.type !== typeFilter) return false;
            return !n.is_read;
          }).length;

          return (
            <button
              key={tab.id}
              onClick={() => setActiveFilter(tab.id)}
              className={cn(
                "flex items-center gap-2 rounded-md px-4 py-2 text-sm font-medium transition-all",
                activeFilter === tab.id
                  ? "bg-accent-blue text-white shadow-md"
                  : "text-navy-300 hover:text-navy-100 hover:bg-surface-light"
              )}
            >
              {tab.icon}
              {tab.label}
              {tabCount > 0 && (
                <span
                  className={cn(
                    "ml-1 flex h-5 min-w-[20px] items-center justify-center rounded-full px-1 text-[10px] font-bold",
                    activeFilter === tab.id
                      ? "bg-white/20 text-white"
                      : "bg-red-500/20 text-red-400"
                  )}
                >
                  {tabCount}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Notification List */}
      {isLoading ? (
        <div className="flex items-center justify-center py-16">
          <Loader2 className="h-8 w-8 animate-spin text-accent-blue" />
          <span className="ml-3 text-sm text-navy-400">Loading notifications...</span>
        </div>
      ) : filteredNotifications.length > 0 ? (
        <div className="space-y-3">
          {filteredNotifications.map((notification) => {
            const severity = severityConfig[notification.severity];
            const isExpanded = expandedId === notification.id;

            return (
              <Card
                key={notification.id}
                className={cn(
                  "transition-all cursor-pointer",
                  !notification.is_read && "border-l-2",
                  !notification.is_read &&
                    notification.severity === "critical" &&
                    "border-l-red-500",
                  !notification.is_read &&
                    notification.severity === "high" &&
                    "border-l-orange-500",
                  !notification.is_read &&
                    notification.severity === "medium" &&
                    "border-l-yellow-500",
                  !notification.is_read &&
                    notification.severity === "low" &&
                    "border-l-gray-500"
                )}
              >
                <CardContent className="p-4">
                  <div
                    className="flex items-start gap-3"
                    onClick={() => toggleExpand(notification.id)}
                  >
                    {/* Severity Icon */}
                    <div
                      className={cn(
                        "mt-0.5 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg border",
                        severity.bgColor,
                        severity.borderColor,
                        severity.color
                      )}
                    >
                      {severity.icon}
                    </div>

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <h3
                          className={cn(
                            "text-sm font-medium truncate",
                            notification.is_read ? "text-navy-300" : "text-navy-50"
                          )}
                        >
                          {notification.title}
                        </h3>
                        {!notification.is_read && (
                          <div className="h-2 w-2 rounded-full bg-accent-blue flex-shrink-0" />
                        )}
                      </div>

                      {!isExpanded && (
                        <p className="text-xs text-navy-400 truncate">
                          {notification.message}
                        </p>
                      )}

                      {isExpanded && (
                        <div className="mt-2 space-y-3">
                          <p className="text-sm text-navy-300 leading-relaxed">
                            {notification.message}
                          </p>
                          <div className="flex items-center gap-2">
                            {!notification.is_read && (
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  markAsRead(notification.id);
                                }}
                              >
                                <Check className="h-3.5 w-3.5" />
                                Mark as Read
                              </Button>
                            )}
                            {notification.action_url && (
                              <Button
                                variant="secondary"
                                size="sm"
                                onClick={(e) => e.stopPropagation()}
                              >
                                View Details
                              </Button>
                            )}
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Timestamp & Expand */}
                    <div className="flex flex-col items-end gap-1 flex-shrink-0">
                      <span className="text-xs text-navy-500 whitespace-nowrap">
                        {formatRelativeDate(notification.created_at)}
                      </span>
                      <Badge variant={notification.severity === "critical" ? "red" : notification.severity === "high" ? "yellow" : "gray"} className="text-[10px]">
                        {severity.label}
                      </Badge>
                      {isExpanded ? (
                        <ChevronUp className="h-4 w-4 text-navy-500 mt-1" />
                      ) : (
                        <ChevronDown className="h-4 w-4 text-navy-500 mt-1" />
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      ) : (
        /* Empty State */
        <div className="flex flex-col items-center justify-center py-20">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-surface-light mb-4">
            <BellOff className="h-8 w-8 text-navy-600" />
          </div>
          <p className="text-sm font-medium text-navy-300">No notifications</p>
          <p className="mt-1 text-xs text-navy-500">
            {activeFilter !== "all"
              ? "No notifications in this category"
              : "You're all caught up! New notifications will appear here."}
          </p>
        </div>
      )}
    </div>
  );
}
