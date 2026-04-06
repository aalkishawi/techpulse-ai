"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  FileText,
  Grid3X3,
  List,
  Search,
  Filter,
  Calendar,
  MoreHorizontal,
  Eye,
  Edit3,
  Trash2,
  ExternalLink,
  Loader2,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { cn, statusColor } from "@/lib/utils";
import { axiosInstance as api } from "@/lib/api";

// Mock fallback data
const mockContentItems = [
  {
    id: "1",
    title: "The Rise of Quantum-Resistant Cryptography",
    type: "blog" as const,
    status: "published",
    date: "2026-04-03",
    words: 1840,
    source: "Quantum Computing Breakthrough Analysis",
  },
  {
    id: "2",
    title: "AI Infrastructure Investment Trends to Watch",
    type: "linkedin" as const,
    status: "approved",
    date: "2026-04-02",
    words: 320,
    source: "AI Market Report Q1",
  },
  {
    id: "3",
    title: "CRISPR Advances: Weekly Biotech Digest",
    type: "newsletter" as const,
    status: "review",
    date: "2026-04-02",
    words: 2100,
    source: "Multiple Biotech Sources",
  },
  {
    id: "4",
    title: "Space Economy: Commercial Launch Market Summary",
    type: "summary" as const,
    status: "draft",
    date: "2026-04-01",
    words: 680,
    source: "SpaceX Raptor 4 Analysis",
  },
  {
    id: "5",
    title: "Solid-State Batteries: The Road to 500 Wh/kg",
    type: "research_brief" as const,
    status: "completed",
    date: "2026-03-31",
    words: 3200,
    source: "Energy Storage Breakthrough",
  },
  {
    id: "6",
    title: "Edge Computing and the Future of IoT",
    type: "video_package" as const,
    status: "draft",
    date: "2026-03-30",
    words: 950,
    source: "Edge Computing Trends 2026",
  },
  {
    id: "7",
    title: "Semiconductor Supply Chain Resilience Report",
    type: "blog" as const,
    status: "published",
    date: "2026-03-29",
    words: 2400,
    source: "Semiconductor Market Analysis",
  },
  {
    id: "8",
    title: "Neural Interface Breakthrough at Neuralink",
    type: "linkedin" as const,
    status: "review",
    date: "2026-03-28",
    words: 280,
    source: "Brain-Computer Interface Update",
  },
];

const typeColors: Record<string, "blue" | "purple" | "green" | "yellow" | "red" | "gray"> = {
  blog: "blue",
  linkedin: "purple",
  newsletter: "green",
  summary: "yellow",
  research_brief: "red",
  video_package: "gray",
};

const statusOptions = [
  { value: "", label: "All Statuses" },
  { value: "draft", label: "Draft" },
  { value: "review", label: "Review" },
  { value: "approved", label: "Approved" },
  { value: "published", label: "Published" },
];

const typeOptions = [
  { value: "", label: "All Types" },
  { value: "blog", label: "Blog Post" },
  { value: "linkedin", label: "LinkedIn" },
  { value: "newsletter", label: "Newsletter" },
  { value: "summary", label: "Summary" },
  { value: "research_brief", label: "Research Brief" },
  { value: "video_package", label: "Video Package" },
];

