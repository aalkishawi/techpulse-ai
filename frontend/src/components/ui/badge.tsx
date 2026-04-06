import { type HTMLAttributes } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium transition-colors",
  {
    variants: {
      variant: {
        blue: "border-blue-500/30 bg-blue-500/15 text-blue-400",
        green: "border-emerald-500/30 bg-emerald-500/15 text-emerald-400",
        red: "border-red-500/30 bg-red-500/15 text-red-400",
        yellow: "border-yellow-500/30 bg-yellow-500/15 text-yellow-400",
        purple: "border-purple-500/30 bg-purple-500/15 text-purple-400",
        gray: "border-gray-500/30 bg-gray-500/15 text-gray-400",
        default: "border-surface-border bg-surface-light text-navy-200",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}

export { Badge, badgeVariants };
