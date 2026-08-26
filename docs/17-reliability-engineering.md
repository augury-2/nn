# Parts XXII & XXIII: Reliability Engineering

## 1. Service Level Framework

### 1.1 Service Level Objectives (SLOs)

| Service | SLO | Measurement Window | Error Budget |
|---------|-----|-------------------|-------------|
| Payment API Availability | 99.99% | 30-day rolling | 4.32 min/month downtime |
| Payment Processing Latency (P99) | < 3 seconds | 30-day rolling | 1% requests may exceed |
| Payment Processing Latency (P50) | < 500ms | 30-day rolling | 50% requests below |
| Webhook Delivery (first attempt) | 99.5% success | 30-day rolling | 0.5% may fail first try |
| Webhook Delivery (eventual) | 99.99% within 1h | 30-day rolling | 0.01% may take longer |
| Dashboard Availability | 99.9% | 30-day rolling | 43.2 min/month |
| Data Durability | 99.999999999% | Annual | Zero data loss |
| API Error Rate (5xx) | < 0.1% | 30-day rolling | 1 in 1000 may error |

### 1.2 Service Level Agreements (SLAs)

| Tier | Availability SLA | Latency SLA | Support SLA | Credit |
|------|-----------------|-------------|-------------|--------|
| Enterprise | 99.95% monthly | P99 < 5s | 15-min response (P1) | 10% per 0.1% below |
| Growth | 99.9% monthly | P99 < 10s | 1h response (P1) | 5% per 0.1% below |
| Startup | 99.5% monthly | P99 < 15s | 4h response (P1) | N/A |

### 1.3 Service Level Indicators (SLIs)

```go
// SLI: API Availability
// Good events: Responses with status < 500 (excluding 429 rate limits)
// Total events: All API requests
apiAvailability = (totalRequests - server5xxErrors) / totalRequests

// SLI: Payment Latency
// Good events: Payments completed within latency threshold
// Total events: All payment attempts
paymentLatencyP99 = histogram.Percentile(paymentDurations, 99)

// SLI: Webhook Delivery Success
// Good events: Webhooks delivered (2xx response) within 60 seconds
// Total events: All webhook delivery attempts
webhookSuccess = webhooksDeliveredWithin60s / totalWebhooksGenerated
```

### 1.4 Recovery Objectives

| System | RTO (Recovery Time) | RPO (Recovery Point) | Strategy |
|--------|--------------------|--------------------|----------|
| Payment Processing | 5 minutes | 0 (zero data loss) | Multi-AZ, sync replication |
| Database (Primary) | 5 minutes | 0 | RDS Multi-AZ failover |
| Database (Region) | 30 minutes | < 1 minute | Cross-region replica promotion |
| Redis (Idempotency) | 2 minutes | < 5 seconds | ElastiCache Multi-AZ |
| Kafka | 5 minutes | 0 | Multi-AZ replication factor 3 |
| Dashboard | 15 minutes | N/A (stateless) | Re-deploy to healthy nodes |
| Full Region Failover | 30 minutes | < 1 minute | DR region activation |

---

## 2. Failure Scenarios and Response Plans

### 2.1 Provider Outage

**Scenario:** Primary payment provider (e.g., Razorpay) becomes unavailable.

| Phase | Action |
|-------|--------|
| **Detection** | Provider health check fails (3 consecutive 5s intervals). Provider success rate drops below 50% over 1-minute window. Alert fires within 30 seconds. |
| **Containment** | Circuit breaker opens for affected provider. New payments routed to healthy providers immediately. In-flight requests given 30s timeout then failed gracefully. |
| **Safe Failure** | Payments that cannot be routed elsewhere return clear error to merchant: "Payment could not be processed. Please retry." No ambiguous states. |
| **Routing Adaptation** | Routing engine automatically removes provider from candidate list. Traffic redistributed based on remaining provider weights. Success-optimized routing activated. |
| **Merchant Notification** | Automated status page update. Merchants with provider-specific integrations receive email/webhook notification within 5 minutes. |
| **Incident Recording** | Incident auto-created in incident management system. Timeline begins logging. Provider performance data preserved. |
| **Post-Reconciliation** | Once provider recovers: check all in-flight transactions. Reconcile any discrepancies (provider may have processed requests we timed out). Update payment states. |

