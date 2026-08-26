import { clsx } from "clsx";
import React from "react";

type BadgeVariant =
  | "default"
  | "success"
  | "warning"
  | "danger"
  | "info"
  | "purple"
  | "outline";

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  children: React.ReactNode;
}

const variantStyles: Record<BadgeVariant, string> = {
  default:
    "bg-slate-100 text-slate-700 dark:bg-slate-700 dark:text-slate-300",
  success:
    "bg-success-50 text-success-700 dark:bg-success-700/20 dark:text-success-400",
  warning:
    "bg-warning-50 text-warning-700 dark:bg-warning-700/20 dark:text-warning-400",
  danger:
    "bg-danger-50 text-danger-700 dark:bg-danger-700/20 dark:text-danger-400",
  info: "bg-brand-50 text-brand-700 dark:bg-brand-700/20 dark:text-brand-400",
  purple:
    "bg-purple-50 text-purple-700 dark:bg-purple-700/20 dark:text-purple-400",
  outline:
    "bg-transparent border border-slate-300 text-slate-600 dark:border-slate-600 dark:text-slate-400",
};

export function Badge({ variant = "default", children, className, ...props }: BadgeProps) {
  return (
    <span
      className={clsx(
        "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium",
        variantStyles[variant],
        className
      )}
      {...props}
    >
      {children}
    </span>
  );
}

// Convenience function for payment status badges
export function StatusBadge({ status }: { status: string }) {
  const statusConfig: Record<string, { variant: BadgeVariant; label: string }> = {
    captured: { variant: "success", label: "Captured" },
    completed: { variant: "success", label: "Completed" },
    active: { variant: "success", label: "Active" },
    matched: { variant: "success", label: "Matched" },
    authorized: { variant: "info", label: "Authorized" },
    processing: { variant: "warning", label: "Processing" },
    pending: { variant: "warning", label: "Pending" },
    degraded: { variant: "warning", label: "Degraded" },
    failed: { variant: "danger", label: "Failed" },
    down: { variant: "danger", label: "Down" },
    mismatched: { variant: "danger", label: "Mismatched" },
    unmatched: { variant: "danger", label: "Unmatched" },
    refunded: { variant: "purple", label: "Refunded" },
    partially_refunded: { variant: "purple", label: "Partial Refund" },
    cancelled: { variant: "default", label: "Cancelled" },
    maintenance: { variant: "default", label: "Maintenance" },
  };

  const config = statusConfig[status] || { variant: "default" as BadgeVariant, label: status };

  return <Badge variant={config.variant}>{config.label}</Badge>;
}
