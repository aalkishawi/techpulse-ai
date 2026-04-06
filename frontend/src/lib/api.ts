import axios, { type AxiosInstance, type AxiosRequestConfig } from "axios";

// ---------------------------------------------------------------------------
// Axios instance
// ---------------------------------------------------------------------------

const axiosInstance: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
  timeout: 30_000,
});

// ---- request interceptor: attach JWT ---
axiosInstance.interceptors.request.use(
  (config) => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("techpulse_token");
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// ---- response interceptor: handle 401 ---
axiosInstance.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      // Try silent refresh before kicking to login
      const refreshToken = localStorage.getItem("techpulse_refresh_token");
      if (refreshToken && !error.config._retry) {
        error.config._retry = true;
        try {
          const res = await axios.post(
            `${axiosInstance.defaults.baseURL}/api/v1/auth/refresh`,
            { refresh_token: refreshToken },
          );
          const { access_token, refresh_token: newRefresh } = res.data;
          localStorage.setItem("techpulse_token", access_token);
          if (newRefresh) localStorage.setItem("techpulse_refresh_token", newRefresh);
          error.config.headers.Authorization = `Bearer ${access_token}`;
          return axiosInstance(error.config);
        } catch {
          // refresh failed – fall through to logout
        }
      }
      localStorage.removeItem("techpulse_token");
      localStorage.removeItem("techpulse_refresh_token");
      localStorage.removeItem("techpulse_user");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  },
);

// ---------------------------------------------------------------------------
// Helper: prefix all paths with /api/v1
// ---------------------------------------------------------------------------
const v1 = "/api/v1";

function url(path: string): string {
  return `${v1}${path}`;
}

// ---------------------------------------------------------------------------
// Auth endpoints
// ---------------------------------------------------------------------------
const auth = {
  login: (email: string, password: string) =>
    axiosInstance.post(url("/auth/login"), { email, password }),

  register: (data: {
    full_name: string;
    email: string;
    password: string;
    workspace_name: string;
  }) => axiosInstance.post(url("/auth/register"), data),

  me: () => axiosInstance.get(url("/auth/me")),

  refresh: (refreshToken: string) =>
    axiosInstance.post(url("/auth/refresh"), { refresh_token: refreshToken }),
};

// ---------------------------------------------------------------------------
// Ingestion endpoints
// ---------------------------------------------------------------------------
const ingest = {
  uploadFile: (file: File, options?: { source_type?: string; tags?: string[] }) => {
    const formData = new FormData();
    formData.append("file", file);
    if (options?.source_type) formData.append("source_type", options.source_type);
    if (options?.tags) formData.append("tags", JSON.stringify(options.tags));
    return axiosInstance.post(url("/ingest/upload"), formData, {
      headers: { "Content-Type": "multipart/form-data" },
      timeout: 120_000,
    });
  },

  submitUrl: (targetUrl: string, options?: { source_type?: string; tags?: string[] }) =>
    axiosInstance.post(url("/ingest/url"), { url: targetUrl, ...options }),

  listJobs: (page = 1, pageSize = 20) =>
    axiosInstance.get(url("/ingest/jobs"), { params: { page, per_page: pageSize } }),

  getJob: (jobId: string) => axiosInstance.get(url(`/ingest/jobs/${jobId}`)),
};

// ---------------------------------------------------------------------------
// Intelligence endpoints
// ---------------------------------------------------------------------------
export interface IntelligenceFilterParams {
  status?: string;
  category?: string;
  min_score?: number;
  max_score?: number;
  source_type?: string;
  search?: string;
  page?: number;
  per_page?: number;
}

const intelligence = {
  list: (filters?: IntelligenceFilterParams) =>
    axiosInstance.get(url("/intelligence/items"), { params: filters }),

  get: (id: string) => axiosInstance.get(url(`/intelligence/items/${id}`)),

  delete: (id: string) => axiosInstance.delete(url(`/intelligence/items/${id}`)),
};

