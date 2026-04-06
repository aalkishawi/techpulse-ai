"use client";

import { useState } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Database,
  Globe,
  Layers,
  MoreHorizontal,
  Server,
  Shield,
  Users,
  XCircle,
  Zap,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn, formatDate } from "@/lib/utils";

// ---------- Mock Data ----------
const stats = [
  {
    label: "Total Tenants",
    value: 12,
    icon: <Globe className="h-5 w-5" />,
    color: "text-accent-blue",
    bgColor: "bg-accent-blue/10 border-accent-blue/20",
  },
  {
    label: "Total Users",
    value: 87,
    icon: <Users className="h-5 w-5" />,
    color: "text-purple-400",
    bgColor: "bg-purple-500/10 border-purple-500/20",
  },
  {
    label: "Active Jobs",
    value: 5,
    icon: <Zap className="h-5 w-5" />,
    color: "text-yellow-400",
    bgColor: "bg-yellow-500/10 border-yellow-500/20",
  },
  {
    label: "Items Processed",
    value: "1,247",
    subValue: "342 today / 1,247 this week",
    icon: <Layers className="h-5 w-5" />,
    color: "text-emerald-400",
    bgColor: "bg-emerald-500/10 border-emerald-500/20",
  },
];

const mockTenants = [
  {
    id: "t-1",
    name: "TechPulse AI",
    slug: "techpulse",
    plan: "enterprise" as const,
    users: 24,
    items: 3420,
    created_at: "2025-06-15T00:00:00Z",
    status: "active",
  },
  {
    id: "t-2",
    name: "FutureTech Labs",
    slug: "futuretech",
    plan: "professional" as const,
    users: 12,
    items: 1876,
    created_at: "2025-09-20T00:00:00Z",
    status: "active",
  },
  {
    id: "t-3",
    name: "InnoWatch",
    slug: "innowatch",
    plan: "starter" as const,
    users: 5,
    items: 432,
    created_at: "2026-01-10T00:00:00Z",
    status: "active",
  },
  {
    id: "t-4",
    name: "DataStream Corp",
    slug: "datastream",
    plan: "professional" as const,
    users: 18,
    items: 2140,
    created_at: "2025-11-05T00:00:00Z",
    status: "inactive",
  },
  {
    id: "t-5",
    name: "Quantum Insights",
    slug: "quantuminsights",
    plan: "enterprise" as const,
    users: 28,
    items: 5612,
    created_at: "2025-03-22T00:00:00Z",
    status: "active",
  },
];

const mockUsers = [
  {
    id: "u-1",
    name: "Ashraf Mohammed",
    email: "ashraf@techpulse.ai",
    tenant: "TechPulse AI",
    role: "admin" as const,
    last_login: "2026-04-05T09:15:00Z",
    status: "active",
  },
  {
    id: "u-2",
    name: "Sarah Chen",
    email: "sarah@techpulse.ai",
    tenant: "TechPulse AI",
    role: "editor" as const,
    last_login: "2026-04-04T16:42:00Z",
    status: "active",
  },
  {
    id: "u-3",
    name: "David Park",
    email: "david@futuretech.io",
    tenant: "FutureTech Labs",
    role: "admin" as const,
    last_login: "2026-04-05T08:30:00Z",
    status: "active",
  },
  {
    id: "u-4",
    name: "Emma Rodriguez",
    email: "emma@innowatch.co",
    tenant: "InnoWatch",
    role: "analyst" as const,
    last_login: "2026-04-03T11:20:00Z",
    status: "active",
  },
  {
    id: "u-5",
    name: "Michael Brown",
    email: "michael@datastream.com",
    tenant: "DataStream Corp",
    role: "viewer" as const,
    last_login: "2026-03-15T14:00:00Z",
    status: "inactive",
  },
];

const systemHealth = [
  { name: "API Server", status: "healthy" as const, latency: "42ms" },
  { name: "Worker Queue", status: "healthy" as const, latency: "15ms" },
  { name: "Redis Cache", status: "healthy" as const, latency: "3ms" },
  { name: "PostgreSQL", status: "degraded" as const, latency: "128ms" },
];

