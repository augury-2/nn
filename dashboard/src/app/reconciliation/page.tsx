"use client";

import React, { useState } from "react";
import {
  CheckCircle,
  XCircle,
  Clock,
  AlertTriangle,
  Search as SearchIcon,
  ExternalLink,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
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
import { mockReconciliationRecords } from "@/lib/mock-data";

function formatCurrency(amount: number, currency: string): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
  }).format(amount / 100);
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return "-";
  return new Date(dateStr).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function ReconciliationPage() {
  const [statusFilter, setStatusFilter] = useState("");

  const records = mockReconciliationRecords.filter(
    (r) => !statusFilter || r.status === statusFilter
  );

  const summary = {
    matched: mockReconciliationRecords.filter((r) => r.status === "matched").length,
    unmatched: mockReconciliationRecords.filter((r) => r.status === "unmatched").length,
    pending: mockReconciliationRecords.filter((r) => r.status === "pending").length,
    mismatched: mockReconciliationRecords.filter((r) => r.status === "mismatched").length,
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Reconciliation
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Match PAYOS records with provider settlements and identify discrepancies
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardContent className="pt-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-success-50 dark:bg-success-900/20">
                <CheckCircle size={20} className="text-success-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {summary.matched}
                </p>
                <p className="text-sm text-slate-500">Matched</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-danger-50 dark:bg-danger-900/20">
                <XCircle size={20} className="text-danger-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {summary.unmatched}
                </p>
                <p className="text-sm text-slate-500">Unmatched</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-warning-50 dark:bg-warning-900/20">
                <Clock size={20} className="text-warning-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {summary.pending}
                </p>
                <p className="text-sm text-slate-500">Pending</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-purple-50 dark:bg-purple-900/20">
                <AlertTriangle size={20} className="text-purple-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {summary.mismatched}
                </p>
                <p className="text-sm text-slate-500">Mismatched</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filter */}
      <Card>
        <CardContent className="py-4">
          <div className="flex items-end gap-4">
            <div className="w-48">
              <Select
                label="Filter by Status"
                options={[
                  { value: "matched", label: "Matched" },
                  { value: "unmatched", label: "Unmatched" },
                  { value: "pending", label: "Pending" },
                  { value: "mismatched", label: "Mismatched" },
                ]}
                placeholder="All Statuses"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Reconciliation Table */}
      <Card>
        <CardHeader>
          <CardTitle>Reconciliation Records</CardTitle>
        </CardHeader>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Payment ID</TableHead>
              <TableHead>Provider</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>PAYOS Amount</TableHead>
              <TableHead>Provider Amount</TableHead>
              <TableHead>Difference</TableHead>
              <TableHead>Reconciled</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {records.map((record) => (
              <TableRow key={record.id}>
                <TableCell>
                  <code className="text-xs font-mono text-brand-600 dark:text-brand-400">
                    {record.payment_id}
                  </code>
                </TableCell>
                <TableCell>
                  <span className="text-sm capitalize">
                    {record.provider_id.replace("prov_", "")}
                  </span>
                </TableCell>
                <TableCell>
                  <StatusBadge status={record.status} />
                </TableCell>
                <TableCell>
                  <span className="font-medium">
                    {formatCurrency(record.payos_amount, record.currency)}
                  </span>
                </TableCell>
                <TableCell>
                  <span className="font-medium">
                    {record.provider_amount > 0
                      ? formatCurrency(record.provider_amount, record.currency)
                      : "-"}
                  </span>
                </TableCell>
                <TableCell>
                  {record.difference > 0 ? (
                    <span className="text-danger-600 font-medium">
                      {formatCurrency(record.difference, record.currency)}
                    </span>
                  ) : (
                    <span className="text-success-600">-</span>
                  )}
                </TableCell>
                <TableCell>
                  <span className="text-xs text-slate-500">
                    {formatDate(record.reconciled_at)}
                  </span>
                </TableCell>
                <TableCell>
                  {(record.status === "mismatched" || record.status === "unmatched") && (
                    <Button variant="ghost" size="sm">
                      <SearchIcon size={14} className="mr-1" />
                      Investigate
                    </Button>
                  )}
                  {record.status === "matched" && (
                    <Button variant="ghost" size="sm">
                      <ExternalLink size={14} className="mr-1" />
                      View
                    </Button>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </Card>
    </div>
  );
}
