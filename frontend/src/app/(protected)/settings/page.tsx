"use client";

import { useState } from "react";
import {
  Building2,
  Check,
  ChevronDown,
  Globe,
  Link2,
  Mail,
  Mic2,
  Palette,
  Plus,
  Settings2,
  Shield,
  Sliders,
  Star,
  Trash2,
  User,
  UserPlus,
  Users,
  Webhook,
  X,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import {
  Dialog,
  DialogClose,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { cn, formatDate } from "@/lib/utils";

// ---------- Mock Data ----------
const mockBrandProfiles = [
  {
    id: "bp-1",
    name: "TechPulse Default",
    company_name: "TechPulse AI",
    logo_url: "",
    voice_style: "Professional, authoritative, forward-looking",
    narration_gender: "male" as const,
    custom_instructions: "Always mention the source of the intelligence. Use data-driven language.",
    tone_presets: ["professional", "technical", "insightful"],
    is_default: true,
    created_at: "2026-01-15T10:00:00Z",
  },
  {
    id: "bp-2",
    name: "Casual Tech Blog",
    company_name: "TechPulse AI",
    logo_url: "",
    voice_style: "Conversational, approachable, enthusiastic",
    narration_gender: "female" as const,
    custom_instructions: "Use simpler language. Add analogies for complex topics.",
    tone_presets: ["conversational", "enthusiastic", "accessible"],
    is_default: false,
    created_at: "2026-02-20T14:00:00Z",
  },
];

const mockTeamMembers = [
  {
    id: "u-1",
    name: "Ashraf Mohammed",
    email: "ashraf@techpulse.ai",
    role: "admin" as const,
    last_active: "2026-04-05T09:15:00Z",
  },
  {
    id: "u-2",
    name: "Sarah Chen",
    email: "sarah@techpulse.ai",
    role: "editor" as const,
    last_active: "2026-04-04T16:42:00Z",
  },
  {
    id: "u-3",
    name: "James Wilson",
    email: "james@techpulse.ai",
    role: "analyst" as const,
    last_active: "2026-04-03T11:20:00Z",
  },
  {
    id: "u-4",
    name: "Priya Sharma",
    email: "priya@techpulse.ai",
    role: "viewer" as const,
    last_active: "2026-03-28T08:55:00Z",
  },
];

const mockIntegrations = [
  {
    id: "int-wp",
    name: "WordPress",
    icon: <Globe className="h-5 w-5" />,
    description: "Publish blog posts directly to your WordPress site",
    connected: true,
    config: { url: "https://blog.techpulse.ai", api_key: "wp_****_abc123" },
  },
  {
    id: "int-li",
    name: "LinkedIn",
    icon: <Building2 className="h-5 w-5" />,
    description: "Share content to your LinkedIn company page",
    connected: false,
    config: { url: "", api_key: "" },
  },
  {
    id: "int-sg",
    name: "SendGrid",
    icon: <Mail className="h-5 w-5" />,
    description: "Send newsletters and email digests via SendGrid",
    connected: true,
    config: { url: "https://api.sendgrid.com", api_key: "SG.****_xyz789" },
  },
  {
    id: "int-wh",
    name: "Webhook",
    icon: <Webhook className="h-5 w-5" />,
    description: "Send content events to custom webhook endpoints",
    connected: false,
    config: { url: "", api_key: "" },
  },
];

const toneOptions = [
  "professional",
  "conversational",
  "technical",
  "enthusiastic",
  "insightful",
  "accessible",
  "authoritative",
  "analytical",
];

const outputTypeOptions = [
  { value: "blog", label: "Blog Post" },
  { value: "linkedin", label: "LinkedIn Post" },
  { value: "newsletter", label: "Newsletter" },
  { value: "summary", label: "Summary" },
  { value: "research_brief", label: "Research Brief" },
  { value: "video_package", label: "Video Package" },
];

const roleColors: Record<string, "blue" | "purple" | "green" | "yellow"> = {
  admin: "purple",
  editor: "blue",
  analyst: "green",
  viewer: "yellow",
};

type SettingsTab = "brand" | "preferences" | "team" | "integrations";

const settingsTabs: { id: SettingsTab; label: string; icon: React.ReactNode }[] = [
  { id: "brand", label: "Brand Profiles", icon: <Palette className="h-4 w-4" /> },
  { id: "preferences", label: "Preferences", icon: <Sliders className="h-4 w-4" /> },
  { id: "team", label: "Team Members", icon: <Users className="h-4 w-4" /> },
  { id: "integrations", label: "Integrations", icon: <Link2 className="h-4 w-4" /> },
];

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState<SettingsTab>("brand");
  const [brandProfiles, setBrandProfiles] = useState(mockBrandProfiles);
  const [showBrandDialog, setShowBrandDialog] = useState(false);
  const [editingProfile, setEditingProfile] = useState<(typeof mockBrandProfiles)[0] | null>(null);
  const [showInviteDialog, setShowInviteDialog] = useState(false);
  const [showIntegrationDialog, setShowIntegrationDialog] = useState<string | null>(null);

  // Preferences state
  const [defaultTone, setDefaultTone] = useState("professional");
  const [selectedOutputTypes, setSelectedOutputTypes] = useState(["blog", "summary", "newsletter"]);
  const [autoAlert, setAutoAlert] = useState(true);
  const [autoGeneration, setAutoGeneration] = useState(false);
  const [alertThreshold, setAlertThreshold] = useState(70);
  const [emailNotifications, setEmailNotifications] = useState(true);

  // Brand dialog form state
  const [formName, setFormName] = useState("");
  const [formCompany, setFormCompany] = useState("");
  const [formLogoUrl, setFormLogoUrl] = useState("");
  const [formVoice, setFormVoice] = useState("");
  const [formGender, setFormGender] = useState<"male" | "female">("male");
  const [formInstructions, setFormInstructions] = useState("");
  const [formTones, setFormTones] = useState<string[]>([]);

  const openCreateProfile = () => {
    setEditingProfile(null);
    setFormName("");
    setFormCompany("");
    setFormLogoUrl("");
    setFormVoice("");
    setFormGender("male");
    setFormInstructions("");
    setFormTones([]);
    setShowBrandDialog(true);
  };

  const openEditProfile = (profile: (typeof mockBrandProfiles)[0]) => {
    setEditingProfile(profile);
    setFormName(profile.name);
    setFormCompany(profile.company_name);
    setFormLogoUrl(profile.logo_url);
    setFormVoice(profile.voice_style);
    setFormGender(profile.narration_gender);
    setFormInstructions(profile.custom_instructions);
    setFormTones(profile.tone_presets);
    setShowBrandDialog(true);
  };

  const toggleOutputType = (type: string) => {
    setSelectedOutputTypes((prev) =>
      prev.includes(type) ? prev.filter((t) => t !== type) : [...prev, type]
    );
  };

  const toggleTone = (tone: string) => {
    setFormTones((prev) =>
      prev.includes(tone) ? prev.filter((t) => t !== tone) : [...prev, tone]
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-navy-50">Settings</h2>
        <p className="mt-1 text-sm text-navy-400">Manage your workspace configuration</p>
      </div>

      {/* Tab Navigation */}
      <div className="flex items-center gap-1 rounded-lg border border-surface-border bg-surface p-1">
        {settingsTabs.map((tab) => (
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

      {/* Brand Profiles Tab */}
      {activeTab === "brand" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-navy-400">
              Define voice and tone profiles for content generation
            </p>
            <Button variant="primary" size="sm" onClick={openCreateProfile}>
              <Plus className="h-3.5 w-3.5" />
              Create Profile
            </Button>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {brandProfiles.map((profile) => (
              <Card key={profile.id}>
                <CardContent className="p-5">
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold text-navy-50">{profile.name}</h3>
                        {profile.is_default && (
                          <Badge variant="green" className="text-[10px]">
                            <Star className="mr-1 h-2.5 w-2.5" />
                            Default
                          </Badge>
                        )}
                      </div>
                      <p className="mt-0.5 text-xs text-navy-400">{profile.company_name}</p>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => openEditProfile(profile)}
                    >
                      Edit
                    </Button>
                  </div>
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-xs">
                      <Mic2 className="h-3.5 w-3.5 text-navy-500" />
                      <span className="text-navy-300">{profile.voice_style}</span>
                    </div>
                    <div className="flex items-center gap-2 text-xs">
                      <User className="h-3.5 w-3.5 text-navy-500" />
                      <span className="text-navy-300 capitalize">
                        {profile.narration_gender} narration
                      </span>
                    </div>
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {profile.tone_presets.map((tone) => (
                        <Badge key={tone} variant="default" className="text-[10px] capitalize">
                          {tone}
                        </Badge>
                      ))}
                    </div>
                  </div>
                  {!profile.is_default && (
                    <div className="mt-4 pt-3 border-t border-surface-border flex items-center gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setBrandProfiles((prev) =>
                            prev.map((p) => ({
                              ...p,
                              is_default: p.id === profile.id,
                            }))
                          );
                        }}
                      >
                        <Star className="h-3.5 w-3.5" />
                        Set Default
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Preferences Tab */}
      {activeTab === "preferences" && (
        <div className="space-y-6 max-w-2xl">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Content Generation</CardTitle>
              <CardDescription>Configure default settings for content generation</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Default Tone */}
              <Select
                label="Default Tone"
                options={toneOptions.map((t) => ({
                  value: t,
                  label: t.charAt(0).toUpperCase() + t.slice(1),
                }))}
                value={defaultTone}
                onChange={(e) => setDefaultTone(e.target.value)}
              />

              {/* Default Output Types */}
              <div className="space-y-1.5">
                <label className="block text-sm font-medium text-navy-100">
                  Default Output Types
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {outputTypeOptions.map((opt) => (
                    <label
                      key={opt.value}
                      className={cn(
                        "flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 text-sm transition-colors",
                        selectedOutputTypes.includes(opt.value)
                          ? "border-accent-blue bg-accent-blue/10 text-navy-100"
                          : "border-surface-border text-navy-300 hover:border-surface-lighter"
                      )}
                    >
                      <input
                        type="checkbox"
                        checked={selectedOutputTypes.includes(opt.value)}
                        onChange={() => toggleOutputType(opt.value)}
                        className="accent-blue-500"
                      />
                      {opt.label}
                    </label>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Automation</CardTitle>
              <CardDescription>Configure automatic alerts and content generation</CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              {/* Auto Alert Toggle */}
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-navy-100">Auto Alerts</p>
                  <p className="text-xs text-navy-400">
                    Automatically send alerts for high-scoring items
                  </p>
                </div>
                <button
                  onClick={() => setAutoAlert(!autoAlert)}
                  className={cn(
                    "relative h-6 w-11 rounded-full transition-colors",
                    autoAlert ? "bg-accent-blue" : "bg-surface-lighter"
                  )}
                >
                  <span
                    className={cn(
                      "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                      autoAlert ? "left-[22px]" : "left-0.5"
                    )}
                  />
                </button>
              </div>

              {/* Auto Generation Toggle */}
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-navy-100">Auto Generation</p>
                  <p className="text-xs text-navy-400">
                    Automatically generate content for scored items
                  </p>
                </div>
                <button
                  onClick={() => setAutoGeneration(!autoGeneration)}
                  className={cn(
                    "relative h-6 w-11 rounded-full transition-colors",
                    autoGeneration ? "bg-accent-blue" : "bg-surface-lighter"
                  )}
                >
                  <span
                    className={cn(
                      "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                      autoGeneration ? "left-[22px]" : "left-0.5"
                    )}
                  />
                </button>
              </div>

              {/* Alert Threshold Slider */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <label className="text-sm font-medium text-navy-100">
                    Alert Threshold
                  </label>
                  <span className="text-sm font-medium text-accent-blue">{alertThreshold}</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={alertThreshold}
                  onChange={(e) => setAlertThreshold(Number(e.target.value))}
                  className="w-full accent-blue-500"
                />
                <div className="flex items-center justify-between text-xs text-navy-500">
                  <span>0 (All items)</span>
                  <span>100 (Critical only)</span>
                </div>
              </div>

              {/* Email Notifications Toggle */}
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-navy-100">Email Notifications</p>
                  <p className="text-xs text-navy-400">Receive alerts via email</p>
                </div>
                <button
                  onClick={() => setEmailNotifications(!emailNotifications)}
                  className={cn(
                    "relative h-6 w-11 rounded-full transition-colors",
                    emailNotifications ? "bg-accent-blue" : "bg-surface-lighter"
                  )}
                >
                  <span
                    className={cn(
                      "absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform shadow-sm",
                      emailNotifications ? "left-[22px]" : "left-0.5"
                    )}
                  />
                </button>
              </div>
            </CardContent>
          </Card>

          <div className="flex justify-end">
            <Button variant="primary" size="sm">
              <Check className="h-3.5 w-3.5" />
              Save Preferences
            </Button>
          </div>
        </div>
      )}

      {/* Team Members Tab */}
      {activeTab === "team" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-navy-400">
              Manage team members and their roles
            </p>
            <Button variant="primary" size="sm" onClick={() => setShowInviteDialog(true)}>
              <UserPlus className="h-3.5 w-3.5" />
              Invite Member
            </Button>
          </div>
          <Card>
            <CardContent className="p-0">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-surface-border text-left">
                      <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                        Name
                      </th>
                      <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                        Email
                      </th>
                      <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                        Role
                      </th>
                      <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                        Last Active
                      </th>
                      <th className="p-4 text-xs font-medium text-navy-400 uppercase tracking-wider">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {mockTeamMembers.map((member) => (
                      <tr
                        key={member.id}
                        className="border-b border-surface-border/30 transition-colors hover:bg-surface-light/30"
                      >
                        <td className="p-4">
                          <div className="flex items-center gap-3">
                            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-blue/20 text-xs font-bold text-accent-blue">
                              {member.name
                                .split(" ")
                                .map((n) => n[0])
                                .join("")}
                            </div>
                            <span className="text-sm font-medium text-navy-100">
                              {member.name}
                            </span>
                          </div>
                        </td>
                        <td className="p-4 text-sm text-navy-300">{member.email}</td>
                        <td className="p-4">
                          <Badge
                            variant={roleColors[member.role]}
                            className="text-[10px] capitalize"
                          >
                            {member.role}
                          </Badge>
                        </td>
                        <td className="p-4 text-sm text-navy-400">
                          {formatDate(member.last_active, "MMM d, h:mm a")}
                        </td>
                        <td className="p-4">
                          <Select
                            options={[
                              { value: "admin", label: "Admin" },
                              { value: "editor", label: "Editor" },
                              { value: "analyst", label: "Analyst" },
                              { value: "viewer", label: "Viewer" },
                            ]}
                            value={member.role}
                            className="h-8 text-xs w-28"
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Integrations Tab */}
      {activeTab === "integrations" && (
        <div className="space-y-4">
          <p className="text-sm text-navy-400">
            Connect external services for publishing and notifications
          </p>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {mockIntegrations.map((integration) => (
              <Card key={integration.id}>
                <CardContent className="p-5">
                  <div className="flex items-start gap-4">
                    <div
                      className={cn(
                        "flex h-10 w-10 items-center justify-center rounded-lg border",
                        integration.connected
                          ? "bg-accent-emerald/10 border-emerald-500/30 text-emerald-400"
                          : "bg-surface-light border-surface-border text-navy-400"
                      )}
                    >
                      {integration.icon}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold text-navy-50">{integration.name}</h3>
                        <div
                          className={cn(
                            "h-2 w-2 rounded-full",
                            integration.connected ? "bg-emerald-400" : "bg-navy-600"
                          )}
                        />
                        <span className="text-xs text-navy-400">
                          {integration.connected ? "Connected" : "Disconnected"}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-navy-400">{integration.description}</p>
                    </div>
                  </div>
                  <div className="mt-4 pt-3 border-t border-surface-border">
                    <Button
                      variant={integration.connected ? "outline" : "primary"}
                      size="sm"
                      onClick={() => setShowIntegrationDialog(integration.id)}
                    >
                      {integration.connected ? "Configure" : "Connect"}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Brand Profile Dialog */}
      <Dialog open={showBrandDialog} onClose={() => setShowBrandDialog(false)} className="max-w-xl">
        <DialogClose onClose={() => setShowBrandDialog(false)} />
        <DialogHeader>
          <DialogTitle>
            {editingProfile ? "Edit Brand Profile" : "Create Brand Profile"}
          </DialogTitle>
          <DialogDescription>
            Define voice and tone settings for content generation
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4 max-h-[60vh] overflow-y-auto pr-1">
          <Input
            label="Profile Name"
            value={formName}
            onChange={(e) => setFormName(e.target.value)}
            placeholder="e.g., TechPulse Default"
          />
          <Input
            label="Company Name"
            value={formCompany}
            onChange={(e) => setFormCompany(e.target.value)}
            placeholder="e.g., TechPulse AI"
          />
          <Input
            label="Logo URL"
            value={formLogoUrl}
            onChange={(e) => setFormLogoUrl(e.target.value)}
            placeholder="https://..."
          />
          <Input
            label="Voice Style"
            value={formVoice}
            onChange={(e) => setFormVoice(e.target.value)}
            placeholder="e.g., Professional, authoritative"
          />
          <div className="space-y-1.5">
            <label className="block text-sm font-medium text-navy-100">Narration Gender</label>
            <div className="flex items-center gap-4">
              <label className="flex items-center gap-2 text-sm text-navy-200">
                <input
                  type="radio"
                  name="gender"
                  checked={formGender === "male"}
                  onChange={() => setFormGender("male")}
                  className="accent-blue-500"
                />
                Male
              </label>
              <label className="flex items-center gap-2 text-sm text-navy-200">
                <input
                  type="radio"
                  name="gender"
                  checked={formGender === "female"}
                  onChange={() => setFormGender("female")}
                  className="accent-blue-500"
                />
                Female
              </label>
            </div>
          </div>
          <div className="space-y-1.5">
            <label className="block text-sm font-medium text-navy-100">Custom Instructions</label>
            <textarea
              value={formInstructions}
              onChange={(e) => setFormInstructions(e.target.value)}
              placeholder="Additional instructions for content generation..."
              rows={3}
              className="w-full rounded-lg border border-surface-border bg-surface-light px-3 py-2 text-sm text-navy-50 placeholder:text-navy-400 focus:border-accent-blue focus:outline-none focus:ring-2 focus:ring-accent-blue resize-y"
            />
          </div>
          <div className="space-y-1.5">
            <label className="block text-sm font-medium text-navy-100">Tone Presets</label>
            <div className="flex flex-wrap gap-2">
              {toneOptions.map((tone) => (
                <label
                  key={tone}
                  className={cn(
                    "flex cursor-pointer items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs capitalize transition-colors",
                    formTones.includes(tone)
                      ? "border-accent-blue bg-accent-blue/10 text-accent-blue"
                      : "border-surface-border text-navy-400 hover:border-surface-lighter"
                  )}
                >
                  <input
                    type="checkbox"
                    checked={formTones.includes(tone)}
                    onChange={() => toggleTone(tone)}
                    className="sr-only"
                  />
                  {formTones.includes(tone) && <Check className="h-3 w-3" />}
                  {tone}
                </label>
              ))}
            </div>
          </div>
        </div>
        <DialogFooter>
          <Button variant="ghost" size="sm" onClick={() => setShowBrandDialog(false)}>
            Cancel
          </Button>
          <Button variant="primary" size="sm" onClick={() => setShowBrandDialog(false)}>
            {editingProfile ? "Update Profile" : "Create Profile"}
          </Button>
        </DialogFooter>
      </Dialog>

      {/* Invite Member Dialog */}
      <Dialog open={showInviteDialog} onClose={() => setShowInviteDialog(false)}>
        <DialogClose onClose={() => setShowInviteDialog(false)} />
        <DialogHeader>
          <DialogTitle>Invite Team Member</DialogTitle>
          <DialogDescription>
            Send an invitation to join your workspace
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4">
          <Input label="Email Address" type="email" placeholder="colleague@company.com" />
          <Select
            label="Role"
            options={[
              { value: "editor", label: "Editor" },
              { value: "analyst", label: "Analyst" },
              { value: "viewer", label: "Viewer" },
            ]}
            placeholder="Select a role"
          />
        </div>
        <DialogFooter>
          <Button variant="ghost" size="sm" onClick={() => setShowInviteDialog(false)}>
            Cancel
          </Button>
          <Button variant="primary" size="sm" onClick={() => setShowInviteDialog(false)}>
            <Mail className="h-3.5 w-3.5" />
            Send Invite
          </Button>
        </DialogFooter>
      </Dialog>

      {/* Integration Config Dialog */}
      <Dialog
        open={showIntegrationDialog !== null}
        onClose={() => setShowIntegrationDialog(null)}
      >
        <DialogClose onClose={() => setShowIntegrationDialog(null)} />
        <DialogHeader>
          <DialogTitle>
            Configure{" "}
            {mockIntegrations.find((i) => i.id === showIntegrationDialog)?.name}
          </DialogTitle>
          <DialogDescription>
            Enter connection details for this integration
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4">
          <Input label="Endpoint URL" placeholder="https://..." />
          <Input label="API Key" type="password" placeholder="Enter your API key" />
        </div>
        <DialogFooter>
          <Button variant="ghost" size="sm" onClick={() => setShowIntegrationDialog(null)}>
            Cancel
          </Button>
          <Button variant="primary" size="sm" onClick={() => setShowIntegrationDialog(null)}>
            <Check className="h-3.5 w-3.5" />
            Save Connection
          </Button>
        </DialogFooter>
      </Dialog>
    </div>
  );
}
