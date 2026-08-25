/**
 * Mock/Demo Data for PAYOS Dashboard
 * This data is for development and demonstration purposes only.
 * In production, this is replaced by live API calls to the PAYOS backend.
 */

import type {
  PaymentIntent,
  PaymentAttempt,
  Provider,
  RoutingRule,
  RoutingDecision,
  ReconciliationRecord,
  KPIMetrics,
  VolumeDataPoint,
  ProviderPerformance,
  FailureReason,
  ApiKey,
  WebhookEndpoint,
} from "./types";

// --- KPI Metrics (Demo) ---
export const mockKPIMetrics: KPIMetrics = {
  total_volume: 2847563.42,
  transaction_count: 14892,
  success_rate: 97.3,
  failed_payments: 402,
  recovered_revenue: 89420.0,
  active_providers: 4,
  currency: "USD",
};

// --- Volume Over Time (Demo) ---
export const mockVolumeData: VolumeDataPoint[] = [
  { date: "2024-01-01", volume: 89420, count: 412 },
  { date: "2024-01-02", volume: 102350, count: 478 },
  { date: "2024-01-03", volume: 94780, count: 445 },
  { date: "2024-01-04", volume: 118900, count: 521 },
  { date: "2024-01-05", volume: 132400, count: 589 },
  { date: "2024-01-06", volume: 87300, count: 398 },
  { date: "2024-01-07", volume: 76500, count: 352 },
  { date: "2024-01-08", volume: 108700, count: 489 },
  { date: "2024-01-09", volume: 124600, count: 556 },
  { date: "2024-01-10", volume: 115800, count: 512 },
  { date: "2024-01-11", volume: 139200, count: 603 },
  { date: "2024-01-12", volume: 128400, count: 578 },
  { date: "2024-01-13", volume: 95600, count: 431 },
  { date: "2024-01-14", volume: 82300, count: 372 },
];

// --- Provider Performance (Demo) ---
export const mockProviderPerformance: ProviderPerformance[] = [
  {
    provider_id: "prov_stripe",
    provider_name: "Stripe",
    success_rate: 98.7,
    avg_latency_ms: 245,
    volume: 1423000,
    transaction_count: 7420,
    cost_per_transaction: 0.32,
    failure_categories: {
      insufficient_funds: 42,
      card_declined: 28,
      expired_card: 12,
      network_error: 5,
    },
  },
  {
    provider_id: "prov_adyen",
    provider_name: "Adyen",
    success_rate: 96.8,
    avg_latency_ms: 312,
    volume: 892000,
    transaction_count: 4650,
    cost_per_transaction: 0.28,
    failure_categories: {
      insufficient_funds: 56,
      card_declined: 38,
      expired_card: 18,
      fraud_detected: 22,
    },
  },
  {
    provider_id: "prov_checkout",
    provider_name: "Checkout.com",
    success_rate: 97.1,
    avg_latency_ms: 278,
    volume: 345000,
    transaction_count: 1822,
    cost_per_transaction: 0.25,
    failure_categories: {
      insufficient_funds: 18,
      card_declined: 15,
      network_error: 8,
      timeout: 5,
    },
  },
  {
    provider_id: "prov_worldpay",
    provider_name: "Worldpay",
    success_rate: 95.2,
    avg_latency_ms: 389,
    volume: 187563,
    transaction_count: 1000,
    cost_per_transaction: 0.35,
    failure_categories: {
      insufficient_funds: 21,
      card_declined: 14,
      timeout: 9,
      network_error: 4,
    },
  },
];

// --- Failure Reasons (Demo) ---
export const mockFailureReasons: FailureReason[] = [
  { reason: "Insufficient Funds", count: 137, percentage: 34.1 },
  { reason: "Card Declined", count: 95, percentage: 23.6 },
  { reason: "Expired Card", count: 48, percentage: 11.9 },
  { reason: "Fraud Detected", count: 42, percentage: 10.4 },
  { reason: "Network Error", count: 38, percentage: 9.5 },
  { reason: "Timeout", count: 24, percentage: 6.0 },
  { reason: "Other", count: 18, percentage: 4.5 },
];

