"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Camera,
  Clock,
  Copy,
  Download,
  Film,
  Image,
  Layers,
  Monitor,
  Play,
  Plus,
  RefreshCw,
  Tag,
  Type,
  Video,
  X,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { cn, statusColor, formatDate } from "@/lib/utils";

const mockVideo = {
  id: "vid-1",
  title: "Quantum-Resistant Cryptography: The Future of Digital Security",
  status: "ready" as const,
  estimated_duration: 185,
  created_at: "2026-04-03T10:30:00Z",
  script: `[SCENE 1 - 0:00-0:25]
NARRATOR: In a world increasingly dependent on digital infrastructure, a silent revolution is underway. Quantum computing, once a theoretical dream, is rapidly becoming reality — and with it comes an existential threat to the very encryption that protects our data.

[SCENE 2 - 0:25-0:55]
NARRATOR: Traditional cryptographic methods like RSA and elliptic curve cryptography have served us well for decades. But quantum computers, armed with Shor's algorithm, could shatter these defenses in mere minutes. What once would take classical computers billions of years could become trivially easy.

[SCENE 3 - 0:55-1:25]
NARRATOR: Enter post-quantum cryptography. After an eight-year evaluation process, NIST has finalized four groundbreaking algorithms designed to withstand quantum attacks. CRYSTALS-Kyber for key encapsulation. CRYSTALS-Dilithium and FALCON for digital signatures. And SPHINCS+ as a conservative hash-based backup.

[SCENE 4 - 1:25-2:00]
NARRATOR: The transition to quantum-resistant cryptography represents one of the largest infrastructure upgrades in computing history. Organizations must act now — the "harvest now, decrypt later" threat means data encrypted today could be compromised tomorrow.

[SCENE 5 - 2:00-2:35]
NARRATOR: Industry leaders are already beginning their migration. Google, Cloudflare, and Signal have deployed hybrid post-quantum implementations. The question isn't whether to transition, but how quickly your organization can adapt.

[SCENE 6 - 2:35-3:05]
NARRATOR: The quantum cryptography revolution demands immediate action. Those who begin their transition today will be best positioned to protect their digital assets in the coming post-quantum era. The future of security starts now.`,
  scenes: [
    {
      order: 1,
      timestamp: "0:00 - 0:25",
      narration:
        "In a world increasingly dependent on digital infrastructure, a silent revolution is underway. Quantum computing, once a theoretical dream, is rapidly becoming reality.",
      visual_description:
        "Sweeping aerial view of a futuristic data center with glowing blue fiber optic connections. Camera slowly zooms through server racks with quantum computing chips visualized as pulsing energy grids.",
      onscreen_text: "THE QUANTUM THREAT",
      visual_prompt:
        "Futuristic data center interior, blue neon lighting, rows of quantum computing servers with holographic data displays, cinematic wide shot, 8k photorealistic",
      duration_seconds: 25,
      image_url: null,
    },
    {
      order: 2,
      timestamp: "0:25 - 0:55",
      narration:
        "Traditional cryptographic methods like RSA and elliptic curve cryptography have served us well for decades. But quantum computers could shatter these defenses in mere minutes.",
      visual_description:
        "Split screen: left shows traditional lock/encryption symbols shattering; right shows a quantum computer powering up. Animated mathematical formulas dissolving.",
      onscreen_text: "RSA-2048: Vulnerable to 4,000 Qubits",
      visual_prompt:
        "Digital encryption padlock shattering into fragments, quantum wave interference patterns, dark blue and red color scheme, dramatic lighting, 3D render",
      duration_seconds: 30,
      image_url: null,
    },
    {
      order: 3,
      timestamp: "0:55 - 1:25",
      narration:
        "Enter post-quantum cryptography. NIST has finalized four groundbreaking algorithms designed to withstand quantum attacks.",
      visual_description:
        "Animated infographic showing the four NIST algorithms as shield-like structures forming a protective barrier. Each algorithm name appears with its category.",
      onscreen_text: "NIST Post-Quantum Standards",
      visual_prompt:
        "Four glowing shield icons arranged in a grid, each with cryptographic lattice patterns, holographic blue and green color scheme, futuristic UI design, clean minimal",
      duration_seconds: 30,
      image_url: null,
    },
    {
      order: 4,
      timestamp: "1:25 - 2:00",
      narration:
        "The transition to quantum-resistant cryptography represents one of the largest infrastructure upgrades in computing history. Organizations must act now.",
      visual_description:
        "Timeline animation showing the migration phases from 2024 to 2030. Organizations represented as buildings upgrading their security infrastructure in real-time.",
      onscreen_text: "Migration Timeline: 2024-2030",
      visual_prompt:
        "Futuristic city skyline with buildings being upgraded with glowing security shields, timeline overlay graphic, blue and teal color palette, isometric view",
      duration_seconds: 35,
      image_url: null,
    },
    {
      order: 5,
      timestamp: "2:00 - 2:35",
      narration:
        "Industry leaders are already beginning their migration. Google, Cloudflare, and Signal have deployed hybrid post-quantum implementations.",
      visual_description:
        "Logos of tech companies with progress bars showing their quantum migration status. Network diagram showing hybrid encryption handshakes.",
      onscreen_text: "Early Adopters Leading the Way",
      visual_prompt:
        "Corporate technology logos floating in a digital space connected by encrypted data streams, progress bars and status indicators, dark theme with accent lighting",
      duration_seconds: 35,
      image_url: null,
    },
    {
      order: 6,
      timestamp: "2:35 - 3:05",
      narration:
        "The quantum cryptography revolution demands immediate action. Those who begin their transition today will be best positioned to protect their digital assets.",
      visual_description:
        "Closing shot: globe wrapped in a quantum-safe encryption lattice, zooming out to show a secure digital future. Call-to-action overlay.",
      onscreen_text: "Secure Your Future Today",
      visual_prompt:
        "Earth globe wrapped in glowing lattice encryption pattern, quantum particles orbiting, cinematic finale shot, blue and emerald glow, 8k render",
      duration_seconds: 30,
      image_url: null,
    },
  ],
  youtube_metadata: {
    title_options: [
      "Quantum-Resistant Cryptography: Why Your Encryption Will Soon Be Obsolete",
      "The Post-Quantum Revolution: NIST's New Encryption Standards Explained",
      "Is Your Data Safe? The Race for Quantum-Proof Encryption",
    ],
    description:
      "Quantum computing threatens to break modern encryption within the next decade. In this video, we explore NIST's newly finalized post-quantum cryptography standards and what organizations need to do NOW to protect their data.\n\nKey topics covered:\n- The quantum computing threat to RSA and ECC\n- NIST's four post-quantum algorithms (CRYSTALS-Kyber, Dilithium, FALCON, SPHINCS+)\n- Industry migration timelines and early adopters\n- Steps your organization can take today\n\n#QuantumComputing #Cybersecurity #PostQuantum #Encryption #NIST #TechPulse",
    tags: [
      "quantum computing",
      "post-quantum cryptography",
      "NIST standards",
      "cybersecurity",
      "encryption",
      "quantum resistant",
      "CRYSTALS-Kyber",
      "digital security",
      "tech trends 2026",
    ],
    thumbnail_ideas: [
      "Shattered padlock with quantum particles - text: 'YOUR ENCRYPTION IS AT RISK'",
      "Split screen: classical vs quantum computer with VS graphic",
      "NIST shield logo with quantum lattice pattern background",
    ],
  },
};