### 2.2 AWS Region Outage

**Scenario:** ap-south-1 (Mumbai) region experiences major outage.

| Phase | Action |
|-------|--------|
| **Detection** | Route53 health checks fail for ap-south-1 endpoints. CloudWatch cross-region alarms trigger. Multiple service health checks fail simultaneously. |
| **Containment** | Route53 automatically fails over DNS to DR region (ap-south-2). DR region EKS cluster scales up from warm standby. Database read replica in DR promoted to primary. |
| **Safe Failure** | During failover window (< 5 min): API returns 503 with Retry-After header. Webhooks queue in Kafka (replicated to DR). No payment state corruption. |
| **Routing Adaptation** | DR region connects to same providers (provider APIs are internet-accessible). Routing rules replicated to DR database. |
| **Merchant Notification** | Status page updated within 2 minutes. Automated merchant notification: "Service degraded, failover in progress, expected recovery: 5 minutes." |
| **Incident Recording** | Major incident declared. War room established. All actions logged with timestamps. |
| **Post-Reconciliation** | After primary region recovers: full state reconciliation between regions. Identify any transactions processed in both. Resolve duplicates. Fail back during low-traffic window. |

### 2.3 Database Outage

**Scenario:** PostgreSQL primary becomes unavailable.

| Phase | Action |
|-------|--------|
| **Detection** | Connection pool health checks fail. RDS event notification triggers. Application connection errors spike above threshold. |
| **Containment** | RDS Multi-AZ automatic failover initiates (typically 60-120 seconds). Application connection pools detect failure, reset connections. PgBouncer redirects to new primary. |
| **Safe Failure** | During failover: payment requests receive 503 with Retry-After. In-flight transactions that have not committed: merchant receives timeout, can retry with same idempotency key. Committed transactions are safe (synchronous replication). |
| **Routing Adaptation** | N/A (database is shared, not per-provider) |
| **Merchant Notification** | If downtime exceeds 2 minutes: status page update and notification. |
| **Post-Reconciliation** | Verify no data loss after failover. Check replication lag was zero at failover point. Audit any transactions near the failover boundary. |

### 2.4 Redis Outage

**Scenario:** Redis cluster becomes unavailable.

| Phase | Action |
|-------|--------|
| **Detection** | Redis health check failures. Idempotency lookups failing. Rate limiting not functioning. |
| **Containment** | Fall back to database-only idempotency checks (slower but functional). Disable Redis-dependent rate limiting, use application-level approximation. ElastiCache automatic failover for node replacement. |
| **Safe Failure** | Payments continue processing (slower). Idempotency still enforced via database unique constraint. Some duplicate detection may be slightly delayed. |
| **Impact** | Latency increase (idempotency check: 1ms -> 10ms). Temporary relaxation of rate limits. Routing cache miss (decisions still correct, just not cached). |
| **Recovery** | ElastiCache replaces failed node. Cache warms organically. Verify no duplicate payments processed during outage. |

### 2.5 Kafka Outage

**Scenario:** Kafka cluster becomes unavailable.

| Phase | Action |
|-------|--------|
| **Detection** | Producer delivery failures. Consumer lag growing. Kafka broker health checks failing. |
| **Containment** | Payment processing continues synchronously (without event emission). Events queued in application memory (bounded buffer) and local WAL. Webhook delivery paused. Ledger updates queued. |
| **Safe Failure** | Payments still process (core path does not depend on Kafka for success response). Asynchronous operations (webhooks, ledger, analytics) delayed but not lost. |
| **Impact** | Merchant webhooks delayed. Dashboard data stale. Ledger entries delayed. Analytics gap. |
| **Recovery** | Once Kafka recovers: flush queued events from local WAL. Verify event ordering. Process backlog. Merchants receive delayed webhooks (with original timestamps). |

