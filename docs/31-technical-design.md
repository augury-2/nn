# Part XLVII: Technical Design Document (TDD)

## 1. Architecture Overview

```mermaid
graph TB
    subgraph "External"
        M[Merchant Application]
        P1[Razorpay]
        P2[Cashfree]
        P3[PayU]
    end

    subgraph "Edge Layer"
        CF[Cloudflare WAF/DDoS]
        ALB[Application Load Balancer]
    end

    subgraph "Application Layer"
        GW[API Gateway Service]
        AUTH[Auth Service]
        PS[Payment Service]
        RS[Routing Service]
        RISK[Risk Service]
        WH[Webhook Service]
        NOT[Notification Service]
        LED[Ledger Service]
        REC[Reconciliation Service]
    end

    subgraph "Provider Adapters"
        PA1[Razorpay Adapter]
        PA2[Cashfree Adapter]
        PA3[PayU Adapter]
    end

    subgraph "Data Layer"
        PG[(PostgreSQL)]
        RD[(Redis)]
        KF[Kafka]
        CH[(ClickHouse)]
        S3[(S3)]
    end

    subgraph "Observability"
        PROM[Prometheus]
        GRAF[Grafana]
        SENT[Sentry]
        OTEL[OpenTelemetry Collector]
    end

    M --> CF --> ALB --> GW
    GW --> AUTH
    GW --> PS
    PS --> RS
    PS --> RISK
    PS --> PA1
    PS --> PA2
    PS --> PA3
    PA1 --> P1
    PA2 --> P2
    PA3 --> P3
    PS --> KF
    KF --> WH
    KF --> NOT
    KF --> LED
    KF --> REC
    PS --> PG
    PS --> RD
    RS --> RD
    RS --> PG
    LED --> PG
    REC --> PG
    WH --> PG
    REC --> CH
    PS --> OTEL
    OTEL --> PROM
    PROM --> GRAF
    PS --> SENT
```

## 2. Service Architecture

```mermaid
graph LR
    subgraph "Payment Service"
        PI[Payment Intent Handler]
        SM[State Machine]
        IDEM[Idempotency Manager]
        ATT[Attempt Manager]
    end

    subgraph "Routing Service"
        RE[Rule Engine]
        SC[Score Calculator]
        HM[Health Monitor]
        FC[Failover Controller]
    end

    subgraph "Provider Layer"
        PF[Provider Factory]
        RP[Razorpay Impl]
        CF2[Cashfree Impl]
        PU[PayU Impl]
        NRM[Response Normalizer]
    end

    PI --> SM
    PI --> IDEM
    SM --> ATT
    ATT --> RE
    RE --> SC
    SC --> HM
    RE --> FC
    ATT --> PF
    PF --> RP
    PF --> CF2
    PF --> PU
    RP --> NRM
    CF2 --> NRM
    PU --> NRM
```

## 3. Database Architecture

```mermaid
erDiagram
    organizations ||--o{ merchants : has
    organizations ||--o{ users : has
    organizations ||--o{ api_keys : has
    merchants ||--o{ payment_intents : processes
    merchants ||--o{ provider_accounts : connects
    merchants ||--o{ routing_rules : configures
    payment_intents ||--o{ payment_attempts : generates
    payment_intents ||--o| payments : results_in
    payment_attempts ||--|| routing_decisions : uses
    payment_attempts ||--o{ provider_transactions : creates
    payments ||--o{ refunds : may_have
    payments ||--o{ disputes : may_have
    providers ||--o{ provider_accounts : manages
    ledger_accounts ||--o{ journal_lines : contains
    journal_entries ||--o{ journal_lines : has
    settlements ||--o{ settlement_lines : contains
```

### 3.1 Partitioning Strategy

```mermaid
graph TD
    subgraph "Hot Partition (Current Month)"
        H1[payment_intents_2024_01]
        H2[payment_attempts_2024_01]
        H3[provider_transactions_2024_01]
    end

    subgraph "Warm Partition (Last 3 Months)"
        W1[payment_intents_2023_10-12]
        W2[payment_attempts_2023_10-12]
    end

    subgraph "Cold Storage (Archive)"
        C1[S3: Older than 3 months]
    end

    H1 --> W1
    W1 --> C1
```

## 4. Payment Processing Flow

