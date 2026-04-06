import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import { format, formatDistanceToNow } from "date-fns";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date, pattern: string = "MMM d, yyyy") {
  return format(new Date(date), pattern);
}

export function formatRelativeDate(date: string | Date) {
  return formatDistanceToNow(new Date(date), { addSuffix: true });
}

export function truncate(str: string, length: number = 100) {
  if (str.length <= length) return str;
  return str.slice(0, length).trimEnd() + "...";
}

export function scoreColor(score: number): string {
  if (score >= 80) return "text-red-400";
  if (score >= 60) return "text-yellow-400";
  if (score >= 40) return "text-blue-400";
  return "text-emerald-400";
}

export function scoreBgColor(score: number): string {
  if (score >= 80) return "bg-red-500/20 border-red-500/30";
  if (score >= 60) return "bg-yellow-500/20 border-yellow-500/30";
  if (score >= 40) return "bg-blue-500/20 border-blue-500/30";
  return "bg-emerald-500/20 border-emerald-500/30";
}

export function statusColor(status: string): string {
  switch (status) {
    case "completed":
    case "published":
    case "active":
      return "bg-emerald-500/20 text-emerald-400 border-emerald-500/30";
    case "processing":
    case "in_progress":
    case "generating":
      return "bg-blue-500/20 text-blue-400 border-blue-500/30";
    case "queued":
    case "pending":
      return "bg-yellow-500/20 text-yellow-400 border-yellow-500/30";
    case "failed":
    case "error":
      return "bg-red-500/20 text-red-400 border-red-500/30";
    case "draft":
      return "bg-gray-500/20 text-gray-400 border-gray-500/30";
    default:
      return "bg-gray-500/20 text-gray-400 border-gray-500/30";
  }
}
