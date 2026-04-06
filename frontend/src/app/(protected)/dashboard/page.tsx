"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Zap,
  FileText,
  Clock,
  AlertTriangle,
  Upload,
  Link2,
  Microscope,
  TrendingUp,
  BarChart3,
  Bell,
  ArrowRight,
  ExternalLink,
  Loader2,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ScoreBadge } from "@/components/ui/score-badge";
import { axiosInstance as api } from "@/lib/api";

// Mock data for dashboard (used as fallback)
const breakthroughFeed = [
  {
    id: "1",
    title: "GPT-5 Architecture Leak Reveals Multi-Modal Reasoning Engine",
    source: "ArXiv",
    score: 94,
    time: "12m ago",
    categories: ["AI/ML", "LLM"],
  },
  {
    id: "2",
    title: "Quantum Error Correction Breakthrough at Room Temperature",
    source: "Nature",
    score: 89,
    time: "1h ago",
    categories: ["Quantum", "Physics"],
  },
  {
    id: "3",
    title: "Novel CRISPR Variant Enables In-Vivo Gene Editing in Neurons",
    source: "Science",
    score: 82,
    time: "2h ago",
    categories: ["Biotech", "Genomics"],
  },
  {
    id: "4",
    title: "SpaceX Raptor 4 Engine Achieves Record Specific Impulse",
    source: "SpaceNews",
    score: 71,
    time: "3h ago",
    categories: ["Space", "Propulsion"],
  },
  {
    id: "5",
    title: "Solid-State Battery Density Surpasses 500 Wh/kg Milestone",
    source: "IEEE Spectrum",
    score: 78,
    time: "4h ago",
    categories: ["Energy", "Materials"],
  },
];

const recentAnalyses = [
  {
    id: "1",
    title: "AI Infrastructure Trends Q1 2026",
    type: "Research Brief",
    status: "completed",
    date: "2h ago",
  },
  {
    id: "2",
    title: "Quantum Computing Market Analysis",
    type: "Blog Post",
    status: "review",
    date: "5h ago",
  },
  {
    id: "3",
    title: "Biotech Funding Landscape Update",
    type: "Newsletter",
    status: "draft",
    date: "1d ago",
  },
];

const queueJobs = [
  {
    id: "1",
    title: "Generating: AI Ethics Report Summary",
    progress: 72,
    status: "processing",
  },
  {
    id: "2",
    title: "Queued: Semiconductor Supply Chain Brief",
    progress: 0,
    status: "queued",
  },
  {
    id: "3",
    title: "Queued: Space Economy LinkedIn Post",
    progress: 0,
    status: "queued",
  },
];

const alerts = [
  {
    id: "1",
    title: "Critical breakthrough detected",
    message: "Score 94 - GPT-5 architecture details",
    severity: "critical",
  },
  {
    id: "2",
    title: "Watchlist match",
    message: "Quantum computing keyword triggered",
    severity: "high",
  },
  {
    id: "3",
    title: "Content ready",
    message: "3 outputs awaiting review",
    severity: "medium",
  },
];