type TabType = "script" | "storyboard" | "assets" | "youtube";

const tabs: { id: TabType; label: string; icon: React.ReactNode }[] = [
  { id: "script", label: "Script", icon: <Type className="h-4 w-4" /> },
  { id: "storyboard", label: "Storyboard", icon: <Layers className="h-4 w-4" /> },
  { id: "assets", label: "Assets", icon: <Image className="h-4 w-4" /> },
  { id: "youtube", label: "YouTube Metadata", icon: <Monitor className="h-4 w-4" /> },
];

export default function VideoProductionPage() {
  const params = useParams();
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<TabType>("script");
  const [selectedTitle, setSelectedTitle] = useState(0);
  const [editableTags, setEditableTags] = useState(mockVideo.youtube_metadata.tags);
  const [newTag, setNewTag] = useState("");
  const [renderProgress, setRenderProgress] = useState<number | null>(null);

  const scriptWordCount = mockVideo.script.split(/\s+/).filter(Boolean).length;
  const estimatedDuration = `${Math.floor(mockVideo.estimated_duration / 60)}:${String(mockVideo.estimated_duration % 60).padStart(2, "0")}`;

  const handleAddTag = () => {
    if (newTag.trim() && !editableTags.includes(newTag.trim())) {
      setEditableTags([...editableTags, newTag.trim()]);
      setNewTag("");
    }
  };

  const handleRemoveTag = (tag: string) => {
    setEditableTags(editableTags.filter((t) => t !== tag));
  };

  const handleRender = () => {
    setRenderProgress(0);
    const interval = setInterval(() => {
      setRenderProgress((prev) => {
        if (prev === null || prev >= 100) {
          clearInterval(interval);
          return 100;
        }
        return prev + 2;
      });
    }, 200);
  };

  return (
    <div className="space-y-6">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center gap-3">
        <Button variant="ghost" size="icon-sm" onClick={() => router.push("/studio")}>
          <ArrowLeft className="h-4 w-4" />
        </Button>
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-bold text-navy-50 truncate">{mockVideo.title}</h1>
        </div>
        <Badge className={cn("text-xs capitalize border", statusColor(mockVideo.status))}>
          {mockVideo.status}
        </Badge>
        <div className="flex items-center gap-1.5 text-xs text-navy-400">
          <Clock className="h-3.5 w-3.5" />
          {estimatedDuration}
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="flex items-center gap-1 rounded-lg border border-surface-border bg-surface p-1">
        {tabs.map((tab) => (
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
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === "script" && (
        <Card>
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <CardTitle className="flex items-center gap-2">
              <Type className="h-4 w-4 text-accent-blue" />
              Narration Script
            </CardTitle>
            <div className="flex items-center gap-3 text-xs text-navy-400">
              <span>{scriptWordCount} words</span>
              <span className="text-navy-600">|</span>
              <span>Est. {estimatedDuration}</span>
            </div>
          </CardHeader>
          <CardContent>
            <pre className="whitespace-pre-wrap rounded-lg border border-surface-border bg-surface-light p-6 font-sans text-sm leading-relaxed text-navy-200">
              {mockVideo.script}
            </pre>
          </CardContent>
        </Card>
      )}

      {activeTab === "storyboard" && (
        <div className="space-y-4">
          {mockVideo.scenes.map((scene, index) => (
            <Card key={scene.order} className="relative overflow-hidden">
              {/* Timeline connector */}
              {index < mockVideo.scenes.length - 1 && (
                <div className="absolute left-8 top-full h-4 w-0.5 bg-surface-border z-10" />
              )}
              <CardContent className="p-5">
                <div className="flex gap-5">
                  {/* Scene Number */}
                  <div className="flex-shrink-0">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent-blue/20 border border-accent-blue/30">
                      <span className="text-sm font-bold text-accent-blue">
                        {String(scene.order).padStart(2, "0")}
                      </span>
                    </div>
                    <p className="mt-2 text-center text-[10px] text-navy-500">
                      {scene.timestamp}
                    </p>
                  </div>

                  {/* Scene Content */}
                  <div className="flex-1 space-y-3">
                    <div>
                      <p className="mb-1 text-[10px] font-medium uppercase tracking-wider text-navy-500">
                        Narration
                      </p>
                      <p className="text-sm text-navy-200 leading-relaxed">
                        {scene.narration}
                      </p>
                    </div>
                    <div>
                      <p className="mb-1 text-[10px] font-medium uppercase tracking-wider text-navy-500">
                        Visual Description
                      </p>
                      <p className="text-sm text-navy-300 italic leading-relaxed">
                        {scene.visual_description}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-4">
                      <div>
                        <p className="mb-1 text-[10px] font-medium uppercase tracking-wider text-navy-500">
                          On-Screen Text
                        </p>
                        <Badge variant="blue" className="text-xs">
                          {scene.onscreen_text}
                        </Badge>
                      </div>
                      <div>
                        <p className="mb-1 text-[10px] font-medium uppercase tracking-wider text-navy-500">
                          Duration
                        </p>
                        <span className="text-xs text-navy-300">{scene.duration_seconds}s</span>
                      </div>
                    </div>
                    <div>
                      <p className="mb-1 text-[10px] font-medium uppercase tracking-wider text-navy-500">
                        AI Visual Prompt
                      </p>
                      <p className="rounded-md bg-surface-lighter px-3 py-2 text-xs text-navy-400 font-mono">
                        {scene.visual_prompt}
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {activeTab === "assets" && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {mockVideo.scenes.map((scene) => (
            <Card key={scene.order}>
              <CardContent className="p-4">
                {/* Placeholder Thumbnail */}
                <div className="mb-3 flex h-40 items-center justify-center rounded-lg border border-dashed border-surface-border bg-surface-light">
                  {scene.image_url ? (
                    <img
                      src={scene.image_url}
                      alt={`Scene ${scene.order}`}
                      className="h-full w-full rounded-lg object-cover"
                    />
                  ) : (
                    <div className="text-center">
                      <Camera className="mx-auto mb-2 h-8 w-8 text-navy-600" />
                      <p className="text-xs text-navy-500">No image generated</p>
                    </div>
                  )}
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-navy-200">Scene {scene.order}</p>
                    <p className="text-xs text-navy-500">{scene.timestamp}</p>
                  </div>
                  <Button variant="primary" size="sm">
                    <Film className="h-3.5 w-3.5" />
                    Generate
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {activeTab === "youtube" && (
        <div className="space-y-6">
          {/* Title Options */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Title Options</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {mockVideo.youtube_metadata.title_options.map((title, i) => (
                <label
                  key={i}
                  className={cn(
                    "flex cursor-pointer items-start gap-3 rounded-lg border p-3 transition-colors",
                    selectedTitle === i
                      ? "border-accent-blue bg-accent-blue/5"
                      : "border-surface-border hover:border-surface-lighter"
                  )}
                >
                  <input
                    type="radio"
                    name="title"
                    checked={selectedTitle === i}
                    onChange={() => setSelectedTitle(i)}
                    className="mt-0.5 accent-blue-500"
                  />
                  <span className="text-sm text-navy-200">{title}</span>
                </label>
              ))}
            </CardContent>
          </Card>

          {/* SEO Description */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">SEO Description</CardTitle>
            </CardHeader>
            <CardContent>
              <textarea
                defaultValue={mockVideo.youtube_metadata.description}
                className="w-full min-h-[200px] rounded-lg border border-surface-border bg-surface-light p-4 text-sm text-navy-200 leading-relaxed focus:border-accent-blue focus:outline-none focus:ring-1 focus:ring-accent-blue resize-y"
              />
            </CardContent>
          </Card>

          {/* Tags */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Tags</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-2 mb-3">
                {editableTags.map((tag) => (
                  <Badge
                    key={tag}
                    variant="default"
                    className="flex items-center gap-1.5 text-xs pr-1.5"
                  >
                    {tag}
                    <button
                      onClick={() => handleRemoveTag(tag)}
                      className="rounded-full p-0.5 hover:bg-surface-lighter transition-colors"
                    >
                      <X className="h-3 w-3" />
                    </button>
                  </Badge>
                ))}
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  value={newTag}
                  onChange={(e) => setNewTag(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleAddTag()}
                  placeholder="Add a tag..."
                  className="h-8 flex-1 rounded-lg border border-surface-border bg-surface-light px-3 text-sm text-navy-100 placeholder:text-navy-500 focus:border-accent-blue focus:outline-none focus:ring-1 focus:ring-accent-blue"
                />
                <Button variant="secondary" size="sm" onClick={handleAddTag}>
                  <Plus className="h-3.5 w-3.5" />
                  Add
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Thumbnail Ideas */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Thumbnail Text Ideas</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {mockVideo.youtube_metadata.thumbnail_ideas.map((idea, i) => (
                <div
                  key={i}
                  className="flex items-start gap-2 rounded-lg border border-surface-border bg-surface-light p-3"
                >
                  <Image className="mt-0.5 h-4 w-4 flex-shrink-0 text-navy-500" />
                  <p className="text-sm text-navy-300">{idea}</p>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      )}

      {/* Bottom Action Bar */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-wrap items-center gap-3">
            <Button
              variant="primary"
              size="sm"
              onClick={handleRender}
              disabled={renderProgress !== null && renderProgress < 100}
            >
              <Video className="h-3.5 w-3.5" />
              {renderProgress !== null && renderProgress < 100
                ? "Rendering..."
                : "Render Video"}
            </Button>
            {renderProgress !== null && renderProgress < 100 && (
              <div className="flex-1 max-w-xs">
                <Progress value={renderProgress} size="sm" showLabel />
              </div>
            )}
            {renderProgress === 100 && (
              <Badge variant="green" className="text-xs">
                Render Complete
              </Badge>
            )}
            <div className="ml-auto flex items-center gap-3">
              <Button variant="secondary" size="sm">
                <Download className="h-3.5 w-3.5" />
                Export Package
              </Button>
              <Button variant="outline" size="sm">
                <Download className="h-3.5 w-3.5" />
                Download Script
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
