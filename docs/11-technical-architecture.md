# Part XV: Technical Architecture

## 1. System Overview

PAYOS is a payment orchestration platform designed to maximize payment success rates, minimize costs, and provide comprehensive financial operations infrastructure for merchants. The architecture prioritizes reliability, auditability, and extensibility across multiple payment providers.

### 1.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              MERCHANT APPLICATIONS                               │
│                    (Web, Mobile, Server-to-Server, SDKs)                         │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │ HTTPS/TLS 1.3
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              CLOUDFLARE EDGE                                     │
│         (DDoS Protection, WAF, Rate Limiting, Geo-routing, TLS Termination)     │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY                                         │
│     (Request Validation, Rate Limiting, API Versioning, Request Routing)         │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         AUTHENTICATION & AUTHORIZATION                           │
│        (API Key Validation, OAuth2, RBAC, Merchant Context Resolution)           │
└─────────────────────────────────────┬───────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          PAYMENT ORCHESTRATOR                                    │
│                                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │   Payment    │  │   Routing    │  │    Risk      │  │  Workflow    │        │
│  │   Engine     │  │   Engine     │  │   Engine     │  │   Engine     │        │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
│         │                  │                  │                  │                │
│         └──────────────────┴──────────────────┴──────────────────┘                │
│                                      │                                            │
└──────────────────────────────────────┼────────────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                           PROVIDER LAYER                                          │
│                                                                                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐  │
│  │  Razorpay  │  │  Cashfree  │  │  PayU      │  │  Stripe    │  │  Custom  │  │
│  │  Adapter   │  │  Adapter   │  │  Adapter   │  │  Adapter   │  │  Adapter │  │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘  └──────────┘  │
│                                                                                   │
└──────────────────────────────────────┬────────────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                            EVENT BUS (Kafka)                                      │
│                                                                                   │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌──────────────┐   │
│  │ payment.events │  │ webhook.events │  │ routing.events │  │ audit.events │   │
│  └────────────────┘  └────────────────┘  └────────────────┘  └──────────────┘   │
│                                                                                   │
└──────────────────────────────────────┬────────────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                           DATA STORES                                             │
│                                                                                   │
│  ┌─────────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  PostgreSQL     │  │    Redis     │  │ ClickHouse   │  │  S3 / Object     │  │
│  │  (Primary DB)   │  │  (Cache/Locks)│  │ (Analytics)  │  │  Storage         │  │
│  └─────────────────┘  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                                                   │
└──────────────────────────────────────────────────────────────────────────────────┘
```

## 2. Technology Choices and Justification

### 2.1 Go (Backend Services)

**Decision:** Go as the primary backend language for all services.

**Justification:**
- **Performance:** Go compiles to native binaries with predictable, low-latency performance. Payment processing demands consistent sub-100ms response times; Go's lack of a virtual machine and its efficient garbage collector deliver this.
- **Concurrency Model:** Goroutines and channels provide lightweight concurrency ideal for handling thousands of concurrent payment requests with I/O-bound operations (database calls, provider API calls).
- **Static Typing:** Compile-time type safety reduces runtime errors in financial systems where correctness is paramount. The type system catches mismatched currencies, invalid states, and type confusion errors.
- **Deployment Simplicity:** Single binary deployment with no runtime dependencies. Containers are minimal (scratch or distroless base), reducing attack surface.
- **Standard Library:** Excellent HTTP server, crypto, and encoding libraries reduce external dependencies in security-sensitive contexts.
- **Ecosystem:** Strong fintech ecosystem (Stripe, Square, and major payment processors use Go) with proven libraries for database access, observability, and testing.
- **Hiring:** Growing talent pool, particularly among infrastructure and backend engineers.

**Alternatives Considered:**
- Java/Kotlin: Higher memory overhead, longer startup times, more complex deployment
- Node.js: Single-threaded model less suitable for CPU-bound fraud checks; weaker type safety even with TypeScript
- Rust: Higher development velocity cost; smaller hiring pool

### 2.2 PostgreSQL (Primary Database)

**Decision:** PostgreSQL 16+ as the primary transactional database.

**Justification:**
- **ACID Compliance:** Financial data requires strict transactional guarantees. PostgreSQL's MVCC implementation provides serializable isolation when needed for ledger operations.
- **JSONB Support:** Flexible schema for provider-specific metadata, webhook payloads, and configuration without sacrificing query performance (GIN indexes on JSONB).
- **Partitioning:** Native table partitioning supports time-based data management for payment records (partition by month, archive after retention period).
- **Row-Level Security:** Native RLS policies enforce merchant data isolation at the database level, providing defense-in-depth for multi-tenant isolation.
- **Extensions:** pg_cron for maintenance, pgcrypto for field-level encryption, pg_stat_statements for query performance monitoring, PostGIS if geographic routing is needed.
- **Replication:** Streaming replication with synchronous mode for critical tables (ledger entries) and asynchronous for read replicas.
- **Maturity:** Decades of production use in financial systems with well-understood failure modes, backup strategies, and operational procedures.

**Configuration Strategy:**
- Primary: Multi-AZ deployment with synchronous standby
- Read replicas: 2-3 replicas for read-heavy dashboard queries
- Connection pooling: PgBouncer in transaction mode
- WAL archiving: Continuous to S3 for point-in-time recovery

### 2.3 Redis (Caching, Distributed Locks, Rate Limiting)

**Decision:** Redis 7+ (or AWS ElastiCache) for caching, distributed locking, and rate limiting.

**Justification:**
- **Idempotency:** Redis provides sub-millisecond lookups for idempotency key deduplication, critical for preventing double charges.
- **Distributed Locks:** Redlock algorithm for coordinating payment state transitions across multiple service instances.
- **Rate Limiting:** Token bucket implementation using Redis sorted sets provides accurate, distributed rate limiting.
- **Session/Cache:** Provider response caching, routing decision caching, and temporary state storage for multi-step payment flows.
- **Pub/Sub:** Real-time notifications for dashboard updates and webhook delivery coordination.

**Deployment Strategy:**
- Redis Cluster mode with 3 shards, each with 1 replica
- Separate Redis instances for: (1) Caching, (2) Locks/Idempotency, (3) Rate Limiting
- Persistence: AOF with fsync every second for idempotency store; no persistence for pure cache

### 2.4 Apache Kafka (Event Bus)

**Decision:** Kafka as the event streaming platform for all asynchronous communication.

**Justification:**
- **Durability:** Events are persisted to disk with configurable replication factor (3 for payment events). No event loss even during consumer failures.
- **Ordering:** Partition-level ordering guarantees events for a single payment are processed sequentially (partition by payment_id).
- **Replay:** Consumers can replay events from any offset, enabling audit reconstruction, debugging, and new consumer bootstrapping.
- **Throughput:** Handles millions of events per second, far exceeding payment volume requirements, providing headroom for growth.
- **Decoupling:** Services communicate through events without direct dependencies. Adding new consumers (analytics, audit, notifications) requires zero changes to producers.
- **Exactly-Once Semantics:** Kafka transactions combined with idempotent producers ensure each payment event is processed exactly once.

**Topic Design:**
- `payment.intents` - Payment intent lifecycle events
- `payment.attempts` - Individual payment attempt events
- `payment.completions` - Terminal payment state events
- `webhook.inbound` - Raw webhook payloads from providers
- `webhook.outbound` - Merchant webhook delivery events
- `routing.decisions` - Routing engine decisions for analysis
- `reconciliation.events` - Settlement and reconciliation events
- `audit.log` - Immutable audit trail events
- `risk.events` - Fraud detection and risk scoring events

### 2.5 Next.js / React / TypeScript (Frontend)

**Decision:** Next.js 14+ with React and TypeScript for the merchant dashboard.

**Justification:**
- **Server-Side Rendering:** SSR for initial page loads improves perceived performance for data-heavy dashboard views.
- **TypeScript:** End-to-end type safety from API response types to UI component props. Shared type definitions with API specifications.
- **Component Ecosystem:** Rich ecosystem of charting libraries (Recharts, Tremor), table components, and design systems suitable for financial dashboards.
- **API Routes:** Next.js API routes serve as BFF (Backend for Frontend) layer, aggregating multiple backend calls into dashboard-optimized responses.
- **Performance:** Automatic code splitting, image optimization, and incremental static regeneration for relatively static pages (documentation, configuration).
- **Developer Experience:** Hot module replacement, excellent debugging, and strong IDE support accelerate dashboard development.

**Architecture:**
- App Router with server components for data-heavy pages
- React Query (TanStack Query) for server state management
- Tailwind CSS + Shadcn/ui for consistent, accessible UI components
- Real-time updates via WebSocket connection to backend

### 2.6 AWS (Cloud Infrastructure)

**Decision:** Amazon Web Services as the primary cloud platform.

**Justification:**
- **India Region:** ap-south-1 (Mumbai) provides low-latency access for Indian merchants and payment providers. Data residency requirements satisfied.
- **Managed Services:** RDS for PostgreSQL, ElastiCache for Redis, MSK for Kafka reduce operational burden while maintaining security.
- **Compliance:** AWS India maintains SOC 2 Type II, ISO 27001, and PCI DSS Level 1 compliance for its managed services.
- **Network:** VPC with private subnets, security groups, and NACLs provide defense-in-depth. AWS PrivateLink for service-to-service communication.
- **Scalability:** Auto Scaling Groups, EKS for container orchestration, and managed service scaling handle growth without architectural changes.
- **Disaster Recovery:** Cross-region replication to ap-south-2 (Hyderabad) for DR, with S3 cross-region replication for backups.

**Multi-Region Strategy:**
- Primary: ap-south-1 (Mumbai)
- DR: ap-south-2 (Hyderabad)
- International (future): us-east-1 (Virginia), eu-west-1 (Ireland)

### 2.7 Docker (Containerization)

**Decision:** Docker containers for all service packaging and deployment.

**Justification:**
- **Reproducibility:** Identical containers run in development, CI/CD, staging, and production. Eliminates "works on my machine" issues.
- **Security:** Distroless base images minimize attack surface. No shell, package managers, or unnecessary binaries in production containers.
- **Resource Isolation:** CPU and memory limits per container prevent noisy-neighbor effects. OOM kills are isolated to individual services.
- **Immutability:** Containers are immutable artifacts. Configuration is injected via environment variables and secrets management.
- **Scanning:** Container images scanned for vulnerabilities in CI/CD pipeline (Trivy, Snyk).

**Container Strategy:**
```dockerfile
# Multi-stage build for Go services
FROM golang:1.22-alpine AS builder
# ... build steps ...

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=builder /app/service /service
USER nonroot:nonroot
ENTRYPOINT ["/service"]
```

### 2.8 Terraform (Infrastructure as Code)

**Decision:** Terraform for all infrastructure provisioning and management.

**Justification:**
- **Declarative:** Infrastructure defined as code, version controlled, peer reviewed. Changes are planned before application.
- **State Management:** Terraform state tracks actual infrastructure, enabling drift detection and safe modifications.
- **Modularity:** Reusable modules for common patterns (VPC, EKS cluster, RDS instance, ElastiCache cluster).
- **Multi-Environment:** Workspace-based or directory-based separation for dev/staging/production with shared modules.
- **Provider Ecosystem:** AWS provider is feature-complete, well-maintained, and supports day-0 resource provisioning.

**Structure:**
```
deploy/terraform/
├── modules/
│   ├── vpc/
│   ├── eks/
│   ├── rds/
│   ├── elasticache/
│   ├── msk/
│   └── monitoring/
├── environments/
│   ├── dev/
│   ├── staging/
│   └── production/
└── global/
    ├── iam/
    ├── route53/
    └── cloudfront/
