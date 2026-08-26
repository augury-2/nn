# PAYOS - Programmable Financial Operating System

A programmable financial operating system for internet businesses: one infrastructure layer for payments, payment orchestration, intelligent routing, billing, reconciliation, revenue recovery, risk, payouts, treasury and eventually embedded financial services.

## Architecture

PAYOS is designed as a modular, event-driven platform built for reliability, scalability, and financial correctness.

### Core Capabilities

- **Payment Orchestration** - Unified API across multiple payment providers
- **Intelligent Routing** - ML-driven transaction routing for optimal success rates and cost
- **Double-Entry Ledger** - Immutable, auditable financial record-keeping
- **Reconciliation Engine** - Automated matching and settlement verification
- **Risk & Fraud** - Real-time transaction scoring and policy enforcement
- **Revenue Recovery** - Smart retry logic and dunning management
- **Webhook Processing** - Reliable, idempotent event ingestion from providers

### Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend Services | Go 1.22+ |
| Frontend Dashboard | Next.js, React, TypeScript |
| Database | PostgreSQL 16 |
| Cache & Queues | Redis 7 |
| Event Streaming | Kafka (when justified) |
| Observability | OpenTelemetry, Prometheus, Grafana, Sentry |
| Infrastructure | AWS, Docker, Terraform, Kubernetes |
| CI/CD | GitHub Actions |

## Project Structure

```
.
├── cmd/              # Service entry points
│   ├── api/          # HTTP API server
│   └── worker/       # Background job processor
├── internal/         # Private application packages
│   ├── domain/       # Core business entities and value objects
│   ├── provider/     # Payment provider adapters (Stripe, Razorpay, etc.)
│   ├── routing/      # Intelligent payment routing engine
│   ├── webhook/      # Webhook ingestion and processing
│   ├── ledger/       # Double-entry accounting ledger
│   ├── reconciliation/ # Settlement reconciliation
│   ├── risk/         # Risk scoring and fraud detection
│   ├── middleware/   # HTTP middleware (auth, logging, tracing)
│   └── store/        # Database access layer
├── pkg/payos/        # Public SDK / shared library
├── api/              # OpenAPI specifications
├── dashboard/        # Next.js frontend application
├── deploy/           # Deployment configurations
│   ├── docker/       # Docker configurations
│   ├── terraform/    # Infrastructure as Code
│   └── k8s/          # Kubernetes manifests
├── migrations/       # Database migrations
├── scripts/          # Development and operational scripts
├── tests/            # Integration and E2E tests
│   ├── integration/  # Integration test suites
│   └── e2e/          # End-to-end test suites
└── docs/             # Documentation
```

## Getting Started

### Prerequisites

- Go 1.22+
- Docker & Docker Compose
- Node.js 20+ (for dashboard)
- PostgreSQL 16
- Redis 7

### Development Setup

```bash
# Clone the repository
git clone https://github.com/augury-2/nn.git
cd nn

# Copy environment configuration
cp .env.example .env

# Start infrastructure services
docker-compose up -d postgres redis

# Run database migrations
make migrate

# Build and run the API server
make build
make run

# Run tests
make test
```

### Makefile Targets

```bash
make build          # Build Go binaries
make test           # Run unit tests
make lint           # Run linters
make docker-build   # Build Docker images
make migrate        # Run database migrations
make dev            # Start development environment
```

## Contributing

1. Follow Go conventions and project patterns
2. All financial operations must maintain double-entry integrity
3. Write tests for business logic
4. Use structured logging with correlation IDs
5. Document API changes in OpenAPI specs

## License

Proprietary - All rights reserved.