```mermaid
sequenceDiagram
    participant M as Merchant
    participant GW as API Gateway
    participant PS as Payment Service
    participant RS as Routing Service
    participant RK as Risk Service
    participant PA as Provider Adapter
    participant P as Provider API
    participant K as Kafka
    participant WH as Webhook Service

    M->>GW: POST /v1/payment-intents (Idempotency-Key)
    GW->>GW: Validate request, rate limit
    GW->>PS: Create payment intent
    PS->>PS: Check idempotency (Redis)
    PS->>PS: Create intent (DB)
    PS-->>M: 201 Created {intent}

    M->>GW: POST /v1/payments/{id}/confirm
    GW->>PS: Confirm payment
    PS->>PS: Validate state (created -> processing)
    PS->>RK: Evaluate risk
    RK-->>PS: Risk score + decision
    PS->>RS: Route payment
    RS->>RS: Evaluate rules, score providers
    RS-->>PS: Routing decision {provider: razorpay}
    PS->>PA: Process payment
    PA->>P: Provider API call
    
    alt Success
        P-->>PA: Success response
        PA-->>PS: Normalized success
        PS->>PS: State: processing -> succeeded
        PS->>K: Emit payment.succeeded event
        PS-->>M: 200 OK {succeeded}
        K->>WH: Deliver webhook to merchant
    else Failure (retryable)
        P-->>PA: Decline response
        PA-->>PS: Normalized failure (soft_decline)
        PS->>RS: Re-route (exclude razorpay)
        RS-->>PS: {provider: cashfree}
        PS->>PA: Retry with cashfree
        PA->>P: Provider API call
        P-->>PA: Success
        PA-->>PS: Normalized success
        PS->>PS: State: processing -> succeeded
        PS->>K: Emit payment.recovered event
        PS-->>M: 200 OK {succeeded, attempts: 2}
    else Failure (terminal)
        P-->>PA: Hard decline
        PA-->>PS: Normalized failure (not retryable)
        PS->>PS: State: processing -> failed
        PS->>K: Emit payment.failed event
        PS-->>M: 200 OK {failed}
    end
```

## 5. Event-Driven Architecture

```mermaid
graph TB
    subgraph "Producers"
        PS2[Payment Service]
        WH2[Webhook Receiver]
        REC2[Reconciliation]
    end

    subgraph "Kafka Topics"
        T1[payment.events]
        T2[webhook.inbound]
        T3[routing.decisions]
        T4[audit.events]
        T5[settlement.events]
    end

    subgraph "Consumers"
        C1[Webhook Delivery]
        C2[Ledger Service]
        C3[Analytics Pipeline]
        C4[Notification Service]
        C5[Audit Logger]
    end

    PS2 --> T1
    PS2 --> T3
    PS2 --> T4
    WH2 --> T2
    REC2 --> T5

    T1 --> C1
    T1 --> C2
    T1 --> C3
    T1 --> C4
    T2 --> C3
    T3 --> C3
    T4 --> C5
    T5 --> C2
```

## 6. Idempotency and Queue Architecture

```mermaid
flowchart TD
    A[Request arrives] --> B{Check Redis cache}
    B -->|Cache hit| C[Return cached response]
    B -->|Cache miss| D{Check PostgreSQL}
    D -->|Record exists, done| E[Return stored response]
    D -->|Record exists, processing| F[Return 409 Conflict]
    D -->|Not found| G[Create record, status=processing]
    G --> H[Acquire distributed lock]
    H -->|Lock acquired| I[Execute operation]
    H -->|Lock failed| J[Return 503 Retry]
    I -->|Success| K[Store response, status=done]
    I -->|Failure| L{Retryable?}
    L -->|Yes| M[Store error, status=failed, allow retry]
    L -->|No| N[Store error, status=done]
    K --> O[Cache in Redis, TTL 24h]
    O --> P[Return response]
```

## 7. Security Architecture

```mermaid
graph TB
    subgraph "Internet"
        Client[Merchant Client]
    end

    subgraph "Edge Security"
        CF3[Cloudflare<br>DDoS + WAF + Bot Detection]
    end

    subgraph "Network Security"
        VPC[AWS VPC]
        subgraph "Public Subnet"
            ALB2[ALB<br>TLS Termination]
        end
        subgraph "Private Subnet - App"
            EKS[EKS Pods<br>Security Groups]
        end
        subgraph "Private Subnet - Data"
            DB[RDS<br>Encryption at Rest]
            CACHE[ElastiCache<br>Encryption]
            MQ[MSK<br>Encryption]
        end
    end

    subgraph "Secrets"
        KMS[AWS KMS<br>Envelope Encryption]
        SM2[Secrets Manager<br>Credential Storage]
    end

    Client -->|HTTPS| CF3
    CF3 -->|Verified Traffic| ALB2
    ALB2 -->|Internal TLS| EKS
    EKS -->|TLS| DB
    EKS -->|TLS| CACHE
    EKS -->|TLS| MQ
    EKS --> KMS
    EKS --> SM2
```

