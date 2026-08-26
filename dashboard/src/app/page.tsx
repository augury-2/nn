"use client";

import React from "react";
import {
  DollarSign,
  TrendingUp,
  CheckCircle,
  XCircle,
  RefreshCw,
  Server,
  ArrowUpRight,
  ArrowDownRight,
  Clock,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/badge";
import { LineChart } from "@/components/charts/line-chart";
import { BarChart } from "@/components/charts/bar-chart";
import {
  mockKPIMetrics,
  mockVolumeData,
  mockProviderPerformance,
  mockFailureReasons,
  mockActivityFeed,
} from "@/lib/mock-data";

function formatCurrency(amount: number, currency: string = "USD"): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount / 100);
}

function formatLargeCurrency(amount: number): string {
  if (amount >= 1000000) {
    return `$${(amount / 1000000).toFixed(2)}M`;
  }
  if (amount >= 1000) {
    return `$${(amount / 1000).toFixed(1)}K`;
  }
  return `$${amount.toFixed(0)}`;
}

function timeAgo(timestamp: string): string {
  const now = new Date();
  const then = new Date(timestamp);
  const diffMs = now.getTime() - then.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  return `${Math.floor(diffHours / 24)}d ago`;
}

export default function DashboardPage() {
  const metrics = mockKPIMetrics;

  const kpis = [
    {
      title: "Total Payment Volume",
      value: formatLargeCurrency(metrics.total_volume),
      change: "+12.5%",
      trend: "up" as const,
      icon: <DollarSign size={20} />,
      color: "text-brand-600",
      bgColor: "bg-brand-50 dark:bg-brand-900/20",
    },
    {
      title: "Transaction Count",
      value: metrics.transaction_count.toLocaleString(),
      change: "+8.3%",
      trend: "up" as const,
      icon: <TrendingUp size={20} />,
      color: "text-emerald-600",
      bgColor: "bg-emerald-50 dark:bg-emerald-900/20",
    },
    {
      title: "Success Rate",
      value: `${metrics.success_rate}%`,
      change: "+0.4%",
      trend: "up" as const,
      icon: <CheckCircle size={20} />,
      color: "text-success-600",
      bgColor: "bg-success-50 dark:bg-success-900/20",
    },
    {
      title: "Failed Payments",
      value: metrics.failed_payments.toLocaleString(),
      change: "-15.2%",
      trend: "down" as const,
      icon: <XCircle size={20} />,
      color: "text-danger-600",
      bgColor: "bg-danger-50 dark:bg-danger-900/20",
    },
    {
      title: "Recovered Revenue",
      value: formatLargeCurrency(metrics.recovered_revenue),
      change: "+22.1%",
      trend: "up" as const,
      icon: <RefreshCw size={20} />,
      color: "text-purple-600",
      bgColor: "bg-purple-50 dark:bg-purple-900/20",
    },
    {
      title: "Active Providers",
      value: metrics.active_providers.toString(),
      change: "All healthy",
      trend: "up" as const,
      icon: <Server size={20} />,
      color: "text-cyan-600",
      bgColor: "bg-cyan-50 dark:bg-cyan-900/20",
    },
  ];

  const providerChartData = mockProviderPerformance.map((p) => ({
    name: p.provider_name,
    success_rate: p.success_rate,
  }));

  const failureChartData = mockFailureReasons.map((f) => ({
    name: f.reason,
    count: f.count,
  }));

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Executive Dashboard
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Real-time overview of your payment operations
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {kpis.map((kpi) => (
          <Card key={kpi.title}>
            <CardContent className="pt-4">
              <div className="flex items-start justify-between">
                <div className="space-y-2">
                  <p className="text-sm font-medium text-slate-500 dark:text-slate-400">
                    {kpi.title}
                  </p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-white">
                    {kpi.value}
                  </p>
                  <div className="flex items-center gap-1 text-xs">
                    {kpi.trend === "up" ? (
                      <ArrowUpRight size={14} className="text-success-600" />
                    ) : (
                      <ArrowDownRight size={14} className="text-success-600" />
                    )}
                    <span className="text-success-600 font-medium">{kpi.change}</span>
                    <span className="text-slate-400 ml-1">vs last period</span>
                  </div>
                </div>
                <div className={`p-2.5 rounded-lg ${kpi.bgColor}`}>
                  <span className={kpi.color}>{kpi.icon}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Volume Over Time */}
        <Card>
          <CardHeader>
            <CardTitle>Payment Volume (14 days)</CardTitle>
          </CardHeader>
          <CardContent>
            <LineChart
              data={mockVolumeData}
              xKey="date"
              yKey="volume"
              yLabel="Volume ($)"
              color="#2563eb"
              formatValue={(v) => `$${(v / 1000).toFixed(0)}K`}
            />
          </CardContent>
        </Card>

        {/* Success Rate by Provider */}
        <Card>
          <CardHeader>
            <CardTitle>Success Rate by Provider</CardTitle>
          </CardHeader>
          <CardContent>
            <BarChart
              data={providerChartData}
              xKey="name"
              yKey="success_rate"
              yLabel="Success Rate (%)"
              formatValue={(v) => `${v}%`}
            />
          </CardContent>
        </Card>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Failure Breakdown */}
        <Card>
          <CardHeader>
            <CardTitle>Failure Reasons</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {mockFailureReasons.slice(0, 5).map((reason) => (
                <div key={reason.reason} className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-danger-500" />
                    <span className="text-sm text-slate-700 dark:text-slate-300">
                      {reason.reason}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                      {reason.count}
                    </span>
                    <span className="text-xs text-slate-400">
                      ({reason.percentage}%)
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockActivityFeed.map((activity) => (
                <div
                  key={activity.id}
                  className="flex items-start gap-3 pb-3 border-b border-slate-100 dark:border-slate-700 last:border-0 last:pb-0"
                >
                  <div className="mt-0.5">
                    {activity.type === "payment_captured" && (
                      <div className="w-8 h-8 rounded-full bg-success-50 dark:bg-success-900/20 flex items-center justify-center">
                        <CheckCircle size={16} className="text-success-600" />
                      </div>
                    )}
                    {activity.type === "payment_failed" && (
                      <div className="w-8 h-8 rounded-full bg-danger-50 dark:bg-danger-900/20 flex items-center justify-center">
                        <XCircle size={16} className="text-danger-600" />
                      </div>
                    )}
                    {activity.type === "refund" && (
                      <div className="w-8 h-8 rounded-full bg-purple-50 dark:bg-purple-900/20 flex items-center justify-center">
                        <RefreshCw size={16} className="text-purple-600" />
                      </div>
                    )}
                    {activity.type === "provider_alert" && (
                      <div className="w-8 h-8 rounded-full bg-warning-50 dark:bg-warning-900/20 flex items-center justify-center">
                        <Server size={16} className="text-warning-600" />
                      </div>
                    )}
                    {activity.type === "routing_change" && (
                      <div className="w-8 h-8 rounded-full bg-brand-50 dark:bg-brand-900/20 flex items-center justify-center">
                        <TrendingUp size={16} className="text-brand-600" />
                      </div>
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                        {activity.title}
                      </p>
                      <div className="flex items-center gap-1 text-xs text-slate-400">
                        <Clock size={12} />
                        {timeAgo(activity.timestamp)}
                      </div>
                    </div>
                    <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
                      {activity.description}
                    </p>
                    {activity.amount && (
                      <p className="text-sm font-medium text-slate-700 dark:text-slate-300 mt-1">
                        {formatCurrency(activity.amount, activity.currency)}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
