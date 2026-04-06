"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Calendar,
  Check,
  ChevronDown,
  ClipboardCopy,
  Download,
  Edit3,
  Eye,
  FileText,
  Link2,
  RefreshCw,
  Tag,
  Trash2,
  Upload,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ScoreBadge } from "@/components/ui/score-badge";
import {
  Dialog,
  DialogClose,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { cn, statusColor, formatDate } from "@/lib/utils";

// Mock data for the content detail
const mockContent = {
  id: "1",
  title: "The Rise of Quantum-Resistant Cryptography",
  content_type: "blog" as const,
  status: "draft" as const,
  tone: "Professional & Technical",
  created_at: "2026-04-03T10:30:00Z",
  updated_at: "2026-04-04T15:22:00Z",
  brand_profile: "TechPulse Default",
  intelligence_item_id: "int-42",
  intelligence_item_title: "NIST Finalizes Post-Quantum Cryptography Standards",
  categories: ["Cybersecurity", "Quantum Computing"],
  tags: ["encryption", "post-quantum", "NIST", "lattice-based", "cryptography"],
  scores: {
    novelty: 87,
    technical: 92,
    commercial: 74,
    overall: 85,
  },
  generation_metadata: {
    model: "claude-3.5-sonnet",
    tokens_used: 4280,
    generated_at: "2026-04-03T10:30:00Z",
  },
  body: `# The Rise of Quantum-Resistant Cryptography

## Introduction

As quantum computing advances toward practical viability, the cryptographic foundations of our digital infrastructure face an unprecedented threat. The race to develop and deploy quantum-resistant algorithms has entered a critical phase, with NIST's recent finalization of post-quantum cryptography standards marking a pivotal milestone.

## The Quantum Threat

Traditional public-key cryptography, including RSA and ECC, relies on mathematical problems that quantum computers could solve exponentially faster than classical machines. Shor's algorithm, when run on a sufficiently powerful quantum computer, could break these schemes in polynomial time.

### Key Vulnerabilities

- **RSA-2048**: Estimated to require approximately 4,000 logical qubits to break
- **ECC-256**: Even more vulnerable, requiring fewer quantum resources
- **Diffie-Hellman**: Key exchange protocols equally at risk

## NIST's Post-Quantum Standards

After an eight-year evaluation process, NIST has finalized four primary algorithms:

1. **CRYSTALS-Kyber** (ML-KEM) - Key encapsulation mechanism based on module lattice problems
2. **CRYSTALS-Dilithium** (ML-DSA) - Digital signature scheme using lattice-based cryptography
3. **FALCON** - Compact digital signatures using NTRU lattices
4. **SPHINCS+** (SLH-DSA) - Hash-based signature scheme as a conservative backup

## Industry Impact

The transition to post-quantum cryptography represents one of the largest infrastructure upgrades in computing history. Organizations must begin planning their migration strategies now, as the "harvest now, decrypt later" threat means sensitive data encrypted today could be compromised once large-scale quantum computers become available.

### Migration Timeline

| Phase | Timeline | Action |
|-------|----------|--------|
| Assessment | 2024-2025 | Inventory cryptographic assets |
| Planning | 2025-2026 | Develop migration roadmap |
| Testing | 2026-2027 | Pilot hybrid implementations |
| Deployment | 2027-2030 | Full production rollout |

## Conclusion

The quantum cryptography revolution is not a distant future concern -- it demands immediate action. Organizations that begin their transition to quantum-resistant algorithms today will be best positioned to protect their digital assets in the post-quantum era.`,
};

const typeColors: Record<string, "blue" | "purple" | "green" | "yellow" | "red" | "gray"> = {
  blog: "blue",
  linkedin: "purple",
  newsletter: "green",
  summary: "yellow",
  research_brief: "red",
  video_package: "gray",
};

function simpleMarkdownToHtml(md: string): string {
  let html = md
    // Headers
    .replace(/^### (.+)$/gm, '<h3 class="text-lg font-semibold text-navy-50 mt-6 mb-2">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 class="text-xl font-semibold text-navy-50 mt-8 mb-3">$1</h2>')
    .replace(/^# (.+)$/gm, '<h1 class="text-2xl font-bold text-navy-50 mt-6 mb-4">$1</h1>')
    // Bold
    .replace(/\*\*(.+?)\*\*/g, '<strong class="text-navy-100 font-semibold">$1</strong>')
    // Italic
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    // Unordered lists
    .replace(/^- (.+)$/gm, '<li class="ml-4 text-navy-200 list-disc">$1</li>')
    // Ordered lists
    .replace(/^\d+\. (.+)$/gm, '<li class="ml-4 text-navy-200 list-decimal">$1</li>')
    // Table rows (basic)
    .replace(/^\|(.+)\|$/gm, (match) => {
      if (match.includes("---")) return "";
      const cells = match
        .split("|")
        .filter(Boolean)
        .map((c) => c.trim());
      const isHeader = match === match;
      const tag = "td";
      return `<tr>${cells.map((c) => `<${tag} class="border border-surface-border px-3 py-2 text-sm text-navy-200">${c}</${tag}>`).join("")}</tr>`;
    })
    // Code blocks
    .replace(/`(.+?)`/g, '<code class="bg-surface-lighter px-1.5 py-0.5 rounded text-accent-blue text-sm">$1</code>')
    // Paragraphs
    .replace(/^(?!<[hlutrd]|$)(.+)$/gm, '<p class="text-navy-200 leading-relaxed mb-3">$1</p>')
    // Double newlines
    .replace(/\n\n/g, "\n");

  // Wrap table rows
  if (html.includes("<tr>")) {
    html = html.replace(
      /(<tr>[\s\S]*?<\/tr>)/g,
      '<table class="w-full border-collapse border border-surface-border my-4">$1</table>'
    );
  }

  return html;
}

export default function ContentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [isEditing, setIsEditing] = useState(false);
  const [editedBody, setEditedBody] = useState(mockContent.body);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [showPublishMenu, setShowPublishMenu] = useState(false);
  const [copied, setCopied] = useState(false);

  const wordCount = editedBody.split(/\s+/).filter(Boolean).length;
  const readingTime = Math.max(1, Math.ceil(wordCount / 200));

  const handleCopy = () => {
    navigator.clipboard.writeText(editedBody);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadMarkdown = () => {
    const blob = new Blob([editedBody], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${mockContent.title.replace(/\s+/g, "-").toLowerCase()}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center gap-3">
        <Button variant="ghost" size="icon-sm" onClick={() => router.push("/studio")}>
          <ArrowLeft className="h-4 w-4" />
        </Button>
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-bold text-navy-50 truncate">{mockContent.title}</h1>
        </div>
        <Badge className={cn("text-xs capitalize border", statusColor(mockContent.status))}>
          {mockContent.status}
        </Badge>
        <Badge variant={typeColors[mockContent.content_type]} className="text-xs capitalize">
          {mockContent.content_type.replace("_", " ")}
        </Badge>
        <div className="flex items-center gap-1.5 text-xs text-navy-400">
          <Calendar className="h-3.5 w-3.5" />
          {formatDate(mockContent.created_at)}
        </div>
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Column - Content Viewer/Editor */}
        <div className="lg:col-span-2 space-y-4">
          <Card>
            <CardHeader className="flex-row items-center justify-between space-y-0 pb-4">
              <div className="flex items-center gap-3">
                <Button
                  variant={isEditing ? "primary" : "secondary"}
                  size="sm"
                  onClick={() => setIsEditing(!isEditing)}
                >
                  {isEditing ? (
                    <>
                      <Eye className="h-3.5 w-3.5" />
                      Preview
                    </>
                  ) : (
                    <>
                      <Edit3 className="h-3.5 w-3.5" />
                      Edit
                    </>
                  )}
                </Button>
              </div>
              <div className="flex items-center gap-3 text-xs text-navy-400">
                <span>{wordCount.toLocaleString()} words</span>
                <span className="text-navy-600">|</span>
                <span>{readingTime} min read</span>
              </div>
            </CardHeader>
            <CardContent>
              {isEditing ? (
                <textarea
                  value={editedBody}
                  onChange={(e) => setEditedBody(e.target.value)}
                  className="w-full min-h-[600px] rounded-lg border border-surface-border bg-surface-light p-4 text-sm text-navy-100 font-mono leading-relaxed focus:border-accent-blue focus:outline-none focus:ring-1 focus:ring-accent-blue resize-y"
                  spellCheck={false}
                />
              ) : (
                <div
                  className="prose-dark min-h-[600px]"
                  dangerouslySetInnerHTML={{
                    __html: simpleMarkdownToHtml(editedBody),
                  }}
                />
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column - Metadata Sidebar */}
        <div className="space-y-4">
          {/* Source Link */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-sm">
                <Link2 className="h-4 w-4 text-accent-blue" />
                Source Intelligence
              </CardTitle>
            </CardHeader>
            <CardContent>
              <button className="text-sm text-accent-blue hover:underline text-left">
                {mockContent.intelligence_item_title}
              </button>
              <p className="mt-1 text-xs text-navy-500">
                ID: {mockContent.intelligence_item_id}
              </p>
            </CardContent>
          </Card>

          {/* Analysis Scores */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Analysis Scores</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(mockContent.scores).map(([key, value]) => (
                  <div key={key} className="flex items-center justify-between">
                    <span className="text-sm capitalize text-navy-300">{key}</span>
                    <ScoreBadge score={value} size="sm" />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Categories & Tags */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Categories & Tags</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div>
                <p className="mb-1.5 text-xs font-medium text-navy-400 uppercase tracking-wider">
                  Categories
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {mockContent.categories.map((cat) => (
                    <Badge key={cat} variant="blue" className="text-[10px]">
                      {cat}
                    </Badge>
                  ))}
                </div>
              </div>
              <div>
                <p className="mb-1.5 text-xs font-medium text-navy-400 uppercase tracking-wider">
                  Tags
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {mockContent.tags.map((tag) => (
                    <Badge key={tag} variant="default" className="text-[10px]">
                      <Tag className="mr-1 h-2.5 w-2.5" />
                      {tag}
                    </Badge>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Tone & Brand */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Tone & Brand</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-navy-400">Tone</span>
                <span className="text-sm text-navy-200">{mockContent.tone}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-navy-400">Brand Profile</span>
                <span className="text-sm text-navy-200">{mockContent.brand_profile}</span>
              </div>
            </CardContent>
          </Card>

          {/* Generation Metadata */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Generation Info</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-navy-400">Model</span>
                <span className="text-sm text-navy-200">
                  {mockContent.generation_metadata.model}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-navy-400">Tokens Used</span>
                <span className="text-sm text-navy-200">
                  {mockContent.generation_metadata.tokens_used.toLocaleString()}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-navy-400">Generated</span>
                <span className="text-sm text-navy-200">
                  {formatDate(mockContent.generation_metadata.generated_at)}
                </span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Bottom Action Bar */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-wrap items-center gap-3">
            <Button variant="secondary" size="sm" onClick={handleCopy}>
              {copied ? (
                <>
                  <Check className="h-3.5 w-3.5" />
                  Copied!
                </>
              ) : (
                <>
                  <ClipboardCopy className="h-3.5 w-3.5" />
                  Copy to Clipboard
                </>
              )}
            </Button>
            <Button variant="secondary" size="sm" onClick={handleDownloadMarkdown}>
              <Download className="h-3.5 w-3.5" />
              Download .md
            </Button>
            <Button variant="secondary" size="sm" disabled>
              <FileText className="h-3.5 w-3.5" />
              Download PDF
            </Button>

            {/* Publish Dropdown */}
            <div className="relative">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => setShowPublishMenu(!showPublishMenu)}
              >
                <Upload className="h-3.5 w-3.5" />
                Publish
                <ChevronDown className="h-3 w-3" />
              </Button>
              {showPublishMenu && (
                <div className="absolute bottom-full left-0 mb-2 w-48 rounded-lg border border-surface-border bg-surface shadow-xl shadow-black/30 z-10">
                  <button
                    className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-navy-200 hover:bg-surface-light transition-colors rounded-t-lg"
                    onClick={() => setShowPublishMenu(false)}
                  >
                    WordPress
                    <Badge variant="gray" className="ml-auto text-[10px]">
                      Soon
                    </Badge>
                  </button>
                  <button
                    className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-navy-200 hover:bg-surface-light transition-colors rounded-b-lg"
                    onClick={() => setShowPublishMenu(false)}
                  >
                    LinkedIn
                    <Badge variant="gray" className="ml-auto text-[10px]">
                      Soon
                    </Badge>
                  </button>
                </div>
              )}
            </div>

            <div className="ml-auto flex items-center gap-3">
              <Button variant="outline" size="sm">
                <RefreshCw className="h-3.5 w-3.5" />
                Regenerate
              </Button>
              <Button
                variant="destructive"
                size="sm"
                onClick={() => setShowDeleteDialog(true)}
              >
                <Trash2 className="h-3.5 w-3.5" />
                Delete
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Delete Confirmation Dialog */}
      <Dialog open={showDeleteDialog} onClose={() => setShowDeleteDialog(false)}>
        <DialogClose onClose={() => setShowDeleteDialog(false)} />
        <DialogHeader>
          <DialogTitle>Delete Content</DialogTitle>
          <DialogDescription>
            Are you sure you want to delete &quot;{mockContent.title}&quot;? This action cannot be
            undone.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button variant="ghost" size="sm" onClick={() => setShowDeleteDialog(false)}>
            Cancel
          </Button>
          <Button
            variant="destructive"
            size="sm"
            onClick={() => {
              setShowDeleteDialog(false);
              router.push("/studio");
            }}
          >
            Delete
          </Button>
        </DialogFooter>
      </Dialog>
    </div>
  );
}
