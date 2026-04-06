"use client";

import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import {
  Upload,
  Link2,
  FileText,
  Linkedin,
  BookOpen,
  Mail,
  Video,
  FileSearch,
  Sparkles,
  X,
  CheckCircle2,
  Loader2,
  ExternalLink,
  Copy,
  Eye,
  AlertCircle,
  Globe,
  Download,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ScoreBadge } from "@/components/ui/score-badge";
import { axiosInstance as api } from "@/lib/api";

const outputTypes = [
  { id: "blog", label: "Blog Post", icon: FileText },
  { id: "linkedin", label: "LinkedIn Post", icon: Linkedin },
  { id: "executive_summary", label: "Executive Summary", icon: BookOpen },
  { id: "newsletter", label: "Newsletter", icon: Mail },
  { id: "video_package", label: "Video Package", icon: Video },
  { id: "research_brief", label: "Research Brief", icon: FileSearch },
];

const toneOptions = [
  { value: "professional_corporate", label: "Professional Corporate" },
  { value: "technical_expert", label: "Technical Expert" },
  { value: "consultant_briefing", label: "Consultant Briefing" },
  { value: "youtube_engaging", label: "YouTube Engaging" },
  { value: "linkedin_professional", label: "LinkedIn Professional" },
  { value: "investor_insight", label: "Investor Insight" },
];

const brandProfiles = [
  { value: "default", label: "Default - Fortress NetGuard" },
  { value: "technical", label: "Technical Blog Voice" },
  { value: "executive", label: "Executive Communications" },
];

interface GeneratedOutput {
  type: string;
  title: string;
  content: string;
  tokens_used?: number;
  model_used?: string;
}

interface AnalysisResult {
  novelty_score?: number;
  technical_significance_score?: number;
  commercial_impact_score?: number;
  hype_score?: number;
  category?: string;
  tags?: string[];
  is_breakthrough?: boolean;
  short_summary?: string;
  key_points?: string[];
}

interface ProcessResult {
  title: string;
  source_url: string;
  content_type: string;
  word_count: number;
  analysis: AnalysisResult;
  outputs: GeneratedOutput[];
}