```

### 2.9 GitHub Actions (CI/CD)

**Decision:** GitHub Actions for continuous integration and deployment.

**Justification:**
- **Integration:** Native integration with GitHub repository. PR checks, branch protection, and deployment environments are first-class features.
- **Security:** OIDC-based AWS authentication eliminates long-lived credentials. Secrets management integrated with repository settings.
- **Parallelism:** Matrix builds for multiple Go versions, parallel test execution, and concurrent deployments to different environments.
- **Marketplace:** Reusable actions for common tasks (Docker build, Terraform plan, Slack notification).
- **Cost:** Free tier covers initial needs; paid tier scales with build minutes.

**Pipeline Design:**
```yaml
# Simplified pipeline structure
on:
  push: [main]
  pull_request: [main]

jobs:
  lint-and-test:    # Go vet, golangci-lint, unit tests
  security-scan:    # Trivy, gosec, dependency audit
  integration-test: # Docker Compose-based integration tests
  build:           # Multi-arch Docker image build
  deploy-staging:  # Automatic deploy to staging
  deploy-prod:     # Manual approval + deploy to production
```

### 2.10 OpenTelemetry (Instrumentation)

**Decision:** OpenTelemetry as the unified observability instrumentation framework.

**Justification:**
- **Vendor Neutral:** Single instrumentation layer supports multiple backends (Prometheus, Jaeger, Grafana Cloud, Datadog) without code changes.
- **Distributed Tracing:** End-to-end trace from merchant API call through routing engine, provider adapter, and back. Essential for debugging payment failures.
- **Context Propagation:** W3C Trace Context propagation across service boundaries, including through Kafka consumers.
- **Auto-Instrumentation:** Automatic instrumentation for HTTP servers, gRPC, database drivers, and Redis clients reduces boilerplate.
- **Semantic Conventions:** Standard attribute names for HTTP, database, and messaging operations enable consistent querying.

**Implementation:**
- Traces: Every payment attempt generates a distributed trace spanning all services involved
- Metrics: Payment-specific metrics (success rate, latency by provider, routing decisions) exported as Prometheus metrics
- Logs: Structured JSON logs correlated with trace IDs for contextual debugging

### 2.11 Prometheus (Metrics)

**Decision:** Prometheus for metrics collection and alerting.

**Justification:**
- **Pull Model:** Prometheus scrapes metrics endpoints, simplifying service configuration and providing built-in service discovery.
- **PromQL:** Powerful query language for complex aggregations (e.g., provider success rate over 5-minute windows, P99 latency by merchant tier).
- **Alertmanager:** Rule-based alerting with routing, silencing, and escalation. Critical for payment platform SLO monitoring.
- **Recording Rules:** Pre-computed aggregations for dashboard performance (e.g., hourly success rates by provider).
- **Long-Term Storage:** Thanos sidecar for long-term metric storage in S3 with downsampling.

**Key Metrics:**
- `payos_payment_attempts_total{provider, status, method}`
- `payos_payment_duration_seconds{provider, phase}`
- `payos_routing_decisions_total{strategy, provider_selected}`
- `payos_provider_availability{provider}`
- `payos_webhook_delivery_duration_seconds{merchant, status}`

### 2.12 Grafana (Visualization)

**Decision:** Grafana for metrics visualization and operational dashboards.

**Justification:**
- **Multi-Source:** Unified dashboards combining Prometheus metrics, PostgreSQL queries, and ClickHouse analytics.
- **Alerting:** Visual alert rule configuration with multi-channel notification (Slack, PagerDuty, email).
- **Dashboard as Code:** Dashboard definitions stored as JSON in version control, deployed via Terraform/Grafana API.
- **Role-Based Access:** Different dashboard views for engineering, payments operations, risk team, and merchant support.
- **Annotations:** Mark deployments, incidents, and configuration changes on metric graphs for correlation.

**Dashboard Suite:**
- Engineering: Service health, error rates, latency distributions, deployment markers
- Payments Operations: Success rates by provider, routing performance, failed payment analysis
- Risk: Fraud scores distribution, block rates, false positive tracking
- Finance: Settlement status, reconciliation health, revenue metrics

### 2.13 Sentry (Error Tracking)

**Decision:** Sentry for application error tracking and performance monitoring.

**Justification:**
- **Grouping:** Intelligent error grouping reduces noise. A single provider API change causing thousands of errors appears as one issue.
- **Context:** Full stack traces with local variables, request data, and breadcrumbs (preceding events) for each error.
- **Release Tracking:** Errors correlated with specific releases. Regression detection when a new deploy introduces errors.
- **Performance:** Transaction-level performance monitoring complements OpenTelemetry traces with user-facing impact analysis.
- **Integrations:** GitHub integration links errors to commits. Slack/PagerDuty integration for real-time notification.

## 3. Request Flow Architecture

### 3.1 Payment Request Lifecycle

```
Merchant App
    │
    ▼