### 2.6 Network Partition

**Scenario:** Network partition between application layer and data layer.

| Phase | Action |
|-------|--------|
| **Detection** | Connection timeout errors to database/Redis/Kafka. Health checks from isolated partition fail. |
| **Containment** | Affected pods detected as unhealthy, removed from load balancer. Traffic routes to healthy pods in other AZs. |
| **Safe Failure** | Payments in affected partition: timeout and return error. No partial state changes (database transactions atomic). |
| **Recovery** | Network heals, pods reconnect. No data inconsistency (serializable transactions). Pods re-added to load balancer after health check passes. |

### 2.7 DNS Failure

**Scenario:** DNS resolution fails for PAYOS or provider endpoints.

| Phase | Action |
|-------|--------|
| **Detection** | DNS resolution errors in application logs. Provider API calls failing with name resolution errors. |
| **Containment** | Application-level DNS caching (30-second TTL minimum). Provider endpoints also resolved via backup DNS. Switch to direct IP if DNS completely fails (hardcoded fallback for critical providers). |
| **Impact** | New connections may fail until DNS recovers. Existing keep-alive connections continue working. |

### 2.8 Certificate Expiry

**Scenario:** TLS certificate expires causing connection failures.

| Phase | Action |
|-------|--------|
| **Detection** | Certificate monitoring alerts 30, 14, 7, 3, 1 days before expiry. Automated renewal via ACM or Let's Encrypt. |
| **Prevention** | All certificates use AWS Certificate Manager (auto-renewal). Certificate expiry monitoring with multi-channel alerts. Runbook for manual renewal if automation fails. |
| **Containment** | If certificate expires: emergency renewal (< 5 minutes with ACM). Temporary disable of certificate validation NOT acceptable (security risk). |

### 2.9 Credential Expiry

**Scenario:** Provider API credentials expire.

| Phase | Action |
|-------|--------|
| **Detection** | Provider returns 401/403. Credential expiry monitoring (check expiry dates in Secrets Manager). Alert 30, 14, 7 days before known expiry. |
| **Containment** | Affected provider marked as degraded. Traffic routed to other providers. Merchant with single-provider configuration alerted immediately. |
| **Recovery** | Credential rotation process: generate new credentials, update Secrets Manager, verify connectivity, restore traffic. |

### 2.10 Webhook Flood

**Scenario:** Provider sends abnormally high volume of webhooks (retry storm).

| Phase | Action |
|-------|--------|
| **Detection** | Webhook ingestion rate exceeds 10x normal baseline. Queue depth growing rapidly. Consumer lag increasing. |
| **Containment** | Rate limit inbound webhooks per provider (accept and queue, respond 200). Scale webhook consumers horizontally. Prioritize processing by event importance. |
| **Impact** | Webhook processing delayed. Deduplication handles any duplicates in the flood. No data loss (all stored on receipt). |

### 2.11 Provider Rate Limit

**Scenario:** Provider rate-limits PAYOS API calls.

| Phase | Action |
|-------|--------|
| **Detection** | Provider returns 429 responses. Rate limit headers indicate remaining quota exhausted. |
| **Containment** | Respect provider rate limits (backoff per Retry-After header). Queue requests exceeding limit. Route overflow traffic to other providers. |
| **Impact** | Some payment attempts delayed. Merchants may experience slightly higher latency. |
| **Prevention** | Pre-configured rate limit awareness in routing engine. Distribute traffic to stay within limits. Request higher limits from providers as volume grows. |

---

## 3. Observability Architecture

### 3.1 Core Metrics

#### Payment Metrics