export default function StudioPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [searchQuery, setSearchQuery] = useState("");
  const [filterType, setFilterType] = useState("");
  const [filterStatus, setFilterStatus] = useState("");

  // Fetch content from API
  const { data: contentData, isLoading } = useQuery({
    queryKey: ["content-list", filterType, filterStatus],
    queryFn: () =>
      api
        .get("/api/v1/content", {
          params: {
            page: 1,
            page_size: 20,
            ...(filterType && { type: filterType }),
            ...(filterStatus && { status: filterStatus }),
          },
        })
        .then((r) => r.data),
    placeholderData: null,
    retry: 1,
  });

  // Delete mutation
  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/api/v1/content/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["content-list"] });
    },
  });

  const contentItems = contentData?.items ?? contentData?.results ?? mockContentItems;

  const filteredItems = contentItems.filter((item: any) => {
    if (searchQuery && !item.title.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    if (filterType && item.type !== filterType) return false;
    if (filterStatus && item.status !== filterStatus) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-navy-50">Content Studio</h2>
          <p className="mt-1 text-sm text-navy-400">
            Manage and review generated content
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant={viewMode === "grid" ? "secondary" : "ghost"}
            size="icon-sm"
            onClick={() => setViewMode("grid")}
          >
            <Grid3X3 className="h-4 w-4" />
          </Button>
          <Button
            variant={viewMode === "list" ? "secondary" : "ghost"}
            size="icon-sm"
            onClick={() => setViewMode("list")}
          >
            <List className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-wrap items-end gap-4">
            <div className="flex-1 min-w-[200px]">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-navy-400" />
                <input
                  type="text"
                  placeholder="Search content..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="h-10 w-full rounded-lg border border-surface-border bg-surface-light pl-9 pr-3 text-sm text-navy-50 placeholder:text-navy-400 focus:border-accent-blue focus:outline-none focus:ring-1 focus:ring-accent-blue"
                />
              </div>
            </div>
            <div className="w-40">
              <Select
                options={typeOptions}
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
                placeholder="Type"
              />
            </div>
            <div className="w-40">
              <Select
                options={statusOptions}
                value={filterStatus}
                onChange={(e) => setFilterStatus(e.target.value)}
                placeholder="Status"
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Content Grid/List */}
      {isLoading ? (
        <div className="flex items-center justify-center py-16">
          <Loader2 className="h-8 w-8 animate-spin text-accent-blue" />
          <span className="ml-3 text-sm text-navy-400">Loading content...</span>
        </div>
      ) : viewMode === "grid" ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {filteredItems.map((item: any) => (
            <Card
              key={item.id}
              className="group cursor-pointer transition-all duration-200 hover:border-accent-blue/30 hover:shadow-lg hover:shadow-accent-blue/5"
              onClick={() => router.push(`/studio/${item.id}`)}
            >
              <CardContent className="p-5">
                <div className="mb-3 flex items-start justify-between">
                  <Badge variant={typeColors[item.type] ?? "gray"} className="capitalize text-[10px]">
                    {(item.type ?? "").replace("_", " ")}
                  </Badge>
                  <div className="opacity-0 group-hover:opacity-100 transition-opacity">
                    <Button variant="ghost" size="icon-sm">
                      <MoreHorizontal className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
                <h3 className="mb-2 text-sm font-semibold text-navy-50 leading-snug line-clamp-2">
                  {item.title}
                </h3>
                <p className="mb-3 text-xs text-navy-400 line-clamp-1">
                  Source: {item.source}
                </p>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Badge
                      className={cn(
                        "text-[10px] capitalize border",
                        statusColor(item.status)
                      )}
                    >
                      {item.status}
                    </Badge>
                    <span className="text-xs text-navy-500">
                      {(item.words ?? item.word_count ?? 0).toLocaleString()} words
                    </span>
                  </div>
                  <span className="text-[10px] text-navy-500">{item.date ?? item.created_at ?? ""}</span>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-surface-border text-left">
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Title
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Type
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Words
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Date
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {filteredItems.map((item: any) => (
                    <tr
                      key={item.id}
                      className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                    >
                      <td className="p-4">
                        <p className="text-sm font-medium text-navy-100 max-w-xs truncate">
                          {item.title}
                        </p>
                        <p className="text-xs text-navy-500 truncate">
                          {item.source}
                        </p>
                      </td>
                      <td className="p-4">
                        <Badge
                          variant={typeColors[item.type] ?? "gray"}
                          className="capitalize text-[10px]"
                        >
                          {(item.type ?? "").replace("_", " ")}
                        </Badge>
                      </td>
                      <td className="p-4">
                        <Badge
                          className={cn(
                            "text-[10px] capitalize border",
                            statusColor(item.status)
                          )}
                        >
                          {item.status}
                        </Badge>
                      </td>
                      <td className="p-4 text-sm text-navy-300">
                        {(item.words ?? item.word_count ?? 0).toLocaleString()}
                      </td>
                      <td className="p-4 text-sm text-navy-400">{item.date ?? item.created_at ?? ""}</td>
                      <td className="p-4">
                        <div className="flex items-center gap-1">
                          <Button variant="ghost" size="icon-sm">
                            <Eye className="h-3.5 w-3.5" />
                          </Button>
                          <Button variant="ghost" size="icon-sm">
                            <Edit3 className="h-3.5 w-3.5" />
                          </Button>
                          <Button
                            variant="ghost"
                            size="icon-sm"
                            onClick={() => deleteMutation.mutate(item.id)}
                            disabled={deleteMutation.isPending}
                          >
                            <Trash2 className="h-3.5 w-3.5 text-red-400" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {filteredItems.length === 0 && (
        <div className="flex flex-col items-center justify-center py-16">
          <FileText className="mb-4 h-12 w-12 text-navy-600" />
          <p className="text-sm font-medium text-navy-300">No content found</p>
          <p className="text-xs text-navy-500">
            Try adjusting your filters or search query
          </p>
        </div>
      )}
    </div>
  );
}