[1] Cloudflare Edge
    - TLS 1.3 termination
    - DDoS protection (L3/L4/L7)
    - WAF rules (OWASP Top 10)
    - Geographic routing
    - Bot detection
    │
    ▼
[2] API Gateway (Go service)
    - Request ID generation (ULID)
    - Request validation (JSON Schema)
    - API version routing
    - Request/response logging
    - Compression handling
    │
    ▼
[3] Authentication Layer
    - API key extraction and validation
    - Key scoping (live/test, permissions)
    - Merchant context resolution
    - Rate limit enforcement
    - IP allowlist check (if configured)
    │
    ▼
[4] Payment Orchestrator
    - Idempotency check (Redis)
    - Payment intent creation/lookup
    - State machine validation
    - Business rule evaluation
    │
    ├──────────────────────────────────────┐
    ▼                                      ▼
[5a] Routing Engine                   [5b] Risk Engine
    - Provider eligibility             - Fraud scoring
    - Cost calculation                 - Velocity checks
    - Success probability              - Amount thresholds
    - Load balancing                   - Device fingerprint
    - Failover rules                   - Merchant risk profile
    │                                      │
    └──────────────┬───────────────────────┘
                   ▼
[6] Workflow Engine
    - Orchestrate multi-step flows
    - 3DS authentication
    - Pre-authorization
    - Capture scheduling
    │
    ▼