// --- Payment Intents (Demo) ---
export const mockPaymentIntents: PaymentIntent[] = [
  {
    id: "pi_1a2b3c4d5e6f",
    merchant_id: "merch_acme_corp",
    amount: 15999,
    currency: "USD",
    status: "captured",
    description: "Enterprise Plan - Annual",
    metadata: { customer_id: "cus_123", order_id: "ord_456" },
    created_at: "2024-01-14T10:32:00Z",
    updated_at: "2024-01-14T10:32:05Z",
  },
  {
    id: "pi_2b3c4d5e6f7g",
    merchant_id: "merch_acme_corp",
    amount: 4999,
    currency: "USD",
    status: "captured",
    description: "Pro Plan - Monthly",
    metadata: { customer_id: "cus_789" },
    created_at: "2024-01-14T10:28:00Z",
    updated_at: "2024-01-14T10:28:03Z",
  },
  {
    id: "pi_3c4d5e6f7g8h",
    merchant_id: "merch_acme_corp",
    amount: 89900,
    currency: "EUR",
    status: "failed",
    description: "Premium Service Bundle",
    metadata: { customer_id: "cus_456", retry_count: "2" },
    created_at: "2024-01-14T10:15:00Z",
    updated_at: "2024-01-14T10:15:12Z",
  },
  {
    id: "pi_4d5e6f7g8h9i",
    merchant_id: "merch_acme_corp",
    amount: 2500,
    currency: "GBP",
    status: "processing",
    description: "API Credit Top-up",
    metadata: { customer_id: "cus_321" },
    created_at: "2024-01-14T10:12:00Z",
    updated_at: "2024-01-14T10:12:00Z",
  },
  {
    id: "pi_5e6f7g8h9i0j",
    merchant_id: "merch_acme_corp",
    amount: 34900,
    currency: "USD",
    status: "authorized",
    description: "Consulting Services Q1",
    metadata: { customer_id: "cus_654", invoice: "INV-2024-001" },
    created_at: "2024-01-14T09:45:00Z",
    updated_at: "2024-01-14T09:45:02Z",
  },
  {
    id: "pi_6f7g8h9i0j1k",
    merchant_id: "merch_acme_corp",
    amount: 7200,
    currency: "USD",
    status: "refunded",
    description: "Starter Plan - Refund",
    metadata: { customer_id: "cus_987", reason: "duplicate_charge" },
    created_at: "2024-01-13T15:20:00Z",
    updated_at: "2024-01-14T08:30:00Z",
  },
  {
    id: "pi_7g8h9i0j1k2l",
    merchant_id: "merch_acme_corp",
    amount: 199900,
    currency: "USD",
    status: "captured",
    description: "Enterprise License - Multi-year",
    metadata: { customer_id: "cus_111", contract: "C-2024-042" },
    created_at: "2024-01-13T14:10:00Z",
    updated_at: "2024-01-13T14:10:04Z",
  },
  {
    id: "pi_8h9i0j1k2l3m",
    merchant_id: "merch_acme_corp",
    amount: 1200,
    currency: "USD",
    status: "cancelled",
    description: "Add-on Service",
    metadata: { customer_id: "cus_222" },
    created_at: "2024-01-13T11:05:00Z",
    updated_at: "2024-01-13T11:30:00Z",
  },
];

// --- Payment Attempts (Demo) ---
export const mockPaymentAttempts: Record<string, PaymentAttempt[]> = {
  pi_1a2b3c4d5e6f: [
    {
      id: "att_001",
      payment_intent_id: "pi_1a2b3c4d5e6f",
      provider_id: "prov_stripe",
      status: "captured",
      error_code: null,
      error_message: null,
      latency_ms: 234,
      created_at: "2024-01-14T10:32:01Z",
    },
  ],
  pi_3c4d5e6f7g8h: [
    {
      id: "att_002",
      payment_intent_id: "pi_3c4d5e6f7g8h",
      provider_id: "prov_adyen",
      status: "failed",
      error_code: "insufficient_funds",
      error_message: "Card has insufficient funds for this transaction",
      latency_ms: 345,
      created_at: "2024-01-14T10:15:02Z",
    },
    {
      id: "att_003",
      payment_intent_id: "pi_3c4d5e6f7g8h",
      provider_id: "prov_stripe",
      status: "failed",
      error_code: "card_declined",
      error_message: "Card was declined by the issuing bank",
      latency_ms: 289,
      created_at: "2024-01-14T10:15:08Z",
    },
  ],
};

