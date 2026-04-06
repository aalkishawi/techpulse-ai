"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  Bell,
  Brain,
  Database,
  FileText,
  Layers,
  Loader2,
  TrendingUp,
  Zap,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ScoreBadge } from "@/components/ui/score-badge";
import { cn, formatDate } from "@/lib/utils";
import { axiosInstance as api } from "@/lib/api";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

// ---------- Mock Data ----------
const mockOverviewStats = [
  {
    label: "Items Analyzed",
    value: "2,847",
    change: 12.5,
    trend: "up" as const,
    icon: <Layers className="h-5 w-5" />,
    color: "text-accent-blue",
    bgColor: "bg-accent-blue/10 border-accent-blue/20",
  },
  {
    label: "Content Generated",
    value: "1,234",
    change: 8.2,
    trend: "up" as const,
    icon: <FileText className="h-5 w-5" />,
    color: "text-emerald-400",
    bgColor: "bg-emerald-500/10 border-emerald-500/20",
  },
  {
    label: "Alerts Sent",
    value: "186",
    change: -3.1,
    trend: "down" as const,
    icon: <Bell className="h-5 w-5" />,
    color: "text-yellow-400",
    bgColor: "bg-yellow-500/10 border-yellow-500/20",
  },
  {
    label: "Avg Score",
    value: "67.4",
    change: 2.8,
    trend: "up" as const,
    icon: <TrendingUp className="h-5 w-5" />,
    color: "text-purple-400",
    bgColor: "bg-purple-500/10 border-purple-500/20",
  },
];

// Generate last 30 days of mock data
const generateTimeSeriesData = () => {
  const data = [];
  const now = new Date("2026-04-05");
  for (let i = 29; i >= 0; i--) {
    const date = new Date(now);
    date.setDate(date.getDate() - i);
    data.push({
      date: date.toLocaleDateString("en-US", { month: "short", day: "numeric" }),
      items: Math.floor(Math.random() * 80) + 40,
      content: Math.floor(Math.random() * 40) + 15,
    });
  }
  return data;
};

const timeSeriesData = generateTimeSeriesData();

const contentByType = [
  { type: "Blog", count: 342, fill: "#3B82F6" },
  { type: "LinkedIn", count: 218, fill: "#A855F7" },
  { type: "Newsletter", count: 156, fill: "#10B981" },
  { type: "Summary", count: 284, fill: "#EAB308" },
  { type: "Research Brief", count: 134, fill: "#EF4444" },
  { type: "Video Package", count: 100, fill: "#6B7280" },
];

const categoryDistribution = [
  { name: "AI & ML", value: 35, fill: "#3B82F6" },
  { name: "Cybersecurity", value: 18, fill: "#EF4444" },
  { name: "Biotech", value: 15, fill: "#10B981" },
  { name: "Quantum", value: 12, fill: "#A855F7" },
  { name: "Energy", value: 10, fill: "#EAB308" },
  { name: "Other", value: 10, fill: "#6B7280" },
];

const mockTopBreakthroughs = [
  {
    id: "tb-1",
    title: "NIST Finalizes Post-Quantum Cryptography Standards",
    score: 95,
    category: "Cybersecurity",
    date: "2026-04-03",
  },
  {
    id: "tb-2",
    title: "GPT-5 Achieves Human-Level Reasoning on ARC Benchmark",
    score: 92,
    category: "AI & ML",
    date: "2026-04-02",
  },
  {
    id: "tb-3",
    title: "Solid-State Battery Achieves 500 Wh/kg Energy Density",
    score: 90,
    category: "Energy",
    date: "2026-04-01",
  },
  {
    id: "tb-4",
    title: "CRISPR Gene Therapy Cures Sickle Cell in Phase 3 Trial",
    score: 89,
    category: "Biotech",
    date: "2026-03-31",
  },
  {
    id: "tb-5",
    title: "IBM Unveils 1,000-Qubit Quantum Processor",
    score: 88,
    category: "Quantum",
    date: "2026-03-30",
  },
  {
    id: "tb-6",
    title: "SpaceX Raptor 4 Engine Achieves Record Specific Impulse",
    score: 86,
    category: "Space",
    date: "2026-03-29",
  },
  {
    id: "tb-7",
    title: "Meta Open-Sources 400B Parameter Multimodal Model",
    score: 85,
    category: "AI & ML",
    date: "2026-03-28",
  },
  {
    id: "tb-8",
    title: "Room-Temperature Superconductor Replicated in Three Labs",
    score: 84,
    category: "Materials",
    date: "2026-03-27",
  },
  {
    id: "tb-9",
    title: "Autonomous Vehicle Fleet Completes 1M Miles Zero Incidents",
    score: 82,
    category: "Robotics",
    date: "2026-03-26",
  },
  {
    id: "tb-10",
    title: "Nuclear Fusion Reactor Achieves Net Energy Gain for 24 Hours",
    score: 81,
    category: "Energy",
    date: "2026-03-25",
  },
];

