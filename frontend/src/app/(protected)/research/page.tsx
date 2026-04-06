"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Microscope,
  Activity,
  Eye,
  Globe,
  Radio,
  Plus,
  RefreshCw,
  ChevronRight,
  TrendingUp,
  AlertCircle,
  Zap,
  Sparkles,
  ExternalLink,
  MoreHorizontal,
  Pause,
  Play,
  Loader2,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ScoreBadge } from "@/components/ui/score-badge";
import { cn } from "@/lib/utils";
import { axiosInstance as api } from "@/lib/api";

// Mock fallback data
const mockMonitors = [
  {
    id: "1",
    name: "AI/ML Breakthroughs",
    type: "keyword",
    status: "active",
    lastTriggered: "12m ago",
    triggerCount: 47,
  },
  {
    id: "2",
    name: "Quantum Computing",
    type: "category",
    status: "active",
    lastTriggered: "1h ago",
    triggerCount: 23,
  },
  {
    id: "3",
    name: "OpenAI Competitor Watch",
    type: "competitor",
    status: "active",
    lastTriggered: "3h ago",
    triggerCount: 15,
  },
  {
    id: "4",
    name: "Biotech Regulations",
    type: "keyword",
    status: "paused",
    lastTriggered: "2d ago",
    triggerCount: 8,
  },
];

const mockWatchlists = [
  {
    id: "1",
    name: "Priority Tech Sectors",
    keywords: ["AI", "quantum", "biotech", "energy storage"],
    itemCount: 142,
    isActive: true,
  },
  {
    id: "2",
    name: "Competitor Intelligence",
    keywords: ["OpenAI", "Anthropic", "Google DeepMind", "Meta AI"],
    itemCount: 89,
    isActive: true,
  },
  {
    id: "3",
    name: "Emerging Markets",
    keywords: ["space economy", "AR/VR", "autonomous vehicles"],
    itemCount: 56,
    isActive: false,
  },
];

const mockSources = [
  {
    id: "1",
    name: "ArXiv AI Papers",
    type: "rss",
    category: "Academic",
    lastCrawled: "5m ago",
    isActive: true,
  },
  {
    id: "2",
    name: "Nature Tech",
    type: "rss",
    category: "Journal",
    lastCrawled: "15m ago",
    isActive: true,
  },
  {
    id: "3",
    name: "Hacker News",
    type: "website",
    category: "Community",
    lastCrawled: "2m ago",
    isActive: true,
  },
  {
    id: "4",
    name: "IEEE Spectrum",
    type: "rss",
    category: "Publication",
    lastCrawled: "30m ago",
    isActive: true,
  },
  {
    id: "5",
    name: "TechCrunch AI",
    type: "rss",
    category: "News",
    lastCrawled: "10m ago",
    isActive: true,
  },
  {
    id: "6",
    name: "GitHub Trending",
    type: "api",
    category: "Code",
    lastCrawled: "1h ago",
    isActive: false,
  },
];

const mockSignalFeed = [
  {
    id: "1",
    title: "Unusual spike in transformer architecture papers",
    source: "ArXiv",
    signalType: "trend",
    score: 87,
    summary:
      "3x increase in submissions related to efficient attention mechanisms over the past 48 hours.",
    detectedAt: "10m ago",
  },
  {
    id: "2",
    title: "Major quantum computing patent filing by IBM",
    source: "USPTO",
    signalType: "breakthrough",
    score: 92,
    summary:
      "IBM files patent for novel topological qubit design with error rates below threshold.",
    detectedAt: "45m ago",
  },
  {
    id: "3",
    title: "Anomalous funding pattern in synthetic biology",
    source: "Crunchbase",
    signalType: "anomaly",
    score: 73,
    summary:
      "Three stealth-mode biotech companies raised $500M+ in the same week.",
    detectedAt: "2h ago",
  },
  {
    id: "4",
    title: "Emerging consensus on AI safety frameworks",
    source: "Multiple",
    signalType: "emerging",
    score: 68,
    summary:
      "Cross-referencing shows alignment between EU AI Act, US Executive Order, and new UK guidance.",
    detectedAt: "3h ago",
  },
  {
    id: "5",
    title: "New lithium extraction technique gaining traction",
    source: "Science Daily",
    signalType: "trend",
    score: 61,
    summary:
      "Direct lithium extraction from geothermal brines showing 94% efficiency in pilot plant.",
    detectedAt: "5h ago",
  },
];

const signalTypeConfig: Record<
  string,
  { color: "blue" | "red" | "yellow" | "purple"; icon: typeof TrendingUp }
