"use client";

import {
  useQuery,
  useMutation,
  useQueryClient,
  type UseQueryOptions,
  type UseMutationOptions,
} from "@tanstack/react-query";
import api from "@/lib/api";
import type {
  User,
  AuthTokens,
  IntelligenceItem,
  IntelligenceFilter,
  ContentOutput,
  ContentFilter,
  VideoPackage,
  Source,
  Watchlist,
  Alert,
  Signal,
  AnalyticsOverview,
  TrendData,
  QueueJob,
  BrandProfile,
  PaginatedResponse,
  Tenant,
} from "@/types";
import type {
  IntelligenceFilterParams,
  ContentGeneratePayload,
  ContentFilterParams,
  SourcePayload,
  WatchlistPayload,
  AlertFilterParams,
  DiscoveryFilterParams,
  PreferencesPayload,
} from "@/lib/api";

// ---------------------------------------------------------------------------
// Query key factory — centralised cache key management
// ---------------------------------------------------------------------------
export const queryKeys = {
  // Auth
  currentUser: ["auth", "me"] as const,

  // Ingestion
  jobs: (page?: number) => ["ingest", "jobs", { page }] as const,
  job: (id: string) => ["ingest", "jobs", id] as const,

  // Intelligence
  intelligenceItems: (filters?: IntelligenceFilterParams) =>
    ["intelligence", "items", filters ?? {}] as const,
  intelligenceItem: (id: string) => ["intelligence", "items", id] as const,

  // Analysis
  analyses: (itemId: string) => ["intelligence", "analyses", itemId] as const,

  // Content
  contentList: (filters?: ContentFilterParams) =>
    ["content", "list", filters ?? {}] as const,
  contentItem: (id: string) => ["content", "items", id] as const,

  // Video
  videoPackage: (contentId: string) => ["video", "package", contentId] as const,
  videoStatus: (contentId: string) => ["video", "status", contentId] as const,

  // Sources
  sources: ["research", "sources"] as const,

  // Watchlists
  watchlists: ["research", "watchlists"] as const,

  // Alerts
  alerts: (filters?: AlertFilterParams) => ["alerts", "list", filters ?? {}] as const,
  unreadCount: ["alerts", "unread-count"] as const,

  // Research
  researchStatus: ["research", "status"] as const,
  discoveries: (filters?: DiscoveryFilterParams) =>
    ["research", "discoveries", filters ?? {}] as const,

  // Admin
  adminTenants: ["admin", "tenants"] as const,
  adminUsers: (page?: number) => ["admin", "users", { page }] as const,
  adminStats: ["admin", "stats"] as const,
  auditLog: (page?: number) => ["admin", "audit-log", { page }] as const,

  // Settings
  brandProfiles: ["settings", "brand-profiles"] as const,
  preferences: ["settings", "preferences"] as const,

  // Analytics
  analyticsOverview: ["analytics", "overview"] as const,
  analyticsTimeline: (days?: number) => ["analytics", "timeline", { days }] as const,
} as const;

// ===========================================================================
// AUTH
// ===========================================================================

export function useLogin() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: { email: string; password: string }) => {
      const { data } = await api.auth.login(vars.email, vars.password);
      return data as AuthTokens;
    },
    onSuccess: (data) => {
      if (typeof window !== "undefined") {
        localStorage.setItem("techpulse_token", data.access_token);
        if (data.refresh_token) {
          localStorage.setItem("techpulse_refresh_token", data.refresh_token);
        }
      }
      qc.invalidateQueries({ queryKey: queryKeys.currentUser });
    },
  });
}

export function useRegister() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      full_name: string;
      email: string;
      password: string;
      workspace_name: string;
    }) => {
      const { data } = await api.auth.register(vars);
      return data as AuthTokens;
    },
    onSuccess: (data) => {
      if (typeof window !== "undefined") {
        localStorage.setItem("techpulse_token", data.access_token);
        if (data.refresh_token) {
          localStorage.setItem("techpulse_refresh_token", data.refresh_token);
        }
      }
      qc.invalidateQueries({ queryKey: queryKeys.currentUser });
    },
  });
}