export default function AnalyzePage() {
  const router = useRouter();
  const [url, setUrl] = useState("");
  const [rawFiles, setRawFiles] = useState<File[]>([]);
  const [uploadedFiles, setUploadedFiles] = useState<{ name: string; size: number; type: string }[]>([]);
  const [selectedOutputs, setSelectedOutputs] = useState<string[]>(["blog", "linkedin", "executive_summary"]);
  const [tone, setTone] = useState("professional_corporate");
  const [brandProfile, setBrandProfile] = useState("default");
  const [expandedOutput, setExpandedOutput] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [result, setResult] = useState<ProcessResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // --- Direct processing mutation (real LLM pipeline) ---
  const processMutation = useMutation({
    mutationFn: async (payload: { url?: string; content?: string; title?: string }) => {
      if (payload.url) {
        const resp = await api.post("/api/v1/process/url", {
          url: payload.url,
          output_types: selectedOutputs,
          tone,
        });
        return resp.data as ProcessResult;
      } else if (payload.content) {
        const resp = await api.post("/api/v1/process/text", {
          content: payload.content,
          title: payload.title || "Uploaded Content",
          output_types: selectedOutputs,
          tone,
        });
        return resp.data as ProcessResult;
      }
      throw new Error("No input provided");
    },
    onSuccess: (data) => {
      setResult(data);
      setError(null);
    },
    onError: (err: any) => {
      const msg = err?.response?.data?.detail || err?.message || "Processing failed";
      setError(msg);
      setResult(null);
    },
  });

  const onDrop = useCallback((acceptedFiles: File[]) => {
    setRawFiles((prev) => [...prev, ...acceptedFiles]);
    setUploadedFiles((prev) => [
      ...prev,
      ...acceptedFiles.map((f) => ({ name: f.name, size: f.size, type: f.type })),
    ]);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "text/plain": [".txt"],
      "text/html": [".html"],
      "text/markdown": [".md"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
      "image/*": [".png", ".jpg", ".jpeg", ".webp"],
      "audio/*": [".mp3", ".wav", ".m4a"],
      "video/*": [".mp4", ".mov"],
    },
    maxSize: 100 * 1024 * 1024,
  });

  const toggleOutput = (id: string) => {
    setSelectedOutputs((prev) =>
      prev.includes(id) ? prev.filter((o) => o !== id) : [...prev, id]
    );
  };

  const removeFile = (index: number) => {
    setUploadedFiles((prev) => prev.filter((_, i) => i !== index));
    setRawFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const handleAnalyze = async () => {
    setResult(null);
    setError(null);

    if (url) {
      processMutation.mutate({ url });
    } else if (rawFiles.length > 0) {
      // Read file content and send as text
      const file = rawFiles[0];
      const text = await file.text();
      processMutation.mutate({ content: text, title: file.name });
    }
  };

  const handleCopy = async (content: string, id: string) => {
    await navigator.clipboard.writeText(content);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleDownloadAll = () => {
    if (!result) return;
    const allContent = result.outputs
      .map((o) => `## ${o.type.replace(/_/g, " ").toUpperCase()}\n\n${o.content}`)
      .join("\n\n---\n\n");
    const header = `# ${result.title}\n\nSource: ${result.source_url}\nType: ${result.content_type}\nWords: ${result.word_count}\n\n---\n\n`;
    const blob = new Blob([header + allContent], { type: "text/markdown" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `techpulse-${result.title.replace(/[^a-zA-Z0-9]/g, "-").slice(0, 40)}.md`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  const overallScore = result?.analysis
    ? Math.round(
        ((result.analysis.novelty_score || 0) * 0.25 +
          (result.analysis.technical_significance_score || 0) * 0.3 +
          (result.analysis.commercial_impact_score || 0) * 0.25 +
          (100 - (result.analysis.hype_score || 0)) * 0.2)
      )
    : 0;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <h2 className="text-xl font-bold text-navy-50">Analyze Content</h2>
        <p className="mt-1 text-sm text-navy-400">
          Upload files or submit URLs for AI-powered analysis and content generation
        </p>
      </div>

      {/* Upload Zone */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Upload className="h-5 w-5 text-accent-blue" />
            <CardTitle>Content Source</CardTitle>
          </div>
          <CardDescription>Drag and drop files or paste a URL to begin analysis</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div
            {...getRootProps()}
            className={`flex min-h-[140px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed transition-all duration-200 ${
              isDragActive
                ? "border-accent-blue bg-accent-blue/10"
                : "border-surface-border bg-surface-light/30 hover:border-accent-blue/50"
            }`}
          >
            <input {...getInputProps()} />
            <Upload className={`mb-3 h-8 w-8 ${isDragActive ? "text-accent-blue" : "text-navy-500"}`} />
            <p className="text-sm text-navy-200">
              Drag & drop files here, or <span className="text-accent-blue">click to browse</span>
            </p>
            <p className="mt-1 text-xs text-navy-500">PDF, DOCX, images, audio, video (max 100MB)</p>
          </div>

          {uploadedFiles.length > 0 && (
            <div className="space-y-2">
              {uploadedFiles.map((file, i) => (
                <div key={i} className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-light p-3">
                  <div className="flex items-center gap-3">
                    <FileText className="h-4 w-4 text-accent-blue" />
                    <div>
                      <p className="text-sm font-medium text-navy-100">{file.name}</p>
                      <p className="text-xs text-navy-400">{formatFileSize(file.size)}</p>
                    </div>
                  </div>
                  <Button variant="ghost" size="sm" onClick={() => removeFile(i)}>
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          )}

          <div className="flex items-end gap-3">
            <div className="flex-1">
              <Input
                label="Or paste a URL"
                placeholder="https://youtube.com/watch?v=... or any article URL"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Output Configuration */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-accent-emerald" />
            <CardTitle>Output Configuration</CardTitle>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          <div>
            <label className="mb-3 block text-sm font-medium text-navy-100">Output Types</label>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {outputTypes.map((type) => {
                const Icon = type.icon;
                const selected = selectedOutputs.includes(type.id);
                return (
                  <button
                    key={type.id}
                    onClick={() => toggleOutput(type.id)}
                    className={`flex items-center gap-3 rounded-lg border p-3 text-left transition-all ${
                      selected
                        ? "border-accent-blue/50 bg-accent-blue/10 text-accent-blue"
                        : "border-surface-border bg-surface-light text-navy-300 hover:bg-surface-lighter"
                    }`}
                  >
                    <Icon className="h-4 w-4 flex-shrink-0" />
                    <span className="text-sm font-medium">{type.label}</span>
                    {selected && <CheckCircle2 className="ml-auto h-4 w-4" />}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <Select label="Tone" options={toneOptions} value={tone} onChange={(e) => setTone(e.target.value)} />
            <Select label="Brand Profile" options={brandProfiles} value={brandProfile} onChange={(e) => setBrandProfile(e.target.value)} />
          </div>

          <Button
            variant="primary"
            size="lg"
            className="w-full gap-2"
            onClick={handleAnalyze}
            loading={processMutation.isPending}
            disabled={(!url && uploadedFiles.length === 0) || selectedOutputs.length === 0 || processMutation.isPending}
          >
            {processMutation.isPending ? (
              <>
                <Loader2 className="h-5 w-5 animate-spin" />
                Analyzing & Generating... (this may take 1-2 minutes)
              </>
            ) : (
              <>
                <Sparkles className="h-5 w-5" />
                Analyze & Generate ({selectedOutputs.length} outputs)
              </>
            )}
          </Button>

          {selectedOutputs.length === 0 && (
            <p className="flex items-center gap-2 text-sm text-yellow-400">
              <AlertCircle className="h-4 w-4" /> Select at least one output type
            </p>
          )}
        </CardContent>
      </Card>

      {/* Processing indicator */}
      {processMutation.isPending && (
        <Card className="border-accent-blue/30">
          <CardContent className="py-8">
            <div className="flex flex-col items-center gap-4">
              <Loader2 className="h-10 w-10 animate-spin text-accent-blue" />
              <div className="text-center">
                <p className="text-lg font-semibold text-navy-50">Processing your content...</p>
                <p className="mt-1 text-sm text-navy-400">
                  Extracting content → Analyzing with AI → Generating {selectedOutputs.length} outputs
                </p>
                <p className="mt-2 text-xs text-navy-500">
                  This typically takes 30-90 seconds depending on content length
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Error */}
      {error && (
        <Card className="border-red-500/30">
          <CardContent className="py-4">
            <div className="flex items-start gap-3">
              <AlertCircle className="h-5 w-5 text-red-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-medium text-red-400">Processing failed</p>
                <p className="mt-1 text-sm text-navy-300">{error}</p>
                <p className="mt-2 text-xs text-navy-500">
                  Make sure your ANTHROPIC_API_KEY or OPENAI_API_KEY is set in the backend .env file.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* === RESULTS === */}
      {result && (
        <div className="space-y-4">
          {/* Analysis Summary */}
          <Card className="border-accent-emerald/30">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <CheckCircle2 className="h-6 w-6 text-accent-emerald" />
                  <div>
                    <CardTitle className="text-lg">{result.title}</CardTitle>
                    <CardDescription>
                      {result.content_type} · {result.word_count.toLocaleString()} words extracted
                    </CardDescription>
                  </div>
                </div>
                <ScoreBadge score={overallScore} size="lg" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                <div className="rounded-lg bg-surface-light p-3 text-center">
                  <p className="text-2xl font-bold text-navy-50">{result.analysis.novelty_score || 0}</p>
                  <p className="text-xs text-navy-400">Novelty</p>
                </div>
                <div className="rounded-lg bg-surface-light p-3 text-center">
                  <p className="text-2xl font-bold text-navy-50">{result.analysis.technical_significance_score || 0}</p>
                  <p className="text-xs text-navy-400">Technical</p>
                </div>
                <div className="rounded-lg bg-surface-light p-3 text-center">
                  <p className="text-2xl font-bold text-navy-50">{result.analysis.commercial_impact_score || 0}</p>
                  <p className="text-xs text-navy-400">Commercial</p>
                </div>
                <div className="rounded-lg bg-surface-light p-3 text-center">
                  <p className="text-2xl font-bold text-navy-50">{result.analysis.hype_score || 0}</p>
                  <p className="text-xs text-navy-400">Hype Level</p>
                </div>
              </div>

              {result.analysis.short_summary && (
                <p className="mt-4 text-sm text-navy-200 leading-relaxed">
                  {result.analysis.short_summary}
                </p>
              )}

              <div className="mt-3 flex flex-wrap gap-2">
                {result.analysis.category && (
                  <Badge variant="blue">{result.analysis.category.replace(/_/g, " ")}</Badge>
                )}
                {result.analysis.is_breakthrough && <Badge variant="green">Breakthrough</Badge>}
                {(result.analysis.tags || []).map((tag) => (
                  <Badge key={tag} variant="gray" className="text-xs">{tag}</Badge>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Generated Outputs */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-5 w-5 text-accent-emerald" />
                  <CardTitle>Generated Content ({result.outputs.length} outputs)</CardTitle>
                </div>
                <Button variant="secondary" size="sm" className="gap-2" onClick={handleDownloadAll}>
                  <Download className="h-4 w-4" />
                  Download All
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {result.outputs.map((output, idx) => {
                const key = `${output.type}-${idx}`;
                const isExpanded = expandedOutput === key;
                return (
                  <div key={key} className="rounded-lg border border-surface-border bg-surface-light overflow-hidden">
                    <div className="flex items-center justify-between p-3 border-b border-surface-border/50">
                      <div className="flex items-center gap-2 min-w-0">
                        <Badge variant="blue" className="capitalize text-xs flex-shrink-0">
                          {output.type.replace(/_/g, " ")}
                        </Badge>
                        <span className="text-sm font-medium text-navy-100 truncate">
                          {output.title}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 flex-shrink-0">
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2 text-xs gap-1"
                          onClick={() => handleCopy(output.content, key)}
                        >
                          {copiedId === key ? (
                            <><CheckCircle2 className="h-3 w-3 text-accent-emerald" /> Copied</>
                          ) : (
                            <><Copy className="h-3 w-3" /> Copy</>
                          )}
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-7 px-2 text-xs gap-1"
                          onClick={() => setExpandedOutput(isExpanded ? null : key)}
                        >
                          <Eye className="h-3 w-3" />
                          {isExpanded ? "Collapse" : "View"}
                        </Button>
                      </div>
                    </div>

                    <div className="p-3">
                      {isExpanded ? (
                        <pre className="whitespace-pre-wrap text-sm text-navy-200 font-sans leading-relaxed">
                          {output.content}
                        </pre>
                      ) : (
                        <p className="text-sm text-navy-300 line-clamp-3">
                          {output.content.replace(/^#+ .+\n\n?/, "").slice(0, 300)}
                          {output.content.length > 300 && "..."}
                        </p>
                      )}
                    </div>

                    {output.tokens_used && (
                      <div className="px-3 pb-2 flex items-center gap-3">
                        <span className="text-xs text-navy-500">{output.tokens_used.toLocaleString()} tokens</span>
                        {output.model_used && <span className="text-xs text-navy-500">· {output.model_used}</span>}
                      </div>
                    )}
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