const auditLog = [
  {
    id: "al-1",
    timestamp: "2026-04-05T09:15:22Z",
    user: "ashraf@techpulse.ai",
    action: "user.login",
    resource: "auth/session",
    ip: "192.168.1.42",
  },
  {
    id: "al-2",
    timestamp: "2026-04-05T09:12:05Z",
    user: "sarah@techpulse.ai",
    action: "content.publish",
    resource: "content/cnt-1842",
    ip: "10.0.0.15",
  },
  {
    id: "al-3",
    timestamp: "2026-04-05T09:08:33Z",
    user: "system",
    action: "job.complete",
    resource: "jobs/job-892",
    ip: "internal",
  },
  {
    id: "al-4",
    timestamp: "2026-04-05T08:55:12Z",
    user: "david@futuretech.io",
    action: "user.login",
    resource: "auth/session",
    ip: "203.0.113.50",
  },
  {
    id: "al-5",
    timestamp: "2026-04-05T08:42:48Z",
    user: "system",
    action: "alert.send",
    resource: "alerts/alert-456",
    ip: "internal",
  },
  {
    id: "al-6",
    timestamp: "2026-04-05T08:30:15Z",
    user: "ashraf@techpulse.ai",
    action: "settings.update",
    resource: "tenants/t-1/settings",
    ip: "192.168.1.42",
  },
  {
    id: "al-7",
    timestamp: "2026-04-05T08:15:02Z",
    user: "system",
    action: "source.crawl",
    resource: "sources/src-28",
    ip: "internal",
  },
  {
    id: "al-8",
    timestamp: "2026-04-05T07:55:30Z",
    user: "emma@innowatch.co",
    action: "content.generate",
    resource: "content/cnt-1841",
    ip: "172.16.0.8",
  },
];

const planColors: Record<string, "blue" | "purple" | "green"> = {
  starter: "blue",
  professional: "purple",
  enterprise: "green",
};

const roleColors: Record<string, "blue" | "purple" | "green" | "yellow"> = {
  admin: "purple",
  editor: "blue",
  analyst: "green",
  viewer: "yellow",
};