export function useCurrentUser(
  options?: Partial<UseQueryOptions<User>>,
) {
  return useQuery<User>({
    queryKey: queryKeys.currentUser,
    queryFn: async () => {
      const { data } = await api.auth.me();
      return data as User;
    },
    staleTime: 5 * 60_000, // 5 min
    retry: false,
    ...options,
  });
}

export function useRefreshToken() {
  return useMutation({
    mutationFn: async (refreshToken: string) => {
      const { data } = await api.auth.refresh(refreshToken);
      return data as AuthTokens;
    },
    onSuccess: (data) => {
      if (typeof window !== "undefined") {
        localStorage.setItem("techpulse_token", data.access_token);
        if (data.refresh_token) {
          localStorage.setItem("techpulse_refresh_token", data.refresh_token);
        }
      }
    },
  });
}

// ===========================================================================
// INGESTION
// ===========================================================================

export function useUploadFile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      file: File;
      options?: { source_type?: string; tags?: string[] };
    }) => {
      const { data } = await api.ingest.uploadFile(vars.file, vars.options);
      return data as QueueJob;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["ingest", "jobs"] });
    },
  });
}

export function useSubmitUrl() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      url: string;
      options?: { source_type?: string; tags?: string[] };
    }) => {
      const { data } = await api.ingest.submitUrl(vars.url, vars.options);
      return data as QueueJob;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["ingest", "jobs"] });
    },
  });
}

export function useJobs(page = 1, pageSize = 20) {
  return useQuery<PaginatedResponse<QueueJob>>({
    queryKey: queryKeys.jobs(page),
    queryFn: async () => {
      const { data } = await api.ingest.listJobs(page, pageSize);
      return data as PaginatedResponse<QueueJob>;
    },
  });
}

export function useJob(jobId: string) {
  return useQuery<QueueJob>({
    queryKey: queryKeys.job(jobId),
    queryFn: async () => {
      const { data } = await api.ingest.getJob(jobId);
      return data as QueueJob;
    },
    enabled: !!jobId,
    refetchInterval: (query) => {
      const job = query.state.data;
      if (job && (job.status === "queued" || job.status === "processing")) {
        return 3_000; // poll while in progress
      }
      return false;
    },
  });
}

// ===========================================================================
// INTELLIGENCE
// ===========================================================================

export function useIntelligenceItems(filters?: IntelligenceFilterParams) {
  return useQuery<PaginatedResponse<IntelligenceItem>>({
    queryKey: queryKeys.intelligenceItems(filters),
    queryFn: async () => {
      const { data } = await api.intelligence.list(filters);
      return data as PaginatedResponse<IntelligenceItem>;
    },
  });
}

export function useIntelligenceItem(id: string) {
  return useQuery<IntelligenceItem>({
    queryKey: queryKeys.intelligenceItem(id),
    queryFn: async () => {
      const { data } = await api.intelligence.get(id);
      return data as IntelligenceItem;
    },
    enabled: !!id,
  });
}

export function useDeleteIntelligenceItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await api.intelligence.delete(id);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["intelligence", "items"] });
    },
  });
}

// ===========================================================================
// ANALYSIS
// ===========================================================================

export function useAnalyses(itemId: string) {
  return useQuery({
    queryKey: queryKeys.analyses(itemId),
    queryFn: async () => {
      const { data } = await api.analysis.list(itemId);
      return data;
    },
    enabled: !!itemId,
  });
}

export function useReanalyze() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (itemId: string) => {
      const { data } = await api.analysis.reanalyze(itemId);
      return data;
    },
    onSuccess: (_data, itemId) => {
      qc.invalidateQueries({ queryKey: queryKeys.analyses(itemId) });
      qc.invalidateQueries({ queryKey: queryKeys.intelligenceItem(itemId) });
    },
  });
}

// ===========================================================================
// CONTENT
// ===========================================================================

export function useGenerateContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: ContentGeneratePayload) => {
      const { data } = await api.content.generate(payload);
      return data as ContentOutput;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["content", "list"] });
      qc.invalidateQueries({ queryKey: ["ingest", "jobs"] });
    },
  });
}

export function useContentList(filters?: ContentFilterParams) {
  return useQuery<PaginatedResponse<ContentOutput>>({
    queryKey: queryKeys.contentList(filters),
    queryFn: async () => {
      const { data } = await api.content.list(filters);
      return data as PaginatedResponse<ContentOutput>;
    },
  });
}