export default function DashboardPage() {
  // Fetch research status for stats
  const { data: statusData, isLoading: statusLoading } = useQuery({
    queryKey: ["research-status"],
    queryFn: () => api.get("/api/v1/research/status").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch breakthrough feed
  const { data: intelligenceData, isLoading: feedLoading } = useQuery({
    queryKey: ["intelligence-feed"],
    queryFn: () => api.get("/api/v1/intelligence", { params: { page: 1, page_size: 5 } }).then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch alerts
  const { data: alertsData, isLoading: alertsLoading } = useQuery({
    queryKey: ["dashboard-alerts"],
    queryFn: () => api.get("/api/v1/alerts", { params: { page: 1, page_size: 5 } }).then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch job queue
  const { data: jobsData, isLoading: jobsLoading } = useQuery({
    queryKey: ["dashboard-jobs"],
    queryFn: () => api.get("/api/v1/ingest/jobs", { params: { page: 1, page_size: 5 } }).then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Derive display data with mock fallbacks
  const feedItems = intelligenceData?.items ?? intelligenceData?.results ?? breakthroughFeed;
  const alertItems = alertsData?.items ?? alertsData?.results ?? alerts;
  const jobItems = jobsData?.items ?? jobsData?.results ?? queueJobs;

  // Stats from API or fallback
  const stats = statusData
    ? {
        itemsAnalyzed: String(statusData.items_analyzed ?? statusData.total_items ?? "1,284"),
        contentGenerated: String(statusData.content_generated ?? statusData.total_content ?? "342"),
        alertsWeek: String(statusData.alerts_this_week ?? statusData.total_alerts ?? "27"),
        avgScore: String(statusData.avg_score ?? statusData.average_score ?? "64.2"),
      }
    : { itemsAnalyzed: "1,284", contentGenerated: "342", alertsWeek: "27", avgScore: "64.2" };

  const isLoading = statusLoading || feedLoading || alertsLoading || jobsLoading;

  return (
    <div className="space-y-6">
      {/* Stats row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Items Analyzed"
          value={stats.itemsAnalyzed}
          change="+12%"
          positive
          icon={<BarChart3 className="h-5 w-5 text-accent-blue" />}
          loading={statusLoading}
        />
        <StatCard
          label="Content Generated"
          value={stats.contentGenerated}
          change="+8%"
          positive
          icon={<FileText className="h-5 w-5 text-accent-emerald" />}
          loading={statusLoading}
        />
        <StatCard
          label="Alerts This Week"
          value={stats.alertsWeek}
          change="+3"
          positive={false}
          icon={<Bell className="h-5 w-5 text-yellow-400" />}
          loading={statusLoading}
        />
        <StatCard
          label="Avg. Breakthrough Score"
          value={stats.avgScore}
          change="+2.1"
          positive
          icon={<TrendingUp className="h-5 w-5 text-purple-400" />}
          loading={statusLoading}
        />
      </div>

      {/* Quick Actions */}
      <div className="flex flex-wrap items-center gap-3">
        <Link href="/analyze">
          <Button variant="primary" className="gap-2">
            <Upload className="h-4 w-4" />
            Upload Content
          </Button>
        </Link>
        <Link href="/analyze">
          <Button variant="secondary" className="gap-2">
            <Link2 className="h-4 w-4" />
            Submit URL
          </Button>
        </Link>
        <Link href="/research">
          <Button variant="secondary" className="gap-2">
            <Microscope className="h-4 w-4" />
            Start Research
          </Button>
        </Link>
      </div>

      {/* Main grid */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* Breakthrough Feed - takes 2 cols */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Zap className="h-5 w-5 text-accent-blue" />
                <CardTitle>Breakthrough Feed</CardTitle>
              </div>
              <Link href="/inbox">
                <Button variant="ghost" size="sm" className="gap-1 text-xs">
                  View All <ArrowRight className="h-3 w-3" />
                </Button>
              </Link>
            </div>
            <CardDescription>Latest high-impact technology signals</CardDescription>
          </CardHeader>
          <CardContent>
            {feedLoading ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin text-accent-blue" />
                <span className="ml-2 text-sm text-navy-400">Loading feed...</span>
              </div>
            ) : (
            <div className="space-y-3">
              {feedItems.map((item: any) => (
                <Link
                  key={item.id}
                  href={item.source_url ? item.source_url : `/studio/${item.id}`}
                  target={item.source_url ? "_blank" : undefined}
                  className="flex items-start gap-3 rounded-lg border border-surface-border/50 bg-surface-light/50 p-3 transition-colors hover:bg-surface-light hover:border-accent-blue/30 cursor-pointer"
                >
                  <ScoreBadge score={item.score ?? item.breakthrough_score ?? item.overall_score ?? 0} size="md" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-navy-50 leading-snug">
                      {item.title}
                    </p>
                    <div className="mt-1.5 flex items-center gap-2 flex-wrap">
                      <span className="text-xs text-navy-400">{item.source ?? item.source_name ?? ""}</span>
                      <span className="text-navy-600">|</span>
                      <span className="text-xs text-navy-400">{item.time ?? item.created_at ?? ""}</span>
                      {(item.categories ?? item.tags ?? []).map((cat: string) => (
                        <Badge key={cat} variant="blue" className="text-[10px] px-1.5 py-0">
                          {cat}
                        </Badge>
                      ))}
                    </div>
                  </div>
                  <ExternalLink className="h-3.5 w-3.5 text-navy-400 flex-shrink-0 mt-1" />
                </Link>
              ))}
            </div>
            )}
          </CardContent>
        </Card>

        {/* Right column */}
        <div className="space-y-6">
          {/* Alert Summary */}
          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-5 w-5 text-yellow-400" />
                <CardTitle>Alert Summary</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              {alertsLoading ? (
                <div className="flex items-center justify-center py-6">
                  <Loader2 className="h-5 w-5 animate-spin text-yellow-400" />
                </div>
              ) : (
              <div className="space-y-3">
                {alertItems.map((alert: any) => (
                  <div
                    key={alert.id}
                    className="flex items-start gap-3 rounded-lg p-2"
                  >
                    <div
                      className={`mt-1 h-2 w-2 flex-shrink-0 rounded-full ${
                        alert.severity === "critical"
                          ? "bg-red-500"
                          : alert.severity === "high"
                          ? "bg-yellow-500"
                          : "bg-blue-500"
                      }`}
                    />
                    <div>
                      <p className="text-sm font-medium text-navy-100">
                        {alert.title}
                      </p>
                      <p className="text-xs text-navy-400">{alert.message}</p>
                    </div>
                  </div>
                ))}
              </div>
              )}
            </CardContent>
          </Card>

          {/* Generation Queue */}
          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <Clock className="h-5 w-5 text-accent-blue" />
                <CardTitle>Generation Queue</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              {jobsLoading ? (
                <div className="flex items-center justify-center py-6">
                  <Loader2 className="h-5 w-5 animate-spin text-accent-blue" />
                </div>
              ) : (
              <div className="space-y-4">
                {jobItems.map((job: any) => (
                  <div key={job.id} className="space-y-2">
                    <div className="flex items-center justify-between">
                      <p className="text-xs text-navy-200 truncate max-w-[200px]">
                        {job.title ?? job.name ?? `Job ${job.id}`}
                      </p>
                      <Badge
                        variant={
                          job.status === "processing" ? "blue" : "yellow"
                        }
                        className="text-[10px]"
                      >
                        {job.status}
                      </Badge>
                    </div>
                    <Progress value={job.progress ?? 0} size="sm" />
                  </div>
                ))}
              </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Recent Analyses */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-accent-emerald" />
              <CardTitle>Recent Analyses</CardTitle>
            </div>
            <Link href="/studio">
              <Button variant="ghost" size="sm" className="gap-1 text-xs">
                View All <ArrowRight className="h-3 w-3" />
              </Button>
            </Link>
          </div>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-surface-border text-left">
                  <th className="pb-3 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Title
                  </th>
                  <th className="pb-3 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="pb-3 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="pb-3 text-xs font-medium text-navy-400 uppercase tracking-wider">
                    Date
                  </th>
                </tr>
              </thead>
              <tbody>
                {recentAnalyses.map((analysis) => (
                  <tr
                    key={analysis.id}
                    className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                  >
                    <td className="py-3 text-sm text-navy-100">
                      {analysis.title}
                    </td>
                    <td className="py-3">
                      <Badge variant="blue" className="text-[10px]">
                        {analysis.type}
                      </Badge>
                    </td>
                    <td className="py-3">
                      <Badge
                        variant={
                          analysis.status === "completed"
                            ? "green"
                            : analysis.status === "review"
                            ? "yellow"
                            : "gray"
                        }
                        className="text-[10px] capitalize"
                      >
                        {analysis.status}
                      </Badge>
                    </td>
                    <td className="py-3 text-xs text-navy-400">
                      {analysis.date}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function StatCard({
  label,
  value,
  change,
  positive,
  icon,
  loading,
}: {
  label: string;
  value: string;
  change: string;
  positive: boolean;
  icon: React.ReactNode;
  loading?: boolean;
}) {
  return (
    <Card>
      <CardContent className="p-5">
        <div className="flex items-center justify-between">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-surface-light">
            {icon}
          </div>
          <span
            className={`text-xs font-medium ${
              positive ? "text-accent-emerald" : "text-yellow-400"
            }`}
          >
            {change}
          </span>
        </div>
        <div className="mt-3">
          {loading ? (
            <div className="h-8 w-20 animate-pulse rounded bg-surface-light" />
          ) : (
            <p className="text-2xl font-bold text-navy-50">{value}</p>
          )}
          <p className="text-xs text-navy-400">{label}</p>
        </div>
      </CardContent>
    </Card>
  );
}