[7] Provider Layer (Adapter Pattern)
    - Request transformation
    - Provider API call
    - Response normalization
    - Error classification
    - Timeout handling
    │
    ├─── Success ─── [8a] Complete payment, emit event
    │
    └─── Failure ─── [8b] Evaluate retry eligibility
                           │
                           ├─── Retryable ─── Return to [5a] Routing Engine
                           │
                           └─── Terminal ─── Mark failed, emit event
```

### 3.2 Event Propagation

After any state change:

```
State Change
    │
    ▼
[9] Event Bus (Kafka)
    │
    ├──► Webhook Delivery Service
    │        - Serialize event
    │        - Sign payload (HMAC-SHA256)
    │        - Deliver to merchant endpoint
    │        - Retry with exponential backoff
    │
    ├──► Analytics Pipeline
    │        - Aggregate metrics
    │        - Update provider scorecards
    │        - Feed ML models
    │
    ├──► Reconciliation Service
    │        - Match with provider settlements
    │        - Detect discrepancies
    │        - Generate alerts
    │
    ├──► Ledger Service
    │        - Create journal entries
    │        - Update account balances
    │        - Maintain audit trail
    │
    └──► Notification Service
             - Merchant alerts
             - Internal alerts
             - Escalation triggers
```

## 4. Service Architecture

### 4.1 Service Decomposition

| Service | Responsibility | Scaling Pattern |
|---------|---------------|-----------------|
| API Gateway | Request routing, validation, rate limiting | Horizontal (stateless) |
| Payment Service | Payment lifecycle management | Horizontal with partition affinity |
| Routing Service | Provider selection and optimization | Horizontal (stateless, cached) |
| Risk Service | Fraud detection and scoring | Horizontal (stateless) |
| Provider Adapters | External provider communication | Horizontal per provider |
| Webhook Service | Inbound webhook processing | Horizontal with ordering guarantees |
| Notification Service | Outbound webhook delivery | Horizontal with rate limiting |
| Ledger Service | Double-entry accounting | Serialized per account |
| Reconciliation Service | Settlement matching | Batch + real-time hybrid |
| Analytics Service | Metrics aggregation and reporting | Horizontal |
| Dashboard BFF | Frontend API aggregation | Horizontal (stateless) |

### 4.2 Inter-Service Communication

- **Synchronous (within payment path):** gRPC with circuit breakers, retries, and deadlines
- **Asynchronous (post-completion):** Kafka events with guaranteed delivery
- **Queries (dashboard):** Direct database reads via read replicas or materialized views

### 4.3 Data Ownership

Each service owns its data and exposes it only through its API or events:

- Payment Service owns: payment_intents, payment_attempts, payments
- Routing Service owns: routing_rules, routing_decisions
- Risk Service owns: risk_events, fraud_decisions
- Ledger Service owns: ledger_accounts, journal_entries, journal_lines
- Reconciliation Service owns: settlements, reconciliation_records

## 5. Network Architecture

### 5.1 VPC Design

```
VPC (10.0.0.0/16)
├── Public Subnets (10.0.0.0/20, 10.0.16.0/20, 10.0.32.0/20)
│   ├── ALB (Application Load Balancer)
│   ├── NAT Gateways
│   └── Bastion Host (emergency access only)
│
├── Private Subnets - Application (10.0.48.0/20, 10.0.64.0/20, 10.0.80.0/20)
│   ├── EKS Worker Nodes
│   └── Application Services
│
├── Private Subnets - Data (10.0.96.0/20, 10.0.112.0/20, 10.0.128.0/20)
│   ├── RDS PostgreSQL (Multi-AZ)
│   ├── ElastiCache Redis
│   └── MSK Kafka
│
└── Private Subnets - Management (10.0.144.0/20, 10.0.160.0/20)
    ├── Monitoring (Prometheus, Grafana)
    ├── Logging (ELK/Loki)
    └── CI/CD Runners
