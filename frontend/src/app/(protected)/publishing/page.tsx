"use client";

import { useState } from "react";
import {
  Calendar,
  Check,
  CheckCircle2,
  ChevronRight,
  Clock,
  ExternalLink,
  Globe,
  Building2,
  Link2,
  Mail,
  Megaphone,
  Send,
  Webhook,
  X,
  XCircle,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn, statusColor, formatDate } from "@/lib/utils";

// ---------- Mock Data ----------
const mockQueue = [
  {
    id: "q-1",
    title: "The Rise of Quantum-Resistant Cryptography",
    type: "blog" as const,
    status: "approved",
    created_at: "2026-04-03T10:30:00Z",
    target_channel: "WordPress",
  },
  {
    id: "q-2",
    title: "AI Infrastructure Investment Trends to Watch",
    type: "linkedin" as const,
    status: "approved",
    created_at: "2026-04-02T14:15:00Z",
    target_channel: "LinkedIn",
  },
  {
    id: "q-3",
    title: "CRISPR Advances: Weekly Biotech Digest",
    type: "newsletter" as const,
    status: "review",
    created_at: "2026-04-02T09:00:00Z",
    target_channel: "Email Newsletter",
  },
  {
    id: "q-4",
    title: "Solid-State Batteries: Progress Report",
    type: "blog" as const,
    status: "approved",
    created_at: "2026-04-01T16:45:00Z",
    target_channel: "WordPress",
  },
  {
    id: "q-5",
    title: "Space Economy: Commercial Launch Market Summary",
    type: "summary" as const,
    status: "review",
    created_at: "2026-04-01T11:20:00Z",
    target_channel: "Webhook",
  },
];

const mockPublished = [
  {
    id: "p-1",
    title: "Semiconductor Supply Chain Resilience Report",
    type: "blog" as const,
    channel: "WordPress",
    published_at: "2026-03-29T14:00:00Z",
    url: "https://blog.techpulse.ai/semiconductor-supply-chain",
  },
  {
    id: "p-2",
    title: "Neural Interface Breakthrough Summary",
    type: "linkedin" as const,
    channel: "LinkedIn",
    published_at: "2026-03-28T10:30:00Z",
    url: "https://linkedin.com/posts/techpulse-ai/neural-interface",
  },
  {
    id: "p-3",
    title: "Weekly Tech Digest #42",
    type: "newsletter" as const,
    channel: "Email Newsletter",
    published_at: "2026-03-27T08:00:00Z",
    url: null,
  },
  {
    id: "p-4",
    title: "Edge Computing Trends Analysis",
    type: "blog" as const,
    channel: "WordPress",
    published_at: "2026-03-25T15:45:00Z",
    url: "https://blog.techpulse.ai/edge-computing-trends",
  },
  {
    id: "p-5",
    title: "Quantum Computing Investment Landscape",
    type: "research_brief" as const,
    channel: "Webhook",
    published_at: "2026-03-24T12:00:00Z",
    url: null,
  },
];