const usageData = [
  { label: "API Calls", used: 8420, quota: 10000, unit: "calls" },
  { label: "Tokens Consumed", used: 2100000, quota: 5000000, unit: "tokens" },
  { label: "Storage Used", used: 3.2, quota: 10, unit: "GB" },
];

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="rounded-lg border border-surface-border bg-surface p-3 shadow-xl shadow-black/20">
        <p className="text-xs font-medium text-navy-200 mb-1">{label}</p>
        {payload.map((entry: any, i: number) => (
          <p key={i} className="text-xs" style={{ color: entry.color }}>
            {entry.name}: {entry.value.toLocaleString()}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function AnalyticsPage() {
  // Fetch admin stats
  const { data: adminData, isLoading: statsLoading } = useQuery({
    queryKey: ["admin-stats"],
    queryFn: () => api.get("/api/v1/admin/stats").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch top breakthroughs
  const { data: breakthroughsData, isLoading: breakthroughsLoading } = useQuery({
    queryKey: ["top-breakthroughs"],
    queryFn: () =>
      api
        .get("/api/v1/intelligence", { params: { page: 1, page_size: 10, min_score: 50 } })
        .then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Build stats from API or fallback
  const overviewStats = adminData
    ? [
        {
          label: "Items Analyzed",
          value: String(adminData.items_analyzed ?? adminData.total_items ?? "2,847"),
          change: adminData.items_change ?? 12.5,
          trend: (adminData.items_trend ?? "up") as "up" | "down",
          icon: <Layers className="h-5 w-5" />,
          color: "text-accent-blue",
          bgColor: "bg-accent-blue/10 border-accent-blue/20",
        },
        {
          label: "Content Generated",
          value: String(adminData.content_generated ?? adminData.total_content ?? "1,234"),
          change: adminData.content_change ?? 8.2,
          trend: (adminData.content_trend ?? "up") as "up" | "down",
          icon: <FileText className="h-5 w-5" />,
          color: "text-emerald-400",
          bgColor: "bg-emerald-500/10 border-emerald-500/20",
        },
        {
          label: "Alerts Sent",
          value: String(adminData.alerts_sent ?? adminData.total_alerts ?? "186"),
          change: adminData.alerts_change ?? -3.1,
          trend: (adminData.alerts_trend ?? "down") as "up" | "down",
          icon: <Bell className="h-5 w-5" />,
          color: "text-yellow-400",
          bgColor: "bg-yellow-500/10 border-yellow-500/20",
        },
        {
          label: "Avg Score",
          value: String(adminData.avg_score ?? adminData.average_score ?? "67.4"),
          change: adminData.score_change ?? 2.8,
          trend: (adminData.score_trend ?? "up") as "up" | "down",
          icon: <TrendingUp className="h-5 w-5" />,
          color: "text-purple-400",
          bgColor: "bg-purple-500/10 border-purple-500/20",
        },
      ]
    : mockOverviewStats;

  const topBreakthroughs =
    breakthroughsData?.items ?? breakthroughsData?.results ?? mockTopBreakthroughs;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-navy-50">Analytics</h2>
        <p className="mt-1 text-sm text-navy-400">
          Platform usage metrics and intelligence insights
        </p>
      </div>

      {/* Stats Row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {overviewStats.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-5">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-medium text-navy-400 uppercase tracking-wider">
                    {stat.label}
                  </p>
                  {statsLoading ? (
                    <div className="mt-2 h-8 w-20 animate-pulse rounded bg-surface-light" />
                  ) : (
                    <p className="mt-2 text-2xl font-bold text-navy-50">{stat.value}</p>
                  )}
                  <div className="mt-1 flex items-center gap-1">
                    {stat.trend === "up" ? (
                      <ArrowUpRight className="h-3.5 w-3.5 text-emerald-400" />
                    ) : (
                      <ArrowDownRight className="h-3.5 w-3.5 text-red-400" />
                    )}
                    <span
                      className={cn(
                        "text-xs font-medium",
                        stat.trend === "up" ? "text-emerald-400" : "text-red-400"
                      )}
                    >
                      {Math.abs(stat.change)}%
                    </span>
                    <span className="text-xs text-navy-500">vs last month</span>
                  </div>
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

      {/* Charts Row */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        {/* Area Chart - Items Analyzed Over Time */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Activity className="h-4 w-4 text-accent-blue" />
              Items Analyzed Over Time
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeSeriesData}>
                  <defs>
                    <linearGradient id="colorItems" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorContent" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10B981" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis
                    dataKey="date"
                    stroke="#475569"
                    fontSize={11}
                    tickLine={false}
                    interval={4}
                  />
                  <YAxis stroke="#475569" fontSize={11} tickLine={false} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend
                    wrapperStyle={{ fontSize: "12px", color: "#94A3B8" }}
                  />
                  <Area
                    type="monotone"
                    dataKey="items"
                    name="Items Analyzed"
                    stroke="#3B82F6"
                    fill="url(#colorItems)"
                    strokeWidth={2}
                  />
                  <Area
                    type="monotone"
                    dataKey="content"
                    name="Content Generated"
                    stroke="#10B981"
                    fill="url(#colorContent)"
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Bar Chart - Content by Type */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <BarChart3 className="h-4 w-4 text-emerald-400" />
              Content by Type
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={contentByType} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" horizontal={false} />
                  <XAxis type="number" stroke="#475569" fontSize={11} tickLine={false} />
                  <YAxis
                    type="category"
                    dataKey="type"
                    stroke="#475569"
                    fontSize={11}
                    tickLine={false}
                    width={100}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="count" name="Count" radius={[0, 4, 4, 0]}>
                    {contentByType.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Pie Chart + Top Breakthroughs */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* Pie Chart */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Brain className="h-4 w-4 text-purple-400" />
              Categories Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={categoryDistribution}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={90}
                    paddingAngle={3}
                    dataKey="value"
                  >
                    {categoryDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Pie>
                  <Tooltip content={<CustomTooltip />} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-2 grid grid-cols-2 gap-2">
              {categoryDistribution.map((cat) => (
                <div key={cat.name} className="flex items-center gap-2">
                  <div
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: cat.fill }}
                  />
                  <span className="text-xs text-navy-300">{cat.name}</span>
                  <span className="ml-auto text-xs font-medium text-navy-400">{cat.value}%</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Top Breakthroughs */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Zap className="h-4 w-4 text-yellow-400" />
              Top Breakthroughs This Month
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-surface-border text-left">
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      #
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Title
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Score
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Category
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Date
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {breakthroughsLoading ? (
                    <tr>
                      <td colSpan={5} className="p-8 text-center">
                        <Loader2 className="mx-auto h-6 w-6 animate-spin text-accent-blue" />
                        <span className="mt-2 block text-sm text-navy-400">Loading breakthroughs...</span>
                      </td>
                    </tr>
                  ) : (
                    topBreakthroughs.map((item: any, i: number) => (
                      <tr
                        key={item.id}
                        className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                      >
                        <td className="p-4 text-sm font-medium text-navy-500">{i + 1}</td>
                        <td className="p-4 text-sm font-medium text-navy-100 max-w-xs truncate">
                          {item.title}
                        </td>
                        <td className="p-4">
                          <ScoreBadge score={item.score ?? item.breakthrough_score ?? 0} size="sm" />
                        </td>
                        <td className="p-4">
                          <Badge variant="default" className="text-[10px]">
                            {item.category ?? item.categories?.[0] ?? "N/A"}
                          </Badge>
                        </td>
                        <td className="p-4 text-sm text-navy-400">{item.date ?? item.created_at ?? ""}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Usage Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm">
            <Database className="h-4 w-4 text-navy-400" />
            Usage & Quotas
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {usageData.map((item) => {
              const percentage = (item.used / item.quota) * 100;
              const formattedUsed =
                item.unit === "tokens"
                  ? `${(item.used / 1000000).toFixed(1)}M`
                  : item.unit === "GB"
                  ? `${item.used} GB`
                  : item.used.toLocaleString();
              const formattedQuota =
                item.unit === "tokens"
                  ? `${(item.quota / 1000000).toFixed(0)}M`
                  : item.unit === "GB"
                  ? `${item.quota} GB`
                  : item.quota.toLocaleString();

              return (
                <div key={item.label} className="space-y-3">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-navy-200">{item.label}</p>
                    <p className="text-xs text-navy-400">
                      {formattedUsed} / {formattedQuota}
                    </p>
                  </div>
                  <Progress value={percentage} size="md" />
                  <p className="text-xs text-navy-500">{Math.round(percentage)}% used</p>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
