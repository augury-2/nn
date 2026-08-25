// Domain types matching Go backend models

export type PaymentStatus =
  | "pending"
  | "authorized"
  | "captured"
  | "failed"
  | "refunded"
  | "partially_refunded"
  | "cancelled"
  | "processing";

export type RefundStatus = "pending" | "completed" | "failed";

export type ProviderStatus = "active" | "degraded" | "down" | "maintenance";

export type ReconciliationStatus =
  | "matched"
  | "unmatched"
  | "pending"
  | "mismatched";

export interface PaymentIntent {
  id: string;
  merchant_id: string;
  amount: number;
  currency: string;
  status: PaymentStatus;
  description: string;
  metadata: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface PaymentAttempt {
  id: string;
  payment_intent_id: string;
  provider_id: string;
  status: PaymentStatus;
  error_code: string | null;
  error_message: string | null;
  latency_ms: number;
  created_at: string;
}

export interface Payment {
  id: string;
  payment_intent_id: string;
  amount: number;
  currency: string;
  status: PaymentStatus;
  captured_amount: number;
  refunded_amount: number;
  provider_id: string;
  created_at: string;
  updated_at: string;
}

export interface Refund {
  id: string;
  payment_id: string;
  amount: number;
  currency: string;
  status: RefundStatus;
  reason: string;
  created_at: string;
}

export interface Provider {
  id: string;
  name: string;
  display_name: string;
  status: ProviderStatus;
  supported_currencies: string[];
  supported_countries: string[];
  avg_latency_ms: number;
  uptime_percentage: number;
  last_health_check: string;
  config_status: "connected" | "disconnected";
}

export interface RoutingRule {
  id: string;
  name: string;
  description: string;
  priority: number;
  conditions: Record<string, unknown>;
  provider_id: string;
  enabled: boolean;
  created_at: string;
}

export interface RoutingDecision {
  id: string;
  payment_intent_id: string;
  provider_id: string;
  rule_id: string;
  reason: string;
  score: number;
  alternatives: RoutingAlternative[];
  created_at: string;
}

export interface RoutingAlternative {
  provider_id: string;
  score: number;
  reason: string;
}

export interface Settlement {
  id: string;
  provider_id: string;
  amount: number;
  currency: string;
  status: "pending" | "completed" | "failed";
  settled_at: string | null;
  created_at: string;
}

export interface ReconciliationRecord {
  id: string;
  payment_id: string;
  provider_id: string;
  status: ReconciliationStatus;
  payos_amount: number;
  provider_amount: number;
  difference: number;
  currency: string;
  reconciled_at: string | null;
  created_at: string;
}

export interface WebhookEvent {
  id: string;
  type: string;
  payload: Record<string, unknown>;
  delivered: boolean;
  delivered_at: string | null;
  created_at: string;
}

export interface ApiKey {
  id: string;
  prefix: string;
  name: string;
  created_at: string;
  last_used_at: string | null;
  environment: "sandbox" | "production";
}

export interface WebhookEndpoint {
  id: string;
  url: string;
  events: string[];
  active: boolean;
  created_at: string;
}

// API Response types
export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

// Dashboard-specific types
export interface KPIMetrics {
  total_volume: number;
  transaction_count: number;
  success_rate: number;
  failed_payments: number;
  recovered_revenue: number;
  active_providers: number;
  currency: string;
}

export interface VolumeDataPoint {
  date: string;
  volume: number;
  count: number;
}

export interface ProviderPerformance {
  provider_id: string;
  provider_name: string;
  success_rate: number;
  avg_latency_ms: number;
  volume: number;
  transaction_count: number;
  cost_per_transaction: number;
  failure_categories: Record<string, number>;
}

export interface FailureReason {
  reason: string;
  count: number;
  percentage: number;
}