// ---------------------------------------------------------------------------
// Analysis endpoints
// ---------------------------------------------------------------------------
const analysis = {
  list: (itemId: string) =>
    axiosInstance.get(url(`/intelligence/items/${itemId}/analyses`)),

  reanalyze: (itemId: string) =>
    axiosInstance.post(url(`/intelligence/items/${itemId}/reanalyze`)),
};

// ---------------------------------------------------------------------------
// Content endpoints
// ---------------------------------------------------------------------------
export interface ContentGeneratePayload {
  intelligence_item_id: string;
  content_type: string;
  tone?: string;
  brand_profile_id?: string;
  custom_instructions?: string;
}

export interface ContentFilterParams {
  content_type?: string;
  status?: string;
  date_from?: string;
  date_to?: string;
  search?: string;
  page?: number;
  per_page?: number;
}

const content = {
  generate: (data: ContentGeneratePayload) =>
    axiosInstance.post(url("/content/generate"), data),

  list: (filters?: ContentFilterParams) =>
    axiosInstance.get(url("/content/outputs"), { params: filters }),

  get: (id: string) => axiosInstance.get(url(`/content/outputs/${id}`)),

  update: (id: string, data: Partial<{ title: string; body: string; tone: string; status: string }>) =>
    axiosInstance.patch(url(`/content/outputs/${id}`), data),

  publish: (id: string) =>
    axiosInstance.post(url(`/content/outputs/${id}/publish`)),

  delete: (id: string) => axiosInstance.delete(url(`/content/outputs/${id}`)),
};

// ---------------------------------------------------------------------------
// Video endpoints
// ---------------------------------------------------------------------------
const video = {
  getPackage: (contentId: string) =>
    axiosInstance.get(url(`/content/outputs/${contentId}/video`)),

  render: (contentId: string) =>
    axiosInstance.post(url(`/content/outputs/${contentId}/video/render`)),

  status: (contentId: string) =>
    axiosInstance.get(url(`/content/outputs/${contentId}/video/status`)),
};

// ---------------------------------------------------------------------------
// Sources endpoints
// ---------------------------------------------------------------------------
export interface SourcePayload {
  name: string;
  url: string;
  source_type: string;
  category: string;
  crawl_frequency?: string;
  is_active?: boolean;
}

const sources = {
  list: () => axiosInstance.get(url("/research/sources")),

  create: (data: SourcePayload) =>
    axiosInstance.post(url("/research/sources"), data),

  update: (id: string, data: Partial<SourcePayload>) =>
    axiosInstance.patch(url(`/research/sources/${id}`), data),

  delete: (id: string) => axiosInstance.delete(url(`/research/sources/${id}`)),
};

// ---------------------------------------------------------------------------
// Watchlists endpoints
// ---------------------------------------------------------------------------
export interface WatchlistPayload {
  name: string;
  description?: string;
  keywords: string[];
  categories?: string[];
  is_active?: boolean;
}

const watchlists = {
  list: () => axiosInstance.get(url("/research/watchlists")),

  create: (data: WatchlistPayload) =>
    axiosInstance.post(url("/research/watchlists"), data),

  update: (id: string, data: Partial<WatchlistPayload>) =>
    axiosInstance.patch(url(`/research/watchlists/${id}`), data),

  delete: (id: string) =>
    axiosInstance.delete(url(`/research/watchlists/${id}`)),
};

// ---------------------------------------------------------------------------
// Alerts endpoints
// ---------------------------------------------------------------------------
export interface AlertFilterParams {
  type?: string;
  severity?: string;
  is_read?: boolean;
  page?: number;
  per_page?: number;
}

const alerts = {
  list: (filters?: AlertFilterParams) =>
    axiosInstance.get(url("/alerts"), { params: filters }),

  markRead: (ids: string[]) =>
    axiosInstance.post(url("/alerts/mark-read"), { ids }),

  unreadCount: () => axiosInstance.get<{ count: number }>(url("/alerts/unread-count")),
};

