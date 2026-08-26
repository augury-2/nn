"use client";

import React from "react";
import {
  Key,
  Webhook,
  Users,
  Shield,
  Copy,
  Plus,
  Trash2,
  ExternalLink,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from "@/components/ui/table";
import { mockApiKeys, mockWebhookEndpoints, mockRoutingRules } from "@/lib/mock-data";

function formatDate(dateStr: string | null): string {
  if (!dateStr) return "Never";
  return new Date(dateStr).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function SettingsPage() {
  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Settings
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
          Manage API keys, webhooks, routing configuration, and team access
          <span className="ml-2 text-xs text-slate-400">(Demo Data)</span>
        </p>
      </div>

      {/* API Keys Section */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Key size={18} className="text-slate-500" />
              <div>
                <CardTitle>API Keys</CardTitle>
                <CardDescription>
                  Manage your API keys for authentication
                </CardDescription>
              </div>
            </div>
            <Button size="sm">
              <Plus size={14} className="mr-1.5" />
              Create Key
            </Button>
          </div>
        </CardHeader>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Key Prefix</TableHead>
              <TableHead>Environment</TableHead>
              <TableHead>Created</TableHead>
              <TableHead>Last Used</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {mockApiKeys.map((key) => (
              <TableRow key={key.id}>
                <TableCell>
                  <span className="font-medium text-slate-900 dark:text-slate-100">
                    {key.name}
                  </span>
                </TableCell>
                <TableCell>
                  <code className="text-xs font-mono bg-slate-100 dark:bg-slate-700 px-2 py-0.5 rounded">
                    {key.prefix}...
                  </code>
                </TableCell>
                <TableCell>
                  <Badge
                    variant={key.environment === "production" ? "success" : "warning"}
                  >
                    {key.environment}
                  </Badge>
                </TableCell>
                <TableCell>
                  <span className="text-xs text-slate-500">
                    {formatDate(key.created_at)}
                  </span>
                </TableCell>
                <TableCell>
                  <span className="text-xs text-slate-500">
                    {formatDate(key.last_used_at)}
                  </span>
                </TableCell>
                <TableCell>
                  <div className="flex items-center gap-1">
                    <Button variant="ghost" size="sm">
                      <Copy size={14} />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <Trash2 size={14} className="text-danger-500" />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </Card>

      {/* Webhook Endpoints */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Webhook size={18} className="text-slate-500" />
              <div>
                <CardTitle>Webhook Endpoints</CardTitle>
                <CardDescription>
                  Configure where to receive payment event notifications
                </CardDescription>
              </div>
            </div>
            <Button size="sm">
              <Plus size={14} className="mr-1.5" />
              Add Endpoint
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {mockWebhookEndpoints.map((endpoint) => (
              <div
                key={endpoint.id}
                className="flex items-center justify-between p-4 border border-slate-200 dark:border-slate-700 rounded-lg"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <code className="text-sm font-mono text-slate-700 dark:text-slate-300">
                      {endpoint.url}
                    </code>
                    <Badge variant={endpoint.active ? "success" : "default"}>
                      {endpoint.active ? "Active" : "Inactive"}
                    </Badge>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {endpoint.events.map((event) => (
                      <span
                        key={event}
                        className="text-xs bg-slate-100 dark:bg-slate-700 px-2 py-0.5 rounded font-mono text-slate-500"
                      >
                        {event}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Button variant="ghost" size="sm">
                    <ExternalLink size={14} />
                  </Button>
                  <Button variant="ghost" size="sm">
                    <Trash2 size={14} className="text-danger-500" />
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Routing Rules Editor */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Shield size={18} className="text-slate-500" />
            <div>
              <CardTitle>Routing Rules</CardTitle>
              <CardDescription>
                Define rules for payment routing decisions
              </CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {mockRoutingRules.map((rule) => (
              <div
                key={rule.id}
                className="flex items-center justify-between p-4 border border-slate-200 dark:border-slate-700 rounded-lg"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                      {rule.name}
                    </span>
                    <Badge variant="outline">Priority: {rule.priority}</Badge>
                    <Badge variant={rule.enabled ? "success" : "default"}>
                      {rule.enabled ? "Enabled" : "Disabled"}
                    </Badge>
                  </div>
                  <p className="text-xs text-slate-500">{rule.description}</p>
                  <code className="text-xs font-mono text-slate-400 block mt-1">
                    {JSON.stringify(rule.conditions)}
                  </code>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <Button variant="outline" size="sm">
                    Edit
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Team Members (Placeholder) */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Users size={18} className="text-slate-500" />
              <div>
                <CardTitle>Team Members</CardTitle>
                <CardDescription>
                  Manage who has access to the PAYOS dashboard
                </CardDescription>
              </div>
            </div>
            <Button size="sm">
              <Plus size={14} className="mr-1.5" />
              Invite Member
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 border border-slate-200 dark:border-slate-700 rounded-lg">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-brand-600 flex items-center justify-center">
                  <span className="text-xs font-medium text-white">JD</span>
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    John Doe
                  </p>
                  <p className="text-xs text-slate-500">john@acmecorp.com</p>
                </div>
              </div>
              <Badge variant="info">Admin</Badge>
            </div>
            <div className="flex items-center justify-between p-3 border border-slate-200 dark:border-slate-700 rounded-lg">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-emerald-600 flex items-center justify-center">
                  <span className="text-xs font-medium text-white">SM</span>
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    Sarah Miller
                  </p>
                  <p className="text-xs text-slate-500">sarah@acmecorp.com</p>
                </div>
              </div>
              <Badge variant="default">Developer</Badge>
            </div>
            <div className="flex items-center justify-between p-3 border border-slate-200 dark:border-slate-700 rounded-lg">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-purple-600 flex items-center justify-center">
                  <span className="text-xs font-medium text-white">MK</span>
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    Mike Kim
                  </p>
                  <p className="text-xs text-slate-500">mike@acmecorp.com</p>
                </div>
              </div>
              <Badge variant="default">Viewer</Badge>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
