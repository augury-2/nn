"use client";

import React from "react";
import {
  Server,
  Wifi,
  WifiOff,
  Clock,
  Globe,
  DollarSign,
  Activity,
  CheckCircle,
  AlertTriangle,
  XCircle,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { mockProviders } from "@/lib/mock-data";
import type { ProviderStatus } from "@/lib/types";

function getStatusIcon(status: ProviderStatus) {
  switch (status) {
    case "active":
      return <CheckCircle size={16} className="text-success-600" />;
    case "degraded":
      return <AlertTriangle size={16} className="text-warning-600" />;
    case "down":
      return <XCircle size={16} className="text-danger-600" />;
    case "maintenance":
      return <Clock size={16} className="text-slate-400" />;
  }
}

function getHealthColor(status: ProviderStatus): string {
  switch (status) {
    case "active":
      return "border-success-200 dark:border-success-800";
    case "degraded":
      return "border-warning-200 dark:border-warning-800";
    case "down":
      return "border-danger-200 dark:border-danger-800";
    default:
      return "border-slate-200 dark:border-slate-700";
  }
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export default function ProvidersPage() {
  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Provider Management
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Monitor health, performance, and configuration of payment providers
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* Provider Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {mockProviders.map((provider) => (
          <Card
            key={provider.id}
            className={`border-l-4 ${getHealthColor(provider.status)}`}
          >
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-slate-100 dark:bg-slate-700 flex items-center justify-center">
                    <Server size={20} className="text-slate-600 dark:text-slate-300" />
                  </div>
                  <div>
                    <CardTitle>{provider.display_name}</CardTitle>
                    <code className="text-xs font-mono text-slate-400">
                      {provider.id}
                    </code>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {getStatusIcon(provider.status)}
                  <StatusBadge status={provider.status} />
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4">
                {/* Uptime */}
                <div className="space-y-1">
                  <div className="flex items-center gap-1.5 text-xs text-slate-500">
                    <Activity size={12} />
                    <span>Uptime</span>
                  </div>
                  <p className="text-lg font-bold text-slate-900 dark:text-white">
                    {provider.uptime_percentage}%
                  </p>
                  <div className="w-full bg-slate-100 dark:bg-slate-700 rounded-full h-1.5">
                    <div
                      className={`rounded-full h-1.5 ${
                        provider.uptime_percentage >= 99.9
                          ? "bg-success-500"
                          : provider.uptime_percentage >= 99
                            ? "bg-warning-500"
                            : "bg-danger-500"
                      }`}
                      style={{ width: `${provider.uptime_percentage}%` }}
                    />
                  </div>
                </div>

                {/* Avg Response Time */}
                <div className="space-y-1">
                  <div className="flex items-center gap-1.5 text-xs text-slate-500">
                    <Clock size={12} />
                    <span>Avg Response</span>
                  </div>
                  <p className="text-lg font-bold text-slate-900 dark:text-white">
                    {provider.avg_latency_ms}ms
                  </p>
                  <p className="text-xs text-slate-400">
                    {provider.avg_latency_ms < 300
                      ? "Excellent"
                      : provider.avg_latency_ms < 400
                        ? "Good"
                        : "Slow"}
                  </p>
                </div>

                {/* Connection Status */}
                <div className="space-y-1">
                  <div className="flex items-center gap-1.5 text-xs text-slate-500">
                    {provider.config_status === "connected" ? (
                      <Wifi size={12} />
                    ) : (
                      <WifiOff size={12} />
                    )}
                    <span>Connection</span>
                  </div>
                  <Badge
                    variant={
                      provider.config_status === "connected" ? "success" : "danger"
                    }
                  >
                    {provider.config_status === "connected"
                      ? "Connected"
                      : "Disconnected"}
                  </Badge>
                </div>

                {/* Last Check */}
                <div className="space-y-1">
                  <div className="flex items-center gap-1.5 text-xs text-slate-500">
                    <Clock size={12} />
                    <span>Last Check</span>
                  </div>
                  <p className="text-xs font-medium text-slate-700 dark:text-slate-300">
                    {formatDate(provider.last_health_check)}
                  </p>
                </div>
              </div>

              {/* Supported Currencies */}
              <div className="mt-4 pt-4 border-t border-slate-100 dark:border-slate-700">
                <div className="flex items-center gap-1.5 text-xs text-slate-500 mb-2">
                  <DollarSign size={12} />
                  <span>Supported Currencies</span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {provider.supported_currencies.map((currency) => (
                    <Badge key={currency} variant="outline">
                      {currency}
                    </Badge>
                  ))}
                </div>
              </div>

              {/* Supported Countries */}
              <div className="mt-3">
                <div className="flex items-center gap-1.5 text-xs text-slate-500 mb-2">
                  <Globe size={12} />
                  <span>Supported Countries</span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {provider.supported_countries.map((country) => (
                    <Badge key={country} variant="outline">
                      {country}
                    </Badge>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