// --- Providers (Demo) ---
export const mockProviders: Provider[] = [
  {
    id: "prov_stripe",
    name: "stripe",
    display_name: "Stripe",
    status: "active",
    supported_currencies: ["USD", "EUR", "GBP", "CAD", "AUD", "JPY"],
    supported_countries: ["US", "EU", "GB", "CA", "AU", "JP"],
    avg_latency_ms: 245,
    uptime_percentage: 99.97,
    last_health_check: "2024-01-14T10:30:00Z",
    config_status: "connected",
  },
  {
    id: "prov_adyen",
    name: "adyen",
    display_name: "Adyen",
    status: "active",
    supported_currencies: ["USD", "EUR", "GBP", "BRL", "MXN"],
    supported_countries: ["US", "EU", "GB", "BR", "MX"],
    avg_latency_ms: 312,
    uptime_percentage: 99.89,
    last_health_check: "2024-01-14T10:29:00Z",
    config_status: "connected",
  },
  {
    id: "prov_checkout",
    name: "checkout",
    display_name: "Checkout.com",
    status: "degraded",
    supported_currencies: ["USD", "EUR", "GBP"],
    supported_countries: ["US", "EU", "GB"],
    avg_latency_ms: 478,
    uptime_percentage: 98.54,
    last_health_check: "2024-01-14T10:28:00Z",
    config_status: "connected",
  },
  {
    id: "prov_worldpay",
    name: "worldpay",
    display_name: "Worldpay",
    status: "active",
    supported_currencies: ["USD", "EUR", "GBP", "CAD"],
    supported_countries: ["US", "EU", "GB", "CA"],
    avg_latency_ms: 389,
    uptime_percentage: 99.72,
    last_health_check: "2024-01-14T10:27:00Z",
    config_status: "connected",
  },
];

// --- Routing Rules (Demo) ---
export const mockRoutingRules: RoutingRule[] = [
  {
    id: "rule_001",
    name: "High-value to Stripe",
    description: "Route transactions over $1,000 to Stripe for better acceptance rates",
    priority: 1,
    conditions: { min_amount: 100000, currencies: ["USD", "EUR"] },
    provider_id: "prov_stripe",
    enabled: true,
    created_at: "2024-01-01T00:00:00Z",
  },
  {
    id: "rule_002",
    name: "LATAM to Adyen",
    description: "Route Latin American currencies to Adyen",
    priority: 2,
    conditions: { currencies: ["BRL", "MXN"], countries: ["BR", "MX"] },
    provider_id: "prov_adyen",
    enabled: true,
    created_at: "2024-01-01T00:00:00Z",
  },
  {
    id: "rule_003",
    name: "Failover to Checkout.com",
    description: "Fallback provider when primary fails",
    priority: 10,
    conditions: { on_failure: true },
    provider_id: "prov_checkout",
    enabled: true,
    created_at: "2024-01-02T00:00:00Z",
  },
  {
    id: "rule_004",
    name: "Cost optimization (low value)",
    description: "Route sub-$50 transactions to Worldpay for lower fees",
    priority: 3,
    conditions: { max_amount: 5000, currencies: ["USD", "GBP"] },
    provider_id: "prov_worldpay",
    enabled: false,
    created_at: "2024-01-05T00:00:00Z",
  },
];

// --- Routing Decisions (Demo) ---
export const mockRoutingDecisions: RoutingDecision[] = [
  {
    id: "rd_001",
    payment_intent_id: "pi_1a2b3c4d5e6f",
    provider_id: "prov_stripe",
    rule_id: "rule_001",
    reason: "High-value transaction matched rule: amount > $1,000",
    score: 0.95,
    alternatives: [
      { provider_id: "prov_adyen", score: 0.82, reason: "Alternative high-acceptance provider" },
      { provider_id: "prov_checkout", score: 0.71, reason: "Backup option" },
    ],
    created_at: "2024-01-14T10:32:00Z",
  },
  {
    id: "rd_002",
    payment_intent_id: "pi_3c4d5e6f7g8h",
    provider_id: "prov_adyen",
    rule_id: "rule_002",
    reason: "EUR currency optimized for Adyen processing",
    score: 0.88,
    alternatives: [
      { provider_id: "prov_stripe", score: 0.85, reason: "Supports EUR with good rates" },
    ],
    created_at: "2024-01-14T10:15:00Z",
  },
];