```go
// Payment success rate (most critical business metric)
payos_payment_success_rate = 
    payos_payments_succeeded_total / payos_payment_attempts_total

// By provider
payos_provider_success_rate{provider="razorpay"} = 
    payos_provider_payments_succeeded{provider="razorpay"} / 
    payos_provider_payment_attempts{provider="razorpay"}

// Failure rate by category
payos_payment_failures_total{category="hard_decline|soft_decline|timeout|error|fraud"}

// Provider latency
payos_provider_latency_seconds{provider, quantile="0.5|0.9|0.99"}

// Routing decisions
payos_routing_decisions_total{strategy, provider_selected, is_retry}

// Webhook delivery
payos_webhook_delivery_delay_seconds{merchant_id, status}
payos_webhook_delivery_attempts_total{status="success|failure|exhausted"}

// API latency
payos_api_request_duration_seconds{method, path, status_code}
payos_api_requests_total{method, path, status_code}
```

#### Infrastructure Metrics

```go
// Database
payos_db_connections_active
payos_db_connections_idle
payos_db_query_duration_seconds{query_type}
payos_db_replication_lag_seconds

// Redis
payos_redis_operations_total{operation, status}
payos_redis_latency_seconds{operation}
payos_redis_memory_used_bytes
payos_redis_cache_hit_ratio

// Kafka
payos_kafka_consumer_lag{topic, consumer_group}
payos_kafka_produce_latency_seconds{topic}
payos_kafka_messages_total{topic, direction="produced|consumed"}
```

### 3.2 Alerting Rules

```yaml
# Critical Alerts (PagerDuty - immediate)
groups:
  - name: payment_critical
    rules:
      - alert: PaymentSuccessRateCritical
        expr: payos_payment_success_rate < 0.90
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Payment success rate below 90%"
          
      - alert: APIAvailabilityBreach
        expr: (1 - rate(payos_api_requests_total{status_code=~"5.."}[5m]) / rate(payos_api_requests_total[5m])) < 0.999
        for: 5m
        labels:
          severity: critical
          
      - alert: ProviderCompleteOutage
        expr: payos_provider_success_rate == 0
        for: 1m
        labels:
          severity: critical
          
      - alert: DatabaseReplicationLag
        expr: payos_db_replication_lag_seconds > 30
        for: 1m
        labels:
          severity: critical

# High Alerts (Slack + PagerDuty - 15 min)
      - alert: PaymentSuccessRateDegraded
        expr: payos_payment_success_rate < 0.95
        for: 5m
        labels:
          severity: high

      - alert: ProviderLatencyHigh
        expr: payos_provider_latency_seconds{quantile="0.99"} > 10
        for: 5m
        labels:
          severity: high

      - alert: WebhookDeliveryBacklog
        expr: payos_webhook_queue_depth{status="pending"} > 10000
        for: 5m
        labels:
          severity: high

      - alert: KafkaConsumerLag
        expr: payos_kafka_consumer_lag > 100000
        for: 5m
        labels:
          severity: high

# Warning Alerts (Slack only)
      - alert: ErrorRateElevated
        expr: rate(payos_api_requests_total{status_code=~"5.."}[5m]) / rate(payos_api_requests_total[5m]) > 0.005
        for: 10m
        labels:
          severity: warning

      - alert: ProviderDegraded
        expr: payos_provider_success_rate < 0.95
        for: 10m
        labels:
          severity: warning
```

### 3.3 Distributed Tracing

```go
// Every payment request generates a trace
func handleCreatePaymentIntent(ctx context.Context, req *CreatePaymentIntentRequest) (*PaymentIntent, error) {
    ctx, span := tracer.Start(ctx, "CreatePaymentIntent")
    defer span.End()
    
    span.SetAttributes(
        attribute.String("merchant_id", req.MerchantID),
        attribute.Int64("amount", req.Amount),
        attribute.String("currency", req.Currency),
    )
    
    // Validation span
    ctx, validationSpan := tracer.Start(ctx, "ValidateRequest")
    if err := validate(req); err != nil {
        validationSpan.RecordError(err)
        validationSpan.End()
        return nil, err
    }
    validationSpan.End()
    
    // Idempotency check span
    ctx, idemSpan := tracer.Start(ctx, "IdempotencyCheck")
    // ...
    idemSpan.End()
    
    // Database write span
    ctx, dbSpan := tracer.Start(ctx, "DatabaseWrite")
    // ...
    dbSpan.End()
    
    return intent, nil
}
```