```

### 5.2 Security Groups

- ALB: Inbound 443 from Cloudflare IPs only
- Application: Inbound from ALB security group only
- Database: Inbound from Application security group on specific ports
- Cache: Inbound from Application security group on Redis port
- Kafka: Inbound from Application security group on Kafka ports

## 6. Deployment Architecture

### 6.1 Kubernetes (EKS)

```yaml
# Namespace isolation
namespaces:
  - payos-core          # Payment, routing, risk services
  - payos-providers     # Provider adapter services
  - payos-async         # Webhook, notification, reconciliation
  - payos-data          # Analytics, reporting services
  - payos-dashboard     # Frontend BFF
  - payos-monitoring    # Prometheus, Grafana, alerting
```

### 6.2 Deployment Strategy

- **Blue/Green Deployments** for critical path services (payment, routing)
- **Canary Deployments** for provider adapters (route 5% traffic, monitor, expand)
- **Rolling Updates** for non-critical services (dashboard, analytics)
- **Feature Flags** via LaunchDarkly or custom implementation for gradual rollout

### 6.3 Scaling Policies

| Service | Min Replicas | Max Replicas | Scale Metric |
|---------|-------------|-------------|--------------|
| API Gateway | 3 | 20 | Requests/sec |
| Payment Service | 3 | 15 | CPU + Request queue |
| Routing Service | 2 | 10 | Requests/sec |
| Risk Service | 2 | 10 | Requests/sec |
| Provider Adapters | 2 per provider | 8 per provider | Requests/sec |
| Webhook Service | 3 | 12 | Kafka consumer lag |
| Notification Service | 2 | 10 | Queue depth |

## 7. Data Architecture

### 7.1 Data Flow

```
Hot Path (< 100ms)
├── PostgreSQL: Current payment state, active transactions
├── Redis: Idempotency keys, locks, rate limits, routing cache
└── In-memory: Provider configs, routing rules (refreshed every 30s)