> = {
  trend: { color: "blue", icon: TrendingUp },
  breakthrough: { color: "red", icon: Zap },
  anomaly: { color: "yellow", icon: AlertCircle },
  emerging: { color: "purple", icon: Sparkles },
};

export default function ResearchPage() {
  const queryClient = useQueryClient();

  // Fetch research status
  const { data: statusData, isLoading: statusLoading } = useQuery({
    queryKey: ["research-status"],
    queryFn: () => api.get("/api/v1/research/status").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch sources
  const { data: sourcesData, isLoading: sourcesLoading } = useQuery({
    queryKey: ["research-sources"],
    queryFn: () => api.get("/api/v1/sources").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch watchlists
  const { data: watchlistsData, isLoading: watchlistsLoading } = useQuery({
    queryKey: ["research-watchlists"],
    queryFn: () => api.get("/api/v1/watchlists").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Fetch signal feed / discoveries
  const { data: discoveriesData, isLoading: discoveriesLoading } = useQuery({
    queryKey: ["research-discoveries"],
    queryFn: () => api.get("/api/v1/research/discoveries").then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Start research mutation
  const startMutation = useMutation({
    mutationFn: () => api.post("/api/v1/research/start"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["research-status"] }),
  });

  // Stop research mutation
  const stopMutation = useMutation({
    mutationFn: () => api.post("/api/v1/research/stop"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["research-status"] }),
  });

  // Derive display data with mock fallbacks
  const monitors = statusData?.monitors ?? mockMonitors;
  const sources = sourcesData?.items ?? sourcesData?.results ?? (Array.isArray(sourcesData) ? sourcesData : mockSources);
  const watchlists = watchlistsData?.items ?? watchlistsData?.results ?? (Array.isArray(watchlistsData) ? watchlistsData : mockWatchlists);
  const signalFeed = discoveriesData?.items ?? discoveriesData?.results ?? (Array.isArray(discoveriesData) ? discoveriesData : mockSignalFeed);

  const isResearchRunning = statusData?.is_running ?? statusData?.status === "running";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-navy-50">Research Mode</h2>
          <p className="mt-1 text-sm text-navy-400">
            Monitor sources, track signals, and manage watchlists
          </p>
          {statusLoading && (
            <span className="text-xs text-navy-500 flex items-center gap-1 mt-1">
              <Loader2 className="h-3 w-3 animate-spin" /> Loading status...
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {isResearchRunning ? (
            <Button
              variant="secondary"
              className="gap-2"
              onClick={() => stopMutation.mutate()}
              loading={stopMutation.isPending}
            >
              <Pause className="h-4 w-4" />
              Stop Research
            </Button>
          ) : (
            <Button
              variant="primary"
              className="gap-2"
              onClick={() => startMutation.mutate()}
              loading={startMutation.isPending}
            >
              <Play className="h-4 w-4" />
              Start Research
            </Button>
          )}
          <Button variant="secondary" className="gap-2">
            <RefreshCw className="h-4 w-4" />
            Refresh All
          </Button>
          <Button variant="primary" className="gap-2">
            <Plus className="h-4 w-4" />
            New Monitor
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* Left column: Monitors + Watchlists */}
        <div className="space-y-6">
          {/* Active Monitors */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Activity className="h-5 w-5 text-accent-emerald" />
                  <CardTitle>Active Monitors</CardTitle>
                </div>
                <Badge variant="green" className="text-[10px]">
                  {monitors.filter((m: any) => m.status === "active").length} active
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {monitors.map((monitor: any) => (
                  <div
                    key={monitor.id}
                    className="flex items-center justify-between rounded-lg border border-surface-border/50 bg-surface-light/50 p-3"
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className={cn(
                          "h-2 w-2 rounded-full",
                          monitor.status === "active"
                            ? "bg-accent-emerald animate-pulse"
                            : "bg-navy-600"
                        )}
                      />
                      <div>
                        <p className="text-sm font-medium text-navy-100">
                          {monitor.name}
                        </p>
                        <p className="text-[10px] text-navy-500">
                          {monitor.type} | {monitor.lastTriggered} |{" "}
                          {monitor.triggerCount} triggers
                        </p>
                      </div>
                    </div>
                    <Button variant="ghost" size="icon-sm">
                      {monitor.status === "active" ? (
                        <Pause className="h-3.5 w-3.5" />
                      ) : (
                        <Play className="h-3.5 w-3.5" />
                      )}
                    </Button>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Watchlists */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Eye className="h-5 w-5 text-accent-blue" />
                  <CardTitle>Watchlists</CardTitle>
                </div>
                <Button variant="ghost" size="icon-sm">
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {watchlists.map((watchlist: any) => (
                  <div
                    key={watchlist.id}
                    className="rounded-lg border border-surface-border/50 bg-surface-light/50 p-3"
                  >
                    <div className="mb-2 flex items-center justify-between">
                      <p className="text-sm font-medium text-navy-100">
                        {watchlist.name}
                      </p>
                      <Badge
                        variant={watchlist.isActive ? "green" : "gray"}
                        className="text-[10px]"
                      >
                        {watchlist.isActive ? "active" : "paused"}
                      </Badge>
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {(watchlist.keywords ?? []).map((kw: string) => (
                        <Badge key={kw} variant="default" className="text-[10px]">
                          {kw}
                        </Badge>
                      ))}
                    </div>
                    <p className="mt-2 text-[10px] text-navy-500">
                      {watchlist.itemCount ?? watchlist.item_count ?? 0} items tracked
                    </p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Sources */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Globe className="h-5 w-5 text-purple-400" />
                  <CardTitle>Sources</CardTitle>
                </div>
                <Badge className="text-[10px]">
                  {sources.filter((s: any) => s.isActive ?? s.is_active).length}/{sources.length}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {sources.map((source: any) => (
                  <div
                    key={source.id}
                    className="flex items-center justify-between rounded-lg p-2 transition-colors hover:bg-surface-light/50"
                  >
                    <div className="flex items-center gap-2.5">
                      <div
                        className={cn(
                          "h-1.5 w-1.5 rounded-full",
                          (source.isActive ?? source.is_active)
                            ? "bg-accent-emerald"
                            : "bg-navy-600"
                        )}
                      />
                      <div>
                        <p className="text-sm text-navy-100">{source.name}</p>
                        <p className="text-[10px] text-navy-500">
                          {source.type ?? source.source_type} | {source.category} | {source.lastCrawled ?? source.last_crawled ?? ""}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Signal Feed - takes 2 cols */}
        <div className="xl:col-span-2">
          <Card className="h-fit">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Radio className="h-5 w-5 text-accent-blue" />
                  <CardTitle>Signal Feed</CardTitle>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="blue" className="text-[10px]">
                    {discoveriesLoading ? "..." : signalFeed.length} signals
                  </Badge>
                  <Button variant="ghost" size="icon-sm">
                    <RefreshCw className="h-4 w-4" />
                  </Button>
                </div>
              </div>
              <CardDescription>
                AI-detected signals from monitored sources
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {discoveriesLoading && (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="h-6 w-6 animate-spin text-accent-blue" />
                    <span className="ml-2 text-sm text-navy-400">Loading signals...</span>
                  </div>
                )}
                {signalFeed.map((signal: any) => {
                  const config = signalTypeConfig[signal.signalType ?? signal.signal_type] ?? signalTypeConfig.trend;
                  const SignalIcon = config.icon;
                  return (
                    <div
                      key={signal.id}
                      className="rounded-xl border border-surface-border/50 bg-surface-light/30 p-4 transition-all hover:bg-surface-light/60 hover:border-surface-border"
                    >
                      <div className="mb-2 flex items-start justify-between gap-3">
                        <div className="flex items-start gap-3">
                          <ScoreBadge score={signal.score} size="md" />
                          <div>
                            <h4 className="text-sm font-semibold text-navy-50 leading-snug">
                              {signal.title}
                            </h4>
                            <div className="mt-1 flex items-center gap-2">
                              <Badge variant={config.color} className="gap-1 text-[10px]">
                                <SignalIcon className="h-3 w-3" />
                                {signal.signalType}
                              </Badge>
                              <span className="text-[10px] text-navy-500">
                                {signal.source}
                              </span>
                              <span className="text-[10px] text-navy-600">|</span>
                              <span className="text-[10px] text-navy-500">
                                {signal.detectedAt}
                              </span>
                            </div>
                          </div>
                        </div>
                        <Button variant="ghost" size="icon-sm">
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </div>
                      <p className="ml-11 text-sm text-navy-300 leading-relaxed">
                        {signal.summary}
                      </p>
                      <div className="ml-11 mt-3 flex items-center gap-2">
                        <Button variant="outline" size="sm" className="gap-1 text-xs">
                          <Microscope className="h-3 w-3" />
                          Analyze
                        </Button>
                        <Button variant="ghost" size="sm" className="gap-1 text-xs">
                          <ExternalLink className="h-3 w-3" />
                          Source
                        </Button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