Trace propagation through Kafka:

```go
// Producer: inject trace context into Kafka message headers
func publishEvent(ctx context.Context, topic string, event *PaymentEvent) error {
    headers := make([]kafka.Header, 0)
    propagator.Inject(ctx, &kafkaHeaderCarrier{headers: &headers})
    
    msg := &kafka.Message{
        Topic:   topic,
        Key:     []byte(event.PartitionKey),
        Value:   eventBytes,
        Headers: headers,
    }
    return producer.Produce(msg)
}

// Consumer: extract trace context from Kafka message headers
func consumeEvent(msg *kafka.Message) {
    ctx := propagator.Extract(context.Background(), &kafkaHeaderCarrier{headers: &msg.Headers})
    ctx, span := tracer.Start(ctx, "ProcessEvent", trace.WithLinks(trace.LinkFromContext(ctx)))
    defer span.End()
    
    // Process with trace context
    processEvent(ctx, msg)
}
```

---

## 4. Dashboard Suite

### 4.1 Engineering Dashboard

**Purpose:** Real-time system health for the engineering team.

| Panel | Metric | Visualization |
|-------|--------|---------------|
| API Availability | Uptime percentage (current month) | Single stat with color coding |
| Request Rate | Requests per second | Time series |
| Error Rate | 5xx errors / total requests | Time series with threshold line |
| P50/P90/P99 Latency | API response time distribution | Heatmap |
| Active Connections | Database + Redis connections | Gauge |
| Kafka Consumer Lag | Messages behind per consumer group | Time series |
| Deployment Markers | Recent deployments | Annotation overlay |
| Pod Health | Running/Pending/Failed pods | Status matrix |
| Resource Utilization | CPU, Memory per service | Multi-line graph |

### 4.2 Payments Operations Dashboard

**Purpose:** Payment processing health for the payments team.

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Overall Success Rate | Payments succeeded / total attempts | Big number + trend |
| Success Rate by Provider | Per-provider success percentage | Multi-bar chart |
| Success Rate by Method | Card/UPI/Netbanking/Wallet | Stacked bar |
| Failure Category Breakdown | hard_decline, soft_decline, timeout, error | Pie chart |
| Provider Latency | P50/P99 per provider | Grouped bar chart |
| Routing Decisions | Provider selection distribution | Sankey diagram |
| Recovery Rate | Failed-then-succeeded / total-failed | Single stat |
| Active Payment Intents | In-progress payments | Gauge |
| Top Failure Reasons | Most common error codes | Table |
| Retry Success Rate | Retries that succeeded / total retries | Time series |

### 4.3 Risk Dashboard

**Purpose:** Fraud and risk monitoring.

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Fraud Score Distribution | Risk scores across all payments | Histogram |
| Block Rate | Payments blocked / total | Time series |
| False Positive Rate | Blocked-then-appealed / total blocked | Single stat |
| High-Risk Merchants | Merchants with elevated risk | Table |
| Velocity Alerts | Unusual payment velocity triggers | Event list |
| Chargeback Rate | Disputes / total payments (30-day) | Single stat with threshold |
| Geographic Anomalies | Unusual geographic patterns | Map visualization |
| Device Fingerprint Matches | Known fraudulent devices detected | Counter |

### 4.4 Finance Dashboard