export function useContentItem(id: string) {
  return useQuery<ContentOutput>({
    queryKey: queryKeys.contentItem(id),
    queryFn: async () => {
      const { data } = await api.content.get(id);
      return data as ContentOutput;
    },
    enabled: !!id,
  });
}

export function useUpdateContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      id: string;
      data: Partial<{ title: string; body: string; tone: string; status: string }>;
    }) => {
      const { data } = await api.content.update(vars.id, vars.data);
      return data as ContentOutput;
    },
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: queryKeys.contentItem(vars.id) });
      qc.invalidateQueries({ queryKey: ["content", "list"] });
    },
  });
}

export function usePublishContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      const { data } = await api.content.publish(id);
      return data as ContentOutput;
    },
    onSuccess: (_data, id) => {
      qc.invalidateQueries({ queryKey: queryKeys.contentItem(id) });
      qc.invalidateQueries({ queryKey: ["content", "list"] });
    },
  });
}

export function useDeleteContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await api.content.delete(id);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["content", "list"] });
    },
  });
}

// ===========================================================================
// VIDEO
// ===========================================================================

export function useVideoPackage(contentId: string) {
  return useQuery<VideoPackage>({
    queryKey: queryKeys.videoPackage(contentId),
    queryFn: async () => {
      const { data } = await api.video.getPackage(contentId);
      return data as VideoPackage;
    },
    enabled: !!contentId,
  });
}

export function useRenderVideo() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (contentId: string) => {
      const { data } = await api.video.render(contentId);
      return data;
    },
    onSuccess: (_data, contentId) => {
      qc.invalidateQueries({ queryKey: queryKeys.videoPackage(contentId) });
      qc.invalidateQueries({ queryKey: queryKeys.videoStatus(contentId) });
    },
  });
}

export function useVideoStatus(contentId: string) {
  return useQuery({
    queryKey: queryKeys.videoStatus(contentId),
    queryFn: async () => {
      const { data } = await api.video.status(contentId);
      return data as { status: string; progress: number; url?: string };
    },
    enabled: !!contentId,
    refetchInterval: (query) => {
      const s = query.state.data;
      if (s && s.status !== "ready" && s.status !== "published") {
        return 5_000;
      }
      return false;
    },
  });
}

// ===========================================================================
// SOURCES
// ===========================================================================

export function useSources() {
  return useQuery<Source[]>({
    queryKey: queryKeys.sources,
    queryFn: async () => {
      const { data } = await api.sources.list();
      return data as Source[];
    },
  });
}

export function useCreateSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: SourcePayload) => {
      const { data } = await api.sources.create(payload);
      return data as Source;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.sources });
    },
  });
}

export function useUpdateSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: { id: string; data: Partial<SourcePayload> }) => {
      const { data } = await api.sources.update(vars.id, vars.data);
      return data as Source;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.sources });
    },
  });
}

export function useDeleteSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await api.sources.delete(id);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.sources });
    },
  });
}

// ===========================================================================
// WATCHLISTS
// ===========================================================================

export function useWatchlists() {
  return useQuery<Watchlist[]>({
    queryKey: queryKeys.watchlists,
    queryFn: async () => {
      const { data } = await api.watchlists.list();
      return data as Watchlist[];
    },
  });
}

export function useCreateWatchlist() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: WatchlistPayload) => {
      const { data } = await api.watchlists.create(payload);
      return data as Watchlist;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.watchlists });
    },
  });
}

export function useUpdateWatchlist() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: { id: string; data: Partial<WatchlistPayload> }) => {
      const { data } = await api.watchlists.update(vars.id, vars.data);
      return data as Watchlist;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.watchlists });
    },
  });
}

export function useDeleteWatchlist() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string) => {
      await api.watchlists.delete(id);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.watchlists });
    },
  });
}

// ===========================================================================
// ALERTS
// ===========================================================================

export function useAlerts(filters?: AlertFilterParams) {
  return useQuery<PaginatedResponse<Alert>>({
    queryKey: queryKeys.alerts(filters),
    queryFn: async () => {
      const { data } = await api.alerts.list(filters);
      return data as PaginatedResponse<Alert>;
    },
  });
}

export function useMarkAlertsRead() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (ids: string[]) => {
      await api.alerts.markRead(ids);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["alerts"] });
    },
  });
}