const mockChannels = [
  {
    id: "ch-1",
    name: "WordPress",
    icon: <Globe className="h-5 w-5" />,
    description: "Blog posts and long-form content",
    enabled: true,
    last_published: "2026-03-29T14:00:00Z",
    items_published: 24,
  },
  {
    id: "ch-2",
    name: "LinkedIn",
    icon: <Building2 className="h-5 w-5" />,
    description: "Professional network posts",
    enabled: true,
    last_published: "2026-03-28T10:30:00Z",
    items_published: 18,
  },
  {
    id: "ch-3",
    name: "Email Newsletter",
    icon: <Mail className="h-5 w-5" />,
    description: "Weekly digest and alerts",
    enabled: true,
    last_published: "2026-03-27T08:00:00Z",
    items_published: 12,
  },
  {
    id: "ch-4",
    name: "Webhook",
    icon: <Webhook className="h-5 w-5" />,
    description: "Custom endpoint delivery",
    enabled: false,
    last_published: "2026-03-24T12:00:00Z",
    items_published: 6,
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

type PublishingTab = "queue" | "published" | "channels";

const publishingTabs: { id: PublishingTab; label: string; icon: React.ReactNode }[] = [
  { id: "queue", label: "Queue", icon: <Clock className="h-4 w-4" /> },
  { id: "published", label: "Published", icon: <CheckCircle2 className="h-4 w-4" /> },
  { id: "channels", label: "Channels", icon: <Megaphone className="h-4 w-4" /> },
];

export default function PublishingPage() {
  const [activeTab, setActiveTab] = useState<PublishingTab>("queue");
  const [selectedItems, setSelectedItems] = useState<string[]>([]);
  const [channelStates, setChannelStates] = useState<Record<string, boolean>>(
    Object.fromEntries(mockChannels.map((ch) => [ch.id, ch.enabled]))
  );

  const toggleSelectItem = (id: string) => {
    setSelectedItems((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    );
  };

  const toggleAllItems = () => {
    if (selectedItems.length === mockQueue.length) {
      setSelectedItems([]);
    } else {
      setSelectedItems(mockQueue.map((q) => q.id));
    }
  };

  const toggleChannel = (id: string) => {
    setChannelStates((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-navy-50">Publishing</h2>
        <p className="mt-1 text-sm text-navy-400">
          Manage content distribution across channels
        </p>
      </div>

      {/* Tab Navigation */}
      <div className="flex items-center gap-1 rounded-lg border border-surface-border bg-surface p-1">
        {publishingTabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={cn(
              "flex items-center gap-2 rounded-md px-4 py-2 text-sm font-medium transition-all",
              activeTab === tab.id
                ? "bg-accent-blue text-white shadow-md"
                : "text-navy-300 hover:text-navy-100 hover:bg-surface-light"
            )}
          >
            {tab.icon}
            {tab.label}
            {tab.id === "queue" && (
              <span className="ml-1 flex h-5 w-5 items-center justify-center rounded-full bg-yellow-500/20 text-[10px] font-bold text-yellow-400">
                {mockQueue.length}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Queue Tab */}
      {activeTab === "queue" && (
        <div className="space-y-4">
          {/* Bulk Actions */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <label className="flex cursor-pointer items-center gap-2 text-sm text-navy-300">
                <input
                  type="checkbox"
                  checked={selectedItems.length === mockQueue.length}
                  onChange={toggleAllItems}
                  className="accent-blue-500"
                />
                Select All
              </label>
              {selectedItems.length > 0 && (
                <span className="text-xs text-navy-400">
                  {selectedItems.length} selected
                </span>
              )}
            </div>
            {selectedItems.length > 0 && (
              <Button variant="primary" size="sm">
                <Send className="h-3.5 w-3.5" />
                Publish Selected ({selectedItems.length})
              </Button>
            )}
          </div>

          {/* Queue Items */}
          <div className="space-y-3">
            {mockQueue.map((item) => (
              <Card key={item.id}>
                <CardContent className="p-4">
                  <div className="flex items-center gap-4">
                    <input
                      type="checkbox"
                      checked={selectedItems.includes(item.id)}
                      onChange={() => toggleSelectItem(item.id)}
                      className="accent-blue-500"
                    />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="text-sm font-medium text-navy-100 truncate">
                          {item.title}
                        </h3>
                      </div>
                      <div className="flex items-center gap-2 text-xs text-navy-400">
                        <Badge
                          variant={typeColors[item.type]}
                          className="text-[10px] capitalize"
                        >
                          {item.type.replace("_", " ")}
                        </Badge>
                        <span className="text-navy-600">|</span>
                        <Badge
                          className={cn(
                            "text-[10px] capitalize border",
                            statusColor(item.status)
                          )}
                        >
                          {item.status}
                        </Badge>
                        <span className="text-navy-600">|</span>
                        <span>{item.target_channel}</span>
                        <span className="text-navy-600">|</span>
                        <span>{formatDate(item.created_at)}</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button variant="primary" size="sm">
                        <Send className="h-3.5 w-3.5" />
                        Publish
                      </Button>
                      <Button variant="ghost" size="sm">
                        <X className="h-3.5 w-3.5" />
                        Reject
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Published Tab */}
      {activeTab === "published" && (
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
                      Channel
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      Published
                    </th>
                    <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                      URL
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {mockPublished.map((item) => (
                    <tr
                      key={item.id}
                      className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                    >
                      <td className="p-4 text-sm font-medium text-navy-100 max-w-xs truncate">
                        {item.title}
                      </td>
                      <td className="p-4">
                        <Badge
                          variant={typeColors[item.type]}
                          className="text-[10px] capitalize"
                        >
                          {item.type.replace("_", " ")}
                        </Badge>
                      </td>
                      <td className="p-4 text-sm text-navy-300">{item.channel}</td>
                      <td className="p-4 text-sm text-navy-400">
                        {formatDate(item.published_at)}
                      </td>
                      <td className="p-4">
                        {item.url ? (
                          <a
                            href={item.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-sm text-accent-blue hover:underline"
                          >
                            <ExternalLink className="h-3.5 w-3.5" />
                            View
                          </a>
                        ) : (
                          <span className="text-xs text-navy-500">N/A</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Channels Tab */}
      {activeTab === "channels" && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {mockChannels.map((channel) => (
            <Card key={channel.id}>
              <CardContent className="p-5">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-start gap-3">
                    <div
                      className={cn(
                        "flex h-10 w-10 items-center justify-center rounded-lg border",
                        channelStates[channel.id]
                          ? "bg-accent-blue/10 border-accent-blue/20 text-accent-blue"
                          : "bg-surface-light border-surface-border text-navy-500"
                      )}
                    >
                      {channel.icon}
                    </div>
                    <div>
                      <h3 className="font-semibold text-navy-50">{channel.name}</h3>
                      <p className="text-xs text-navy-400">{channel.description}</p>
                    </div>
                  </div>
                  <button
                    onClick={() => toggleChannel(channel.id)}
                    className={cn(
                      "relative h-6 w-11 rounded-full transition-colors",
                      channelStates[channel.id] ? "bg-accent-blue" : "bg-surface-lighter"
                    )}
                  >
                    <span
                      className={cn(
                        "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                        channelStates[channel.id] ? "left-[22px]" : "left-0.5"
                      )}
                    />
                  </button>
                </div>
                <div className="flex items-center gap-4 text-xs text-navy-400">
                  <div className="flex items-center gap-1">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {channel.items_published} published
                  </div>
                  <div className="flex items-center gap-1">
                    <Calendar className="h-3.5 w-3.5" />
                    Last: {formatDate(channel.last_published)}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