## 8. Observability Architecture

```mermaid
graph LR
    subgraph "Application"
        APP[Go Services<br>OTel SDK]
    end

    subgraph "Collection"
        OTEL2[OTel Collector]
        FL[Fluent Bit<br>Logs]
    end

    subgraph "Storage"
        PROM2[Prometheus<br>Metrics]
        JAEG[Jaeger<br>Traces]
        LOKI[Loki<br>Logs]
    end

    subgraph "Visualization"
        GRAF2[Grafana<br>Dashboards + Alerts]
    end

    subgraph "Error Tracking"
        SENT2[Sentry]
    end

    APP -->|Metrics + Traces| OTEL2
    APP -->|Logs| FL
    APP -->|Errors| SENT2
    OTEL2 -->|Metrics| PROM2
    OTEL2 -->|Traces| JAEG
    FL -->|Logs| LOKI
    PROM2 --> GRAF2
    JAEG --> GRAF2
    LOKI --> GRAF2
```

## 9. Scaling Architecture

```mermaid
graph TB
    subgraph "Auto-Scaling"
        HPA[Horizontal Pod Autoscaler]
        VPA[Vertical Pod Autoscaler]
    end

    subgraph "Compute Scaling"
        API_PODS[API Gateway<br>3-20 pods]
        PAY_PODS[Payment Service<br>3-15 pods]
        ROUTE_PODS[Routing Service<br>2-10 pods]
    end

    subgraph "Data Scaling"
        PG_READ[PG Read Replicas<br>2-5 replicas]
        REDIS_CLUSTER[Redis Cluster<br>3-6 shards]
        KAFKA_PART[Kafka<br>Partitions scale]
    end

    HPA -->|CPU/Memory/Custom| API_PODS
    HPA -->|CPU/Memory/Custom| PAY_PODS
    HPA -->|Consumer Lag| ROUTE_PODS
    VPA --> API_PODS
```

## 10. Failure Recovery Architecture

```mermaid
stateDiagram-v2
    [*] --> Healthy
    Healthy --> Degraded: Provider failure detected
    Degraded --> CircuitOpen: Failure threshold exceeded
    CircuitOpen --> HalfOpen: Recovery timer expires
    HalfOpen --> Healthy: Test request succeeds
    HalfOpen --> CircuitOpen: Test request fails
    
    Degraded --> Healthy: Provider recovers
    
    note right of CircuitOpen
        No traffic sent to provider
        All traffic routed to alternatives
    end note
    
    note right of HalfOpen
        Single test request sent
        Monitor response
    end note
```

## 11. Deployment Architecture

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        GH[GitHub<br>Push to main]
        GA[GitHub Actions<br>Build + Test]
        ECR[ECR<br>Container Registry]
    end

    subgraph "Deployment Environments"
        DEV[Development<br>Feature branches]
        STG[Staging<br>Pre-production]
        PRD[Production<br>Blue/Green]
    end

    subgraph "Production"
        B[Blue Deployment<br>Current]
        G[Green Deployment<br>New Version]
        LB[Load Balancer<br>Traffic Switch]
    end

    GH --> GA
    GA --> ECR
    ECR --> DEV
    DEV -->|Auto| STG
    STG -->|Manual Approve| PRD
    PRD --> G
    LB -->|100%| B
    LB -.->|Canary 5%| G
    G -->|Verified| LB
