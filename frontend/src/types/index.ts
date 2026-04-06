// ============================================================
// User & Auth
// ============================================================
export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "editor" | "analyst" | "viewer";
  tenant_id: string;
  avatar_url?: string;
  created_at: string;
  updated_at: string;
}

export interface Tenant {
  id: string;
  name: string;
  slug: string;
  plan: "starter" | "professional" | "enterprise";
  settings: TenantSettings;
  created_at: string;
}

export interface TenantSettings {
  brand_voice?: string;
  default_tone?: string;
  logo_url?: string;
  domains: string[];
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// ============================================================
// Intelligence Items
// ============================================================
export interface IntelligenceItem {
  id: string;
  title: string;
  source_url: string;
  source_type: "rss" | "web" | "upload" | "api" | "manual";
  raw_content: string;
  summary?: string;
  breakthrough_score: number;
  categories: string[];
  tags: string[];
  status: "pending" | "processing" | "analyzed" | "archived";
  analyzed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface IntelligenceFilter {
  status?: string;
  category?: string;
  min_score?: number;
  max_score?: number;
  source_type?: string;
  search?: string;
  page?: number;
  per_page?: number;
}

// ============================================================
// Content Outputs
// ============================================================
export type ContentType =
  | "blog"
  | "linkedin"
  | "summary"
  | "newsletter"
  | "video_package"
  | "research_brief";

export interface ContentOutput {
  id: string;
  intelligence_item_id: string;
  content_type: ContentType;
  title: string;
  body: string;
  tone: string;
  status: "draft" | "review" | "approved" | "published" | "archived";
  brand_profile_id?: string;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ContentFilter {
  content_type?: ContentType;
  status?: string;
  date_from?: string;
  date_to?: string;
  search?: string;
  page?: number;
  per_page?: number;
}

// ============================================================
// Video Package
// ============================================================
export interface VideoPackage {
  id: string;
  content_output_id: string;
  script: string;
  scenes: VideoScene[];
  voiceover_url?: string;
  thumbnail_url?: string;
  duration_seconds: number;
  status: "generating" | "ready" | "published";
  created_at: string;
}

export interface VideoScene {
  order: number;
  text: string;
  visual_prompt: string;
  duration_seconds: number;
  image_url?: string;
}

// ============================================================
// Research & Monitoring
// ============================================================
export interface Source {
  id: string;
  name: string;
  url: string;
  source_type: "rss" | "website" | "api" | "social";
  category: string;
  is_active: boolean;
  crawl_frequency: string;
  last_crawled_at?: string;
  created_at: string;
}

export interface Watchlist {
  id: string;
  name: string;
  description: string;
  keywords: string[];
  categories: string[];
  is_active: boolean;
  item_count: number;
  created_at: string;
  updated_at: string;
}

export interface Signal {
  id: string;
  title: string;
  source: string;
  signal_type: "trend" | "breakthrough" | "anomaly" | "emerging";
  score: number;
  summary: string;
  detected_at: string;
  metadata: Record<string, unknown>;
}

export interface Monitor {
  id: string;
  name: string;
  type: "keyword" | "source" | "category" | "competitor";
  config: Record<string, unknown>;
  status: "active" | "paused" | "error";
  last_triggered_at?: string;
  trigger_count: number;
  created_at: string;
}

// ============================================================
// Alerts
// ============================================================
export interface Alert {
  id: string;
  type: "breakthrough" | "trend" | "system" | "content_ready" | "error";
  severity: "low" | "medium" | "high" | "critical";
  title: string;
  message: string;
  is_read: boolean;
  action_url?: string;
  created_at: string;
}

// ============================================================
// Analytics
// ============================================================
export interface AnalyticsOverview {
  items_analyzed: number;
  items_analyzed_change: number;
  content_generated: number;
  content_generated_change: number;
  alerts_this_week: number;
  alerts_change: number;
  avg_breakthrough_score: number;
  score_change: number;
}

export interface TrendData {
  date: string;
  items: number;
  content: number;
  score: number;
}

// ============================================================
// Generation Queue
// ============================================================
export interface QueueJob {
  id: string;
  intelligence_item_id: string;
  intelligence_item_title: string;
  output_types: ContentType[];
  status: "queued" | "processing" | "completed" | "failed";
  progress: number;
  started_at?: string;
  completed_at?: string;
  error?: string;
  created_at: string;
}

// ============================================================
// Brand Profile
// ============================================================
export interface BrandProfile {
  id: string;
  name: string;
  voice_description: string;
  tone_guidelines: string;
  vocabulary: string[];
  examples: string[];
  is_default: boolean;
  created_at: string;
}

// ============================================================
// API Responses
// ============================================================
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface ApiError {
  detail: string;
  status_code: number;
}
