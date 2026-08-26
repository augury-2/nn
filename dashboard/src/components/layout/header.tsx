"use client";

import React from "react";
import { Bell, Search } from "lucide-react";
import { Badge } from "@/components/ui/badge";

interface HeaderProps {
  merchantName?: string;
  environment?: "sandbox" | "production";
}

export function Header({
  merchantName = "Acme Corporation",
  environment = "sandbox",
}: HeaderProps) {
  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200 bg-white/95 backdrop-blur px-6 dark:border-slate-700 dark:bg-slate-900/95">
      <div className="flex items-center gap-4">
        <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
          {merchantName}
        </h2>
        <Badge variant={environment === "production" ? "success" : "warning"}>
          {environment === "production" ? "Production" : "Sandbox"}
        </Badge>
      </div>

      <div className="flex items-center gap-3">
        {/* Search */}
        <button className="flex items-center gap-2 px-3 py-1.5 text-sm text-slate-500 bg-slate-100 rounded-lg hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-400 dark:hover:bg-slate-700 transition-colors">
          <Search size={14} />
          <span>Search...</span>
          <kbd className="hidden sm:inline-flex items-center px-1.5 py-0.5 text-[10px] font-mono bg-slate-200 dark:bg-slate-700 rounded">
            /
          </kbd>
        </button>

        {/* Notifications */}
        <button className="relative p-2 text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded-lg transition-colors dark:text-slate-400 dark:hover:text-slate-200 dark:hover:bg-slate-800">
          <Bell size={18} />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-danger-500" />
        </button>

        {/* Avatar */}
        <div className="w-8 h-8 rounded-full bg-brand-600 flex items-center justify-center">
          <span className="text-xs font-medium text-white">AC</span>
        </div>
      </div>
    </header>
  );
}