**Purpose:** Financial health and reconciliation status.

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Total Processing Volume | TPV by period | Time series (daily/weekly/monthly) |
| Revenue | Platform fees collected | Time series |
| Provider Fees | Fees paid to providers | Stacked area |
| Gross Margin | (Revenue - Provider Fees) / Revenue | Single stat + trend |
| Settlement Status | Pending / Received / Reconciled | Stacked bar |
| Reconciliation Health | Matched / Unmatched / Discrepancy | Donut chart |
| Outstanding Receivables | Money owed by providers | Table |
| Merchant Balances | Total liability to merchants | Single stat |
| Refund Volume | Refunds processed | Time series |
| Chargeback Losses | Financial impact of lost disputes | Cumulative line |

### 4.5 Merchant Dashboard (Per-Merchant View)

**Purpose:** Individual merchant performance (visible to merchant in their dashboard).

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Payment Success Rate | This merchant's success rate | Big number + benchmark |
| Transaction Volume | Payments processed today/week/month | Counter |
| Revenue Collected | Gross payment volume | Currency display |
| Recent Transactions | Last 20 transactions with status | Table |
| Provider Performance | Which providers worked best | Bar chart |
| Webhook Delivery | Recent webhook deliveries and status | Status list |
| Refund Summary | Refunds initiated and completed | Summary cards |
| Settlement Schedule | Upcoming and completed settlements | Timeline |

### 4.6 Executive Dashboard

**Purpose:** High-level business metrics for leadership.

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Monthly TPV | Total Payment Volume trend | Line chart with MoM growth |
| Active Merchants | Merchants processing payments | Single stat + growth |
| Platform Revenue | MRR / ARR | Line chart |
| System Uptime | Current month availability | Percentage gauge |
| Incident Count | P1/P2 incidents this month | Counter |
| NPS Score | Merchant satisfaction | Gauge |
| Pipeline | Enterprise deals in progress | Funnel |

---

## 5. Chaos Engineering

### 5.1 Failure Injection Tests

| Test | Method | Frequency | Expected Outcome |
|------|--------|-----------|-----------------|
| Provider timeout | Inject latency in provider adapter | Weekly | Failover to backup provider |
| Database failover | Terminate RDS primary | Monthly | Automatic failover < 2 min |
| Pod crash | Kill random application pod | Daily | No customer impact |
| Network partition | Block traffic between AZs | Monthly | Graceful degradation |
| Redis failure | Terminate Redis node | Monthly | Fallback to DB-based idempotency |
| Kafka broker loss | Terminate one Kafka broker | Monthly | No message loss, brief latency |
| Certificate removal | Remove TLS cert from service | Quarterly | Alert fires, no traffic served |
| Memory pressure | Gradually consume pod memory | Weekly | OOM kill, pod replacement |

### 5.2 Game Days

Quarterly exercises simulating major incidents:
- Full region failover to DR
- Provider catastrophic failure (all providers simultaneously)
- Security breach simulation
- Data corruption scenario

---

## 6. Capacity Planning

### 6.1 Growth Model

| Metric | Current (Month 1) | Month 6 | Month 12 | Month 24 |
|--------|-------------------|---------|----------|----------|
| Transactions/day | 1,000 | 50,000 | 500,000 | 5,000,000 |
| Peak TPS | 5 | 50 | 200 | 1,000 |
| API requests/day | 10,000 | 500,000 | 5,000,000 | 50,000,000 |
| Database size | 1 GB | 50 GB | 500 GB | 5 TB |
| Events/day | 5,000 | 250,000 | 2,500,000 | 25,000,000 |
| Active merchants | 5 | 50 | 200 | 1,000 |

### 6.2 Scaling Thresholds

| Resource | Scale-Up Trigger | Scale-Down Trigger | Max |
|----------|-----------------|-------------------|-----|
| API Pods | CPU > 70% for 3 min | CPU < 30% for 10 min | 20 |
| Database | Connections > 80% max | N/A (keep headroom) | Upgrade instance |
| Redis | Memory > 75% | N/A | Upgrade/add shards |
| Kafka | Partition lag > 10K | N/A | Add brokers |
