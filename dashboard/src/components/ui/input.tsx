import { clsx } from "clsx";
import React from "react";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export function Input({ label, error, className, id, ...props }: InputProps) {
  const inputId = id || label?.toLowerCase().replace(/\s+/g, "-");

  return (
    <div className="space-y-1">
      {label && (
        <label
          htmlFor={inputId}
          className="block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          {label}
        </label>
      )}
      <input
        id={inputId}
        className={clsx(
          "block w-full rounded-lg border px-3 py-2 text-sm transition-colors",
          "placeholder:text-slate-400",
          "focus:outline-none focus:ring-2 focus:ring-offset-0",
          error
            ? "border-danger-300 focus:border-danger-500 focus:ring-danger-500/20"
            : "border-slate-300 focus:border-brand-500 focus:ring-brand-500/20 dark:border-slate-600 dark:bg-slate-800 dark:text-slate-100",
          className
        )}
        {...props}
      />
      {error && (
        <p className="text-xs text-danger-600 dark:text-danger-400">{error}</p>
      )}
    </div>
  );
}