```

## 12. Disaster Recovery Architecture

```mermaid
graph TB
    subgraph "Primary Region: ap-south-1 (Mumbai)"
        P_EKS[EKS Cluster<br>Active]
        P_RDS[RDS Primary<br>Active]
        P_REDIS[Redis<br>Active]
        P_KAFKA[MSK<br>Active]
    end

    subgraph "DR Region: ap-south-2 (Hyderabad)"
        D_EKS[EKS Cluster<br>Warm Standby]
        D_RDS[RDS Replica<br>Read-only]
        D_REDIS[Redis<br>Standby]
        D_KAFKA[MSK<br>Mirror]
    end

    subgraph "Global"
        R53[Route53<br>Health-based Routing]
        S3_BACKUP[S3<br>Cross-region Backups]
    end

    P_RDS -->|Async Replication| D_RDS
    P_KAFKA -->|MirrorMaker| D_KAFKA
    P_EKS --> S3_BACKUP
    R53 -->|Active| P_EKS
    R53 -.->|Failover| D_EKS
```

---

## 13. API Gateway Design

### Request Processing Pipeline

```go
// Middleware chain for every request
func setupMiddleware(router *chi.Mux) {
    router.Use(middleware.RequestID)       // Generate unique request ID
    router.Use(middleware.RealIP)          // Extract real IP from proxy headers
    router.Use(observability.Tracing)      // OpenTelemetry trace start
    router.Use(observability.Metrics)      // Prometheus request metrics
    router.Use(security.RateLimiter)       // Token bucket rate limiting
    router.Use(security.Authenticate)     // API key validation
    router.Use(middleware.Timeout(30*time.Second))
    router.Use(validation.RequestBody)     // JSON schema validation
    router.Use(logging.StructuredLogger)   // Structured request logging
}
```

### Error Handling

```go
// Consistent error response across all endpoints
type APIError struct {
    Type      string `json:"type"`
    Code      string `json:"code"`
    Message   string `json:"message"`
    Param     string `json:"param,omitempty"`
    DocURL    string `json:"doc_url,omitempty"`
    RequestID string `json:"request_id"`
}

func handleError(w http.ResponseWriter, err error) {
    var apiErr *APIError
    switch {
    case errors.Is(err, ErrNotFound):
        apiErr = &APIError{Type: "not_found_error", Code: "resource_not_found"}
    case errors.Is(err, ErrInvalidState):
        apiErr = &APIError{Type: "conflict_error", Code: "invalid_state_transition"}
    default:
        apiErr = &APIError{Type: "api_error", Code: "internal_error"}
        sentry.CaptureException(err)
    }
    
    writeJSON(w, apiErr.HTTPStatus(), apiErr)
}
```

---

## 14. Provider Adapter Interface

```go
// Every provider implements this interface
type ProviderAdapter interface {
    // Payment operations
    Authorize(ctx context.Context, req *AuthorizeRequest) (*AuthorizeResponse, error)
    Capture(ctx context.Context, req *CaptureRequest) (*CaptureResponse, error)
    Void(ctx context.Context, req *VoidRequest) (*VoidResponse, error)
    Refund(ctx context.Context, req *RefundRequest) (*RefundResponse, error)
    
    // Status operations
    GetStatus(ctx context.Context, ref string) (*StatusResponse, error)
    
    // Webhook operations
    VerifyWebhook(payload []byte, headers http.Header) error
    ParseWebhook(payload []byte) (*NormalizedWebhook, error)
    
    // Health
    HealthCheck(ctx context.Context) (*HealthStatus, error)
    
    // Metadata
    Code() string
    SupportedMethods() []PaymentMethod
    SupportedCurrencies() []string
}
```

---

## 15. Technology Decisions Summary

| Layer | Technology | Justification |
|-------|-----------|---------------|
| Language | Go 1.22+ | Performance, type safety, concurrency |
| Web Framework | chi router | Lightweight, middleware-compatible |
| Database | PostgreSQL 16 (RDS) | ACID, JSON, partitioning, RLS |
| Cache | Redis 7 (ElastiCache) | Idempotency, locks, rate limits |
| Message Queue | Kafka (MSK) | Durability, ordering, replay |
| Analytics DB | ClickHouse | Columnar, fast aggregations |
| Frontend | Next.js 14 + React | SSR, TypeScript, component ecosystem |
| Container | Docker + EKS | Scalability, isolation |
| CI/CD | GitHub Actions | Native integration |
| IaC | Terraform | Declarative, multi-env |
| Monitoring | Prometheus + Grafana | Industry standard, PromQL |
| Tracing | OpenTelemetry + Jaeger | Vendor neutral, distributed |
| Error Tracking | Sentry | Grouping, release tracking |
| CDN/WAF | Cloudflare | DDoS, edge security |
| Secrets | AWS Secrets Manager + KMS | Rotation, encryption |