Warm Path (< 5s)
├── PostgreSQL Read Replicas: Dashboard queries, reports
├── Materialized Views: Aggregated metrics, merchant summaries
└── ClickHouse: Real-time analytics, provider performance

Cold Path (minutes to hours)
├── S3: Raw event archives, webhook payloads, audit logs
├── Glacier: Long-term retention (7+ years for financial records)
└── Data Lake: ML training data, historical analysis
```

### 7.2 Data Retention Strategy

| Data Category | Hot Storage | Warm Storage | Cold Storage | Total Retention |
|---------------|-------------|-------------|-------------|-----------------|
| Payment Records | 90 days | 2 years | 7 years | 10 years |
| Audit Logs | 30 days | 1 year | 7 years | 8 years |
| Webhook Payloads | 30 days | 6 months | 2 years | 2.5 years |
| Analytics Events | 7 days | 90 days | 2 years | 2 years |
| Provider Responses | 30 days | 1 year | 5 years | 6 years |

## 8. Disaster Recovery

### 8.1 Recovery Objectives

| Tier | Services | RTO | RPO |
|------|----------|-----|-----|
| Tier 1 | Payment processing, routing | 5 minutes | 0 (synchronous replication) |
| Tier 2 | Webhooks, notifications | 15 minutes | 1 minute |
| Tier 3 | Dashboard, analytics | 1 hour | 5 minutes |
| Tier 4 | Reporting, batch processing | 4 hours | 1 hour |

### 8.2 DR Strategy

- **Database:** Synchronous replication to standby in same region; async cross-region to DR
- **Application:** EKS cluster in DR region in warm standby (scaled down but deployed)
- **DNS:** Route53 health checks with automatic failover to DR region
- **Data:** S3 cross-region replication; Kafka MirrorMaker for event replication

## 9. Technology Evaluation Criteria

Each technology choice was evaluated against:

1. **Reliability:** Can it provide 99.99% uptime for payment processing?
2. **Security:** Does it meet financial services security requirements?
3. **Performance:** Can it handle target throughput with acceptable latency?
4. **Operability:** Can a small team operate it effectively?
5. **Cost:** Is the cost structure viable at current and projected scale?
6. **Ecosystem:** Is there adequate community support, documentation, and talent?
7. **Compliance:** Does it support regulatory requirements (data residency, audit, encryption)?

## 10. Architecture Decision Records (ADR) Summary

| ADR | Decision | Status | Date |
|-----|----------|--------|------|
| ADR-001 | Go for backend services | Accepted | Day 1 |
| ADR-002 | PostgreSQL as primary database | Accepted | Day 1 |
| ADR-003 | Kafka for event streaming | Accepted | Day 1 |
| ADR-004 | EKS for container orchestration | Accepted | Day 1 |
| ADR-005 | Multi-region active-passive DR | Accepted | Day 1 |
| ADR-006 | gRPC for internal service communication | Accepted | Day 1 |
| ADR-007 | OpenTelemetry for unified observability | Accepted | Day 1 |
| ADR-008 | Next.js for merchant dashboard | Accepted | Day 1 |
| ADR-009 | Redis for idempotency and rate limiting | Accepted | Day 1 |
| ADR-010 | Terraform for infrastructure management | Accepted | Day 1 |

Each ADR follows the format: Context, Decision, Consequences, Alternatives Considered.