// ---------------------------------------------------------------------------
// Research endpoints
// ---------------------------------------------------------------------------
export interface DiscoveryFilterParams {
  signal_type?: string;
  min_score?: number;
  page?: number;
  per_page?: number;
}

const research = {
  start: () => axiosInstance.post(url("/research/start")),

  stop: () => axiosInstance.post(url("/research/stop")),

  status: () => axiosInstance.get(url("/research/status")),

  discoveries: (filters?: DiscoveryFilterParams) =>
    axiosInstance.get(url("/research/signals"), { params: filters }),
};

// ---------------------------------------------------------------------------
// Admin endpoints
// ---------------------------------------------------------------------------
const admin = {
  tenants: () => axiosInstance.get(url("/admin/tenants")),

  users: (params?: { page?: number; per_page?: number }) =>
    axiosInstance.get(url("/admin/users"), { params }),

  stats: () => axiosInstance.get(url("/admin/stats")),

  auditLog: (page = 1, pageSize = 50) =>
    axiosInstance.get(url("/admin/audit-log"), { params: { page, per_page: pageSize } }),
};

// ---------------------------------------------------------------------------
// Settings endpoints
// ---------------------------------------------------------------------------
export interface PreferencesPayload {
  email_alerts?: boolean;
  push_alerts?: boolean;
  alert_severity_threshold?: string;
  default_content_type?: string;
  default_tone?: string;
  timezone?: string;
}

const settings = {
  brandProfiles: () => axiosInstance.get(url("/settings/brand-profiles")),

  updateBrandProfile: (
    id: string,
    data: Partial<{
      name: string;
      voice_description: string;
      tone_guidelines: string;
      vocabulary: string[];
      examples: string[];
      is_default: boolean;
    }>,
  ) => axiosInstance.patch(url(`/settings/brand-profiles/${id}`), data),

  createBrandProfile: (data: {
    name: string;
    voice_description: string;
    tone_guidelines: string;
    vocabulary?: string[];
    examples?: string[];
    is_default?: boolean;
  }) => axiosInstance.post(url("/settings/brand-profiles"), data),

  preferences: () => axiosInstance.get(url("/settings/preferences")),

  updatePreferences: (data: PreferencesPayload) =>
    axiosInstance.patch(url("/settings/preferences"), data),
};

// ---------------------------------------------------------------------------
// Analytics endpoints
// ---------------------------------------------------------------------------
const analytics = {
  overview: () => axiosInstance.get(url("/analytics/overview")),

  timeline: (days = 30) =>
    axiosInstance.get(url("/analytics/trends"), { params: { days } }),
};

// ---------------------------------------------------------------------------
// Aggregate API namespace
// ---------------------------------------------------------------------------
const api = {
  axios: axiosInstance,
  auth,
  ingest,
  intelligence,
  analysis,
  content,
  video,
  sources,
  watchlists,
  alerts,
  research,
  admin,
  settings,
  analytics,
} as const;

export default api;

// Re-export the raw axios instance for cases that need it directly
export { axiosInstance };

// Legacy compat: expose endpoint strings used by use-auth.ts
export const endpoints = {
  auth: {
    login: url("/auth/login"),
    register: url("/auth/register"),
    me: url("/auth/me"),
    refresh: url("/auth/refresh"),
  },
  intelligence: {
    items: url("/intelligence/items"),
    item: (id: string) => url(`/intelligence/items/${id}`),
    analyze: url("/intelligence/analyze"),
    queue: url("/intelligence/queue"),
  },
  content: {
    outputs: url("/content/outputs"),
    output: (id: string) => url(`/content/outputs/${id}`),
    generate: url("/content/generate"),
  },
  research: {
    monitors: url("/research/monitors"),
    watchlists: url("/research/watchlists"),
    signals: url("/research/signals"),
    sources: url("/research/sources"),
  },
  analytics: {
    overview: url("/analytics/overview"),
    trends: url("/analytics/trends"),
  },
  alerts: {
    list: url("/alerts"),
    alert: (id: string) => url(`/alerts/${id}`),
  },
} as const;
