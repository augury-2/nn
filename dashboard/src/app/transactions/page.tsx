"use client";

import React, { useState } from "react";
import {
  Search,
  Filter,
  ChevronDown,
  ChevronRight,
  Clock,
  GitBranch,
  AlertCircle,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { StatusBadge } from "@/components/ui/badge";
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from "@/components/ui/table";
import {
  mockPaymentIntents,
  mockPaymentAttempts,
  mockRoutingDecisions,
} from "@/lib/mock-data";
import type { PaymentIntent } from "@/lib/types";

function formatCurrency(amount: number, currency: string): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
  }).format(amount / 100);
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function TransactionDetail({ intent }: { intent: PaymentIntent }) {
  const attempts = mockPaymentAttempts[intent.id] || [];
  const decision = mockRoutingDecisions.find(
    (d) => d.payment_intent_id === intent.id
  );

  return (
    <div className="px-4 py-4 bg-slate-50 dark:bg-slate-800/50 border-t border-slate-100 dark:border-slate-700">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Payment Attempts */}
        <div>
          <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Payment Attempts
          </h4>
          {attempts.length > 0 ? (
            <div className="space-y-2">
              {attempts.map((attempt) => (
                <div
                  key={attempt.id}
                  className="p-3 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-700"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-slate-700 dark:text-slate-300">
                      {attempt.provider_id.replace("prov_", "").charAt(0).toUpperCase() +
                        attempt.provider_id.replace("prov_", "").slice(1)}
                    </span>
                    <StatusBadge status={attempt.status} />
                  </div>
                  <div className="flex items-center gap-3 text-xs text-slate-500">
                    <span className="flex items-center gap-1">
                      <Clock size={12} />
                      {attempt.latency_ms}ms
                    </span>
                    {attempt.error_code && (
                      <span className="flex items-center gap-1 text-danger-600">
                        <AlertCircle size={12} />
                        {attempt.error_code}
                      </span>
                    )}
                  </div>
                  {attempt.error_message && (
                    <p className="text-xs text-slate-400 mt-1">
                      {attempt.error_message}
                    </p>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-400">No attempts recorded</p>
          )}
        </div>

        {/* Routing Decision */}
        <div>
          <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Routing Decision
          </h4>
          {decision ? (
            <div className="p-3 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-700">
              <div className="flex items-center gap-2 mb-2">
                <GitBranch size={14} className="text-brand-600" />
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">
                  Score: {(decision.score * 100).toFixed(0)}%
                </span>
              </div>
              <p className="text-xs text-slate-500 mb-2">{decision.reason}</p>
              {decision.alternatives.length > 0 && (
                <div className="mt-2 pt-2 border-t border-slate-100 dark:border-slate-700">
                  <p className="text-xs font-medium text-slate-400 mb-1">
                    Alternatives considered:
                  </p>
                  {decision.alternatives.map((alt) => (
                    <div
                      key={alt.provider_id}
                      className="flex items-center justify-between text-xs text-slate-400"
                    >
                      <span>
                        {alt.provider_id.replace("prov_", "").charAt(0).toUpperCase() +
                          alt.provider_id.replace("prov_", "").slice(1)}
                      </span>
                      <span>{(alt.score * 100).toFixed(0)}%</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <p className="text-sm text-slate-400">No routing data</p>
          )}
        </div>

        {/* Metadata */}
        <div>
          <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Metadata
          </h4>
          <div className="p-3 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-700">
            {Object.entries(intent.metadata).map(([key, value]) => (
              <div
                key={key}
                className="flex items-center justify-between py-1 text-xs"
              >
                <span className="text-slate-500 font-mono">{key}</span>
                <span className="text-slate-700 dark:text-slate-300 font-mono">
                  {value}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function TransactionsPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [expandedRow, setExpandedRow] = useState<string | null>(null);

  const filteredIntents = mockPaymentIntents.filter((intent) => {
    const matchesSearch =
      !searchQuery ||
      intent.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      intent.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = !statusFilter || intent.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Transaction Explorer
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Search, filter, and inspect payment intents and their processing history
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="py-4">
          <div className="flex flex-wrap items-end gap-4">
            <div className="flex-1 min-w-[200px]">
              <Input
                placeholder="Search by ID, description..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <div className="w-48">
              <Select
                options={[
                  { value: "captured", label: "Captured" },
                  { value: "authorized", label: "Authorized" },
                  { value: "processing", label: "Processing" },
                  { value: "failed", label: "Failed" },
                  { value: "refunded", label: "Refunded" },
                  { value: "cancelled", label: "Cancelled" },
                ]}
                placeholder="All Statuses"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Table */}
      <Card>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-8"></TableHead>
              <TableHead>ID</TableHead>
              <TableHead>Description</TableHead>
              <TableHead>Amount</TableHead>
              <TableHead>Currency</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Created</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredIntents.map((intent) => (
              <React.Fragment key={intent.id}>
                <TableRow
                  clickable
                  onClick={() =>
                    setExpandedRow(
                      expandedRow === intent.id ? null : intent.id
                    )
                  }
                >
                  <TableCell>
                    {expandedRow === intent.id ? (
                      <ChevronDown size={16} className="text-slate-400" />
                    ) : (
                      <ChevronRight size={16} className="text-slate-400" />
                    )}
                  </TableCell>
                  <TableCell>
                    <code className="text-xs font-mono text-brand-600 dark:text-brand-400">
                      {intent.id}
                    </code>
                  </TableCell>
                  <TableCell>
                    <span className="text-sm">{intent.description}</span>
                  </TableCell>
                  <TableCell>
                    <span className="font-medium">
                      {formatCurrency(intent.amount, intent.currency)}
                    </span>
                  </TableCell>
                  <TableCell>
                    <span className="text-xs font-mono uppercase">
                      {intent.currency}
                    </span>
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={intent.status} />
                  </TableCell>
                  <TableCell>
                    <span className="text-xs text-slate-500">
                      {formatDate(intent.created_at)}
                    </span>
                  </TableCell>
                </TableRow>
                {expandedRow === intent.id && (
                  <tr>
                    <td colSpan={7}>
                      <TransactionDetail intent={intent} />
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </TableBody>
        </Table>
      </Card>
    </div>
  );
}