export default function AdminPage() {
  const [tenantStatuses, setTenantStatuses] = useState<Record<string, string>>(
    Object.fromEntries(mockTenants.map((t) => [t.id, t.status]))
  );
  const [userStatuses, setUserStatuses] = useState<Record<string, string>>(
    Object.fromEntries(mockUsers.map((u) => [u.id, u.status]))
  );
  const [auditPage, setAuditPage] = useState(1);

  const toggleTenantStatus = (id: string) => {
    setTenantStatuses((prev) => ({
      ...prev,
      [id]: prev[id] === "active" ? "inactive" : "active",
    }));
  };

  const toggleUserStatus = (id: string) => {
    setUserStatuses((prev) => ({
      ...prev,
      [id]: prev[id] === "active" ? "inactive" : "active",
    }));
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-navy-50">Admin Panel</h2>
        <p className="mt-1 text-sm text-navy-400">System administration and monitoring</p>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-5">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-medium text-navy-400 uppercase tracking-wider">
                    {stat.label}
                  </p>
                  <p className="mt-2 text-2xl font-bold text-navy-50">{stat.value}</p>
                  {stat.subValue && (
                    <p className="mt-1 text-xs text-navy-500">{stat.subValue}</p>
                  )}
                </div>
                <div
                  className={cn(
                    "flex h-10 w-10 items-center justify-center rounded-lg border",
                    stat.bgColor,
                    stat.color
                  )}
                >
                  {stat.icon}
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Tenants Table */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm">
            <Globe className="h-4 w-4 text-accent-blue" />
            Tenants
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-surface-border text-left">
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Name
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Slug
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Plan
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Users
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Items
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Created
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody>
                {mockTenants.map((tenant) => (
                  <tr
                    key={tenant.id}
                    className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                  >
                    <td className="p-4 text-sm font-medium text-navy-100">{tenant.name}</td>
                    <td className="p-4 text-sm text-navy-400 font-mono">{tenant.slug}</td>
                    <td className="p-4">
                      <Badge
                        variant={planColors[tenant.plan]}
                        className="text-[10px] capitalize"
                      >
                        {tenant.plan}
                      </Badge>
                    </td>
                    <td className="p-4 text-sm text-navy-300">{tenant.users}</td>
                    <td className="p-4 text-sm text-navy-300">
                      {tenant.items.toLocaleString()}
                    </td>
                    <td className="p-4 text-sm text-navy-400">
                      {formatDate(tenant.created_at)}
                    </td>
                    <td className="p-4">
                      <button
                        onClick={() => toggleTenantStatus(tenant.id)}
                        className={cn(
                          "relative h-6 w-11 rounded-full transition-colors",
                          tenantStatuses[tenant.id] === "active"
                            ? "bg-accent-emerald"
                            : "bg-surface-lighter"
                        )}
                      >
                        <span
                          className={cn(
                            "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                            tenantStatuses[tenant.id] === "active"
                              ? "left-[22px]"
                              : "left-0.5"
                          )}
                        />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Users Table */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm">
            <Users className="h-4 w-4 text-purple-400" />
            Users
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-surface-border text-left">
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Name
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Email
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Tenant
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Role
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Last Login
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody>
                {mockUsers.map((user) => (
                  <tr
                    key={user.id}
                    className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                  >
                    <td className="p-4">
                      <div className="flex items-center gap-3">
                        <div className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-blue/20 text-xs font-bold text-accent-blue">
                          {user.name
                            .split(" ")
                            .map((n) => n[0])
                            .join("")}
                        </div>
                        <span className="text-sm font-medium text-navy-100">{user.name}</span>
                      </div>
                    </td>
                    <td className="p-4 text-sm text-navy-300">{user.email}</td>
                    <td className="p-4 text-sm text-navy-300">{user.tenant}</td>
                    <td className="p-4">
                      <Badge
                        variant={roleColors[user.role]}
                        className="text-[10px] capitalize"
                      >
                        {user.role}
                      </Badge>
                    </td>
                    <td className="p-4 text-sm text-navy-400">
                      {formatDate(user.last_login, "MMM d, h:mm a")}
                    </td>
                    <td className="p-4">
                      <button
                        onClick={() => toggleUserStatus(user.id)}
                        className={cn(
                          "relative h-6 w-11 rounded-full transition-colors",
                          userStatuses[user.id] === "active"
                            ? "bg-accent-emerald"
                            : "bg-surface-lighter"
                        )}
                      >
                        <span
                          className={cn(
                            "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                            userStatuses[user.id] === "active"
                              ? "left-[22px]"
                              : "left-0.5"
                          )}
                        />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* System Health */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm">
            <Activity className="h-4 w-4 text-emerald-400" />
            System Health
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {systemHealth.map((service) => (
              <div
                key={service.name}
                className={cn(
                  "flex items-center gap-3 rounded-lg border p-4",
                  service.status === "healthy"
                    ? "border-emerald-500/20 bg-emerald-500/5"
                    : service.status === "degraded"
                    ? "border-yellow-500/20 bg-yellow-500/5"
                    : "border-red-500/20 bg-red-500/5"
                )}
              >
                {service.status === "healthy" ? (
                  <CheckCircle2 className="h-5 w-5 text-emerald-400 flex-shrink-0" />
                ) : service.status === "degraded" ? (
                  <AlertTriangle className="h-5 w-5 text-yellow-400 flex-shrink-0" />
                ) : (
                  <XCircle className="h-5 w-5 text-red-400 flex-shrink-0" />
                )}
                <div>
                  <p className="text-sm font-medium text-navy-100">{service.name}</p>
                  <p className="text-xs text-navy-400">{service.latency}</p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Audit Log */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm">
            <Shield className="h-4 w-4 text-navy-400" />
            Audit Log
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-surface-border text-left">
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Timestamp
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    User
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Action
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Resource
                  </th>
                  <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    IP Address
                  </th>
                </tr>
              </thead>
              <tbody>
                {auditLog.map((entry) => (
                  <tr
                    key={entry.id}
                    className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                  >
                    <td className="p-4 text-xs text-navy-400 font-mono whitespace-nowrap">
                      {formatDate(entry.timestamp, "MMM d, HH:mm:ss")}
                    </td>
                    <td className="p-4 text-sm text-navy-300">{entry.user}</td>
                    <td className="p-4">
                      <Badge variant="default" className="text-[10px] font-mono">
                        {entry.action}
                      </Badge>
                    </td>
                    <td className="p-4 text-sm text-navy-400 font-mono">{entry.resource}</td>
                    <td className="p-4 text-sm text-navy-500 font-mono">{entry.ip}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {/* Pagination */}
          <div className="flex items-center justify-between border-t border-surface-border p-4">
            <p className="text-xs text-navy-500">
              Showing {auditLog.length} of 1,247 entries
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={auditPage === 1}
                onClick={() => setAuditPage((p) => Math.max(1, p - 1))}
              >
                Previous
              </Button>
              <span className="text-sm text-navy-300">Page {auditPage}</span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setAuditPage((p) => p + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