// --- Reconciliation Records (Demo) ---
export const mockReconciliationRecords: ReconciliationRecord[] = [
  {
    id: "recon_001",
    payment_id: "pay_abc123",
    provider_id: "prov_stripe",
    status: "matched",
    payos_amount: 15999,
    provider_amount: 15999,
    difference: 0,
    currency: "USD",
    reconciled_at: "2024-01-14T06:00:00Z",
    created_at: "2024-01-14T06:00:00Z",
  },
  {
    id: "recon_002",
    payment_id: "pay_def456",
    provider_id: "prov_adyen",
    status: "mismatched",
    payos_amount: 89900,
    provider_amount: 89850,
    difference: 50,
    currency: "EUR",
    reconciled_at: null,
    created_at: "2024-01-14T06:00:00Z",
  },
  {
    id: "recon_003",
    payment_id: "pay_ghi789",
    provider_id: "prov_stripe",
    status: "matched",
    payos_amount: 4999,
    provider_amount: 4999,
    difference: 0,
    currency: "USD",
    reconciled_at: "2024-01-14T06:00:00Z",
    created_at: "2024-01-14T06:00:00Z",
  },
  {
    id: "recon_004",
    payment_id: "pay_jkl012",
    provider_id: "prov_checkout",
    status: "unmatched",
    payos_amount: 34900,
    provider_amount: 0,
    difference: 34900,
    currency: "USD",
    reconciled_at: null,
    created_at: "2024-01-14T06:00:00Z",
  },
  {
    id: "recon_005",
    payment_id: "pay_mno345",
    provider_id: "prov_adyen",
    status: "pending",
    payos_amount: 7200,
    provider_amount: 0,
    difference: 7200,
    currency: "USD",
    reconciled_at: null,
    created_at: "2024-01-14T06:00:00Z",
  },
  {
    id: "recon_006",
    payment_id: "pay_pqr678",
    provider_id: "prov_worldpay",
    status: "matched",
    payos_amount: 2500,
    provider_amount: 2500,
    difference: 0,
    currency: "GBP",
    reconciled_at: "2024-01-13T06:00:00Z",
    created_at: "2024-01-13T06:00:00Z",
  },
];

// --- API Keys (Demo) ---
export const mockApiKeys: ApiKey[] = [
  {
    id: "key_001",
    prefix: "pk_live_4eC39",
    name: "Production Key",
    created_at: "2024-01-01T00:00:00Z",
    last_used_at: "2024-01-14T10:30:00Z",
    environment: "production",
  },
  {
    id: "key_002",
    prefix: "pk_test_8fB72",
    name: "Sandbox Key",
    created_at: "2024-01-01T00:00:00Z",
    last_used_at: "2024-01-14T09:15:00Z",
    environment: "sandbox",
  },
  {
    id: "key_003",
    prefix: "sk_live_2dA91",
    name: "Server Key (Production)",
    created_at: "2024-01-05T00:00:00Z",
    last_used_at: "2024-01-14T10:32:00Z",
    environment: "production",
  },
];

// --- Webhook Endpoints (Demo) ---
export const mockWebhookEndpoints: WebhookEndpoint[] = [
  {
    id: "wh_001",
    url: "https://api.acmecorp.com/webhooks/payos",
    events: ["payment.captured", "payment.failed", "refund.completed"],
    active: true,
    created_at: "2024-01-01T00:00:00Z",
  },
  {
    id: "wh_002",
    url: "https://staging.acmecorp.com/webhooks/payos",
    events: ["*"],
    active: false,
    created_at: "2024-01-03T00:00:00Z",
  },
];

// --- Activity Feed (Demo) ---
export interface ActivityItem {
  id: string;
  type: "payment_captured" | "payment_failed" | "refund" | "provider_alert" | "routing_change";
  title: string;
  description: string;
  timestamp: string;
  amount?: number;
  currency?: string;
}

export const mockActivityFeed: ActivityItem[] = [
  {
    id: "act_001",
    type: "payment_captured",
    title: "Payment Captured",
    description: "Enterprise Plan - Annual subscription payment",
    timestamp: "2024-01-14T10:32:05Z",
    amount: 15999,
    currency: "USD",
  },
  {
    id: "act_002",
    type: "payment_failed",
    title: "Payment Failed",
    description: "Insufficient funds - retry scheduled",
    timestamp: "2024-01-14T10:15:12Z",
    amount: 89900,
    currency: "EUR",
  },
  {
    id: "act_003",
    type: "provider_alert",
    title: "Provider Degraded",
    description: "Checkout.com latency increased - monitoring",
    timestamp: "2024-01-14T09:45:00Z",
  },
  {
    id: "act_004",
    type: "refund",
    title: "Refund Processed",
    description: "Duplicate charge refunded to customer",
    timestamp: "2024-01-14T08:30:00Z",
    amount: 7200,
    currency: "USD",
  },
  {
    id: "act_005",
    type: "routing_change",
    title: "Routing Rule Updated",
    description: "Cost optimization rule disabled by admin",
    timestamp: "2024-01-14T07:00:00Z",
  },
];
