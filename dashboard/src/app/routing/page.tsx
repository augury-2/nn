"use client";

import React from "react";
import {
  GitBranch,
  TrendingUp,
  Clock,
  DollarSign,
  Activity,
  ToggleLeft,
  ToggleRight,
  Lightbulb,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { BarChart } from "@/components/charts/bar-chart";
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from "@/components/ui/table";
import { mockProviderPerformance, mockRoutingRules } from "@/lib/mock-data";

function formatCurrency(amount: number): string {
  if (amount >= 1000000) return `$${(amount / 1000000).toFixed(2)}M`;
  if (amount >= 1000) return `$${(amount / 1000).toFixed(1)}K`;
  return `$${amount.toFixed(0)}`;
}

export default function RoutingPage() {
  const trafficData = mockProviderPerformance.map((p) => ({
    name: p.provider_name,
    volume: p.transaction_count,
  }));

  const totalTransactions = mockProviderPerformance.reduce(
    (sum, p) => sum + p.transaction_count,
    0
  );

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Routing Dashboard
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Monitor provider performance and optimize payment routing
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* Provider Performance Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {mockProviderPerformance.map((provider) => (
          <Card key={provider.provider_id}>
            <CardContent className="pt-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold text-slate-900 dark:text-white">
                  {provider.provider_name}
                </h3>
                <Badge
                  variant={
                    provider.success_rate >= 98
                      ? "success"
                      : provider.success_rate >= 96
                        ? "warning"
                        : "danger"
                  }
                >
                  {provider.success_rate}%
                </Badge>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-500 flex items-center gap-1.5">
                    <Clock size={14} /> Avg Latency
                  </span>
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    {provider.avg_latency_ms}ms
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-500 flex items-center gap-1.5">
                    <DollarSign size={14} /> Cost/txn
                  </span>
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    ${provider.cost_per_transaction.toFixed(2)}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-500 flex items-center gap-1.5">
                    <Activity size={14} /> Volume
                  </span>
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    {formatCurrency(provider.volume)}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-500 flex items-center gap-1.5">
                    <TrendingUp size={14} /> Transactions
                  </span>
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    {provider.transaction_count.toLocaleString()}
                  </span>
                </div>
              </div>

              {/* Traffic share bar */}
              <div className="mt-3 pt-3 border-t border-slate-100 dark:border-slate-700">
                <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
                  <span>Traffic share</span>
                  <span>
                    {((provider.transaction_count / totalTransactions) * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="w-full bg-slate-100 dark:bg-slate-700 rounded-full h-1.5">
                  <div
                    className="bg-brand-500 rounded-full h-1.5 transition-all"
                    style={{
                      width: `${(provider.transaction_count / totalTransactions) * 100}%`,
                    }}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Traffic Distribution Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Traffic Distribution</CardTitle>
          <CardDescription>Transaction volume by provider</CardDescription>
        </CardHeader>
        <CardContent>
          <BarChart
            data={trafficData}
            xKey="name"
            yKey="volume"
            yLabel="Transactions"
          />
        </CardContent>
      </Card>

      {/* Routing Rules & Failure Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Routing Rules */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Routing Rules</CardTitle>
            <CardDescription>Active rules for payment routing decisions</CardDescription>
          </CardHeader>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Rule</TableHead>
                <TableHead>Provider</TableHead>
                <TableHead>Priority</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Enabled</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {mockRoutingRules.map((rule) => (
                <TableRow key={rule.id}>
                  <TableCell>
                    <div>
                      <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                        {rule.name}
                      </p>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {rule.description}
                      </p>
                    </div>
                  </TableCell>
                  <TableCell>
                    <code className="text-xs font-mono text-brand-600">
                      {rule.provider_id.replace("prov_", "")}
                    </code>
                  </TableCell>
                  <TableCell>
                    <span className="text-sm font-medium">{rule.priority}</span>
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={rule.enabled ? "active" : "maintenance"} />
                  </TableCell>
                  <TableCell>
                    {rule.enabled ? (
                      <ToggleRight size={24} className="text-success-500" />
                    ) : (
                      <ToggleLeft size={24} className="text-slate-300" />
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Card>

        {/* Failure Categories */}
        <Card>
          <CardHeader>
            <CardTitle>Failure Categories</CardTitle>
            <CardDescription>Breakdown per provider</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockProviderPerformance.slice(0, 3).map((provider) => (
                <div key={provider.provider_id}>
                  <p className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                    {provider.provider_name}
                  </p>
                  <div className="space-y-1">
                    {Object.entries(provider.failure_categories)
                      .sort(([, a], [, b]) => b - a)
                      .slice(0, 3)
                      .map(([category, count]) => (
                        <div
                          key={category}
                          className="flex items-center justify-between text-xs"
                        >
                          <span className="text-slate-500 capitalize">
                            {category.replace(/_/g, " ")}
                          </span>
                          <span className="font-mono text-slate-700 dark:text-slate-300">
                            {count}
                          </span>
                        </div>
                      ))}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Routing Suggestions */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Lightbulb size={18} className="text-warning-500" />
            <CardTitle>Recommended Routing Suggestions</CardTitle>
          </div>
          <CardDescription>
            AI-powered suggestions based on provider performance analysis
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-start gap-3 p-3 bg-success-50 dark:bg-success-900/10 rounded-lg border border-success-200 dark:border-success-800">
              <TrendingUp size={16} className="text-success-600 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-medium text-success-800 dark:text-success-300">
                  Route EUR transactions to Stripe
                </p>
                <p className="text-xs text-success-600 dark:text-success-400 mt-0.5">
                  Stripe has 2.1% higher acceptance rate for EUR compared to current Adyen routing.
                  Estimated +$12.4K recovered monthly revenue.
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3 p-3 bg-brand-50 dark:bg-brand-900/10 rounded-lg border border-brand-200 dark:border-brand-800">
              <Activity size={16} className="text-brand-600 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-medium text-brand-800 dark:text-brand-300">
                  Enable cost optimization rule for low-value transactions
                </p>
                <p className="text-xs text-brand-600 dark:text-brand-400 mt-0.5">
                  Re-enabling the Worldpay rule for sub-$50 transactions could save $0.07/txn
                  on 1,200+ monthly transactions.
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3 p-3 bg-warning-50 dark:bg-warning-900/10 rounded-lg border border-warning-200 dark:border-warning-800">
              <Clock size={16} className="text-warning-600 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-medium text-warning-800 dark:text-warning-300">
                  Consider Checkout.com timeout threshold
                </p>
                <p className="text-xs text-warning-600 dark:text-warning-400 mt-0.5">
                  Checkout.com average latency increased 72% this week. Consider reducing
                  timeout threshold or temporarily lowering priority.
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