export function useUnreadCount() {
  return useQuery<number>({
    queryKey: queryKeys.unreadCount,
    queryFn: async () => {
      const { data } = await api.alerts.unreadCount();
      return data.count;
    },
    refetchInterval: 30_000, // poll every 30s
  });
}

// ===========================================================================
// RESEARCH
// ===========================================================================

export function useStartResearch() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const { data } = await api.research.start();
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.researchStatus });
    },
  });
}

export function useStopResearch() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const { data } = await api.research.stop();
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.researchStatus });
    },
  });
}

export function useResearchStatus() {
  return useQuery({
    queryKey: queryKeys.researchStatus,
    queryFn: async () => {
      const { data } = await api.research.status();
      return data as {
        is_running: boolean;
        sources_active: number;
        last_run_at?: string;
        next_run_at?: string;
      };
    },
    refetchInterval: 60_000,
  });
}

export function useDiscoveries(filters?: DiscoveryFilterParams) {
  return useQuery<PaginatedResponse<Signal>>({
    queryKey: queryKeys.discoveries(filters),
    queryFn: async () => {
      const { data } = await api.research.discoveries(filters);
      return data as PaginatedResponse<Signal>;
    },
  });
}

// ===========================================================================
// ADMIN
// ===========================================================================

export function useAdminTenants() {
  return useQuery<Tenant[]>({
    queryKey: queryKeys.adminTenants,
    queryFn: async () => {
      const { data } = await api.admin.tenants();
      return data as Tenant[];
    },
  });
}

export function useAdminUsers(page = 1) {
  return useQuery<PaginatedResponse<User>>({
    queryKey: queryKeys.adminUsers(page),
    queryFn: async () => {
      const { data } = await api.admin.users({ page });
      return data as PaginatedResponse<User>;
    },
  });
}

export function useAdminStats() {
  return useQuery({
    queryKey: queryKeys.adminStats,
    queryFn: async () => {
      const { data } = await api.admin.stats();
      return data as Record<string, unknown>;
    },
    staleTime: 60_000,
  });
}

export function useAuditLog(page = 1) {
  return useQuery({
    queryKey: queryKeys.auditLog(page),
    queryFn: async () => {
      const { data } = await api.admin.auditLog(page);
      return data as PaginatedResponse<{
        id: string;
        user_id: string;
        action: string;
        resource: string;
        details: Record<string, unknown>;
        created_at: string;
      }>;
    },
  });
}

// ===========================================================================
// SETTINGS
// ===========================================================================

export function useBrandProfiles() {
  return useQuery<BrandProfile[]>({
    queryKey: queryKeys.brandProfiles,
    queryFn: async () => {
      const { data } = await api.settings.brandProfiles();
      return data as BrandProfile[];
    },
  });
}

export function useUpdateBrandProfile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      id: string;
      data: Partial<{
        name: string;
        voice_description: string;
        tone_guidelines: string;
        vocabulary: string[];
        examples: string[];
        is_default: boolean;
      }>;
    }) => {
      const { data } = await api.settings.updateBrandProfile(vars.id, vars.data);
      return data as BrandProfile;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.brandProfiles });
    },
  });
}

export function usePreferences() {
  return useQuery({
    queryKey: queryKeys.preferences,
    queryFn: async () => {
      const { data } = await api.settings.preferences();
      return data as PreferencesPayload & { id: string };
    },
  });
}

export function useUpdatePreferences() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: PreferencesPayload) => {
      const { data } = await api.settings.updatePreferences(payload);
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.preferences });
    },
  });
}

// ===========================================================================
// ANALYTICS
// ===========================================================================

export function useAnalyticsOverview() {
  return useQuery<AnalyticsOverview>({
    queryKey: queryKeys.analyticsOverview,
    queryFn: async () => {
      const { data } = await api.analytics.overview();
      return data as AnalyticsOverview;
    },
    staleTime: 2 * 60_000, // 2 min
  });
}

export function useAnalyticsTimeline(days = 30) {
  return useQuery<TrendData[]>({
    queryKey: queryKeys.analyticsTimeline(days),
    queryFn: async () => {
      const { data } = await api.analytics.timeline(days);
      return data as TrendData[];
    },
    staleTime: 2 * 60_000,
  });
}
