import { cn, scoreBgColor, scoreColor } from "@/lib/utils";

interface ScoreBadgeProps {
  score: number;
  size?: "sm" | "md" | "lg";
  showLabel?: boolean;
  className?: string;
}

function ScoreBadge({
  score,
  size = "md",
  showLabel = false,
  className,
}: ScoreBadgeProps) {
  const sizeClasses = {
    sm: "h-6 w-6 text-[10px]",
    md: "h-8 w-8 text-xs",
    lg: "h-10 w-10 text-sm",
  };

  return (
    <div className={cn("flex items-center gap-2", className)}>
      <div
        className={cn(
          "inline-flex items-center justify-center rounded-lg border font-bold",
          sizeClasses[size],
          scoreBgColor(score),
          scoreColor(score)
        )}
      >
        {score}
      </div>
      {showLabel && (
        <span className={cn("text-xs", scoreColor(score))}>
          {score >= 80
            ? "Critical"
            : score >= 60
            ? "High"
            : score >= 40
            ? "Medium"
            : "Low"}
        </span>
      )}
    </div>
  );
}

export { ScoreBadge };
