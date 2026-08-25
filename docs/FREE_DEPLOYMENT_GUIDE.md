# PAYOS Free Deployment Guide

Deploy the complete PAYOS payment orchestration platform at **zero cost** using free tiers from modern cloud providers.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Recommended Free Stack](#recommended-free-stack)
3. [Quick Start (Zero-Cost Launch)](#quick-start-zero-cost-launch)
4. [Backend Deployment (Go API)](#backend-deployment-go-api)
5. [Database (PostgreSQL)](#database-postgresql)
6. [Redis / Cache](#redis--cache)
7. [Frontend Deployment (Next.js Dashboard)](#frontend-deployment-nextjs-dashboard)
8. [CI/CD Pipeline](#cicd-pipeline)
9. [Monitoring and Observability](#monitoring-and-observability)
10. [Custom Domain Options](#custom-domain-options)
11. [Environment Variables Reference](#environment-variables-reference)
12. [Provider Comparison Table](#provider-comparison-table)
13. [Scaling Beyond Free Tier](#scaling-beyond-free-tier)
14. [Troubleshooting](#troubleshooting)

---

## Architecture Overview

```
                    +-------------------+
                    |   Vercel (Free)   |
                    |  Next.js Dashboard|
                    +--------+----------+
                             |
                             | HTTPS
                             v
                    +-------------------+
                    | Render / Railway  |
                    |   Go API Server   |
                    +--------+----------+
                             |
              +--------------+--------------+
              |                             |
    +---------v---------+       +----------v----------+
    |  Neon PostgreSQL  |       |   Upstash Redis     |
    |  (Free 0.5 GB)   |       |  (10K cmds/day)     |
    +-------------------+       +---------------------+
```

## Recommended Free Stack

| Component | Provider | Free Tier Limits | Why This Choice |
|-----------|----------|-----------------|-----------------|
| **Backend (Go)** | Render.com | 750 hours/month, auto-sleep | Best DX, native Docker support |
| **Database** | Neon.tech | 0.5 GB storage, autoscale to zero | Serverless Postgres, generous free tier |
| **Redis** | Upstash | 10K commands/day, 256MB | REST API works everywhere, no persistent connection needed |
| **Frontend** | Vercel | Unlimited hobby deploys | Built for Next.js, instant deploys |
| **CI/CD** | GitHub Actions | 2000 min/month (public repos) | Already configured |
| **Monitoring** | Grafana Cloud | 10K series, 50GB logs | Industry standard, free tier is generous |

### Alternative Options

| Component | Alternative 1 | Alternative 2 | Alternative 3 |
|-----------|--------------|--------------|--------------|
| **Backend** | Railway (500 hrs/mo) | Fly.io (3 VMs free) | Koyeb (1 nano instance) |
| **Database** | Supabase (500MB) | Railway Postgres | CockroachDB Serverless (10GB) |
| **Redis** | Redis Cloud (30MB) | Railway Redis | Momento (free tier) |
| **Frontend** | Netlify (100GB BW) | Cloudflare Pages (unlimited) | Railway |

---

## Quick Start (Zero-Cost Launch)

Follow these steps to go from zero to deployed in under 30 minutes.

### Prerequisites

- GitHub account (public repository for free CI/CD)
- Node.js 20+ (for dashboard)
- Go 1.22+ (for local testing)

### Step 1: Set Up Database (Neon)

1. Sign up at [neon.tech](https://neon.tech)
2. Create a new project named `payos`
3. Copy the connection string (format: `postgres://user:pass@ep-xxx.region.aws.neon.tech/payos?sslmode=require`)
4. Run migrations against your Neon database:
   ```bash
   # Install golang-migrate
   go install -tags 'postgres' github.com/golang-migrate/migrate/v4/cmd/migrate@latest

   # Run migrations
   export DATABASE_URL="postgres://user:pass@ep-xxx.region.aws.neon.tech/payos?sslmode=require"
   migrate -path ./migrations -database "$DATABASE_URL" up
   ```

### Step 2: Set Up Redis (Upstash)

1. Sign up at [upstash.com](https://upstash.com)
2. Create a new Redis database in the region closest to your backend
3. Copy the Redis URL and token
4. Note: Upstash uses REST API - the standard Redis URL also works with Go redis clients

### Step 3: Deploy Backend (Render)

1. Sign up at [render.com](https://render.com)
2. Connect your GitHub repository
3. Click "New Web Service"
4. Use these settings:
   - **Root Directory**: `.` (project root)
   - **Build Command**: `go build -o bin/payos-api ./cmd/api/`
   - **Start Command**: `./bin/payos-api`
   - **Instance Type**: Free
5. Add environment variables (see [Environment Variables Reference](#environment-variables-reference))
6. Deploy

Alternatively, use the `render.yaml` blueprint in this repo:
```bash
# The render.yaml at the root will auto-configure everything
# Just connect the repo and Render detects it
```

### Step 4: Deploy Frontend (Vercel)

1. Sign up at [vercel.com](https://vercel.com)
2. Import your GitHub repository
3. Set the **Root Directory** to `dashboard`
4. Add environment variable:
   - `NEXT_PUBLIC_API_URL` = `https://your-render-service.onrender.com/v1`
5. Deploy

Or use the Vercel CLI:
```bash
cd dashboard
npx vercel --prod
```

### Step 5: Set Up Monitoring (Grafana Cloud)

1. Sign up at [grafana.com](https://grafana.com/products/cloud/)
2. Create a free stack
3. Note your Prometheus remote write URL and Grafana Loki URL
4. Add the OTEL endpoint to your backend environment variables

### Step 6: Verify Deployment

```bash
# Health check
curl https://your-render-service.onrender.com/health

# Create a test payment intent
curl -X POST https://your-render-service.onrender.com/v1/payment-intents \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{"amount": 1000, "currency": "USD", "merchant_id": "test"}'
```

---

## Backend Deployment (Go API)

### Option A: Render.com (Recommended)

**Free Tier:** 750 hours/month, auto-sleeps after 15 min inactivity, 512MB RAM

The `render.yaml` in this repository auto-configures the service:

```yaml
# Already provided at /render.yaml
```

**Pros:**
- Native Docker and Go support
- Automatic deploys from GitHub
- Free TLS certificates
- Background workers supported

**Cons:**
- Service sleeps after 15 minutes of inactivity (cold start ~30s)
- Limited to 750 hours on free tier

**Wake-up strategy:** Use a free cron service like [cron-job.org](https://cron-job.org) to ping your `/health` endpoint every 14 minutes.

### Option B: Railway.app

**Free Tier:** $5 credit/month (covers ~500 hours of small instance), 512MB RAM, 1GB disk

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

Uses `railway.json` in this repository for configuration.

**Pros:**
- No sleep on free tier (until credits run out)
- Built-in PostgreSQL and Redis add-ons
- Excellent developer experience

**Cons:**
- $5/month credit can run out with heavy usage
- Requires credit card for verification

### Option C: Fly.io

**Free Tier:** 3 shared-cpu-1x VMs (256MB each), 3GB persistent storage

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Deploy
fly auth login
fly launch  # uses fly.toml from this repo
fly deploy
```

Uses `fly.toml` in this repository.

**Pros:**
- Multiple regions available
- Persistent volumes for free
- Good for background workers too

**Cons:**
- Requires credit card even for free tier
- 256MB RAM per VM (tight for Go services with many connections)

### Option D: Koyeb

**Free Tier:** 1 nano instance (256MB RAM, 0.1 vCPU), auto-sleep

```bash
# Install Koyeb CLI
curl -fsSL https://raw.githubusercontent.com/koyeb/koyeb-cli/master/install.sh | sh

# Deploy from Docker
koyeb app create payos-api
koyeb service create payos-api/api \
  --docker "ghcr.io/your-org/payos-api:latest" \
  --port 8080:http \
  --env "DB_HOST=your-neon-host" \
  --instance-type free
```

### Option E: Google Cloud Run

**Free Tier:** 2 million requests/month, 360K vCPU-seconds, 180K GiB-seconds

```bash
# Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/payos-api

# Deploy
gcloud run deploy payos-api \
  --image gcr.io/PROJECT_ID/payos-api \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars "DB_HOST=your-neon-host,REDIS_HOST=your-upstash-host"
```

**Pros:**
- Scales to zero (pay nothing when idle)
- Very generous free tier
- Enterprise-grade infrastructure

**Cons:**
- Requires Google Cloud account with billing enabled
- Cold starts can be 2-5 seconds
- More complex setup

---

## Database (PostgreSQL)

### Option A: Neon.tech (Recommended)

**Free Tier:** 0.5 GB storage, 1 project, autoscale to zero, branching

1. Create account at [neon.tech](https://neon.tech)
2. Create project `payos`
3. Connection string format:
   ```
   postgres://[user]:[password]@[host].neon.tech/payos?sslmode=require
   ```

**Configuration for PAYOS:**
```bash
DB_HOST=ep-xxx-yyy-123456.us-east-2.aws.neon.tech
DB_PORT=5432
DB_USER=payos_owner
DB_PASSWORD=<from-neon-dashboard>
DB_NAME=payos
DB_SSL_MODE=require
```

**Why Neon:**
- Serverless - scales to zero when not in use
- Branching - create database branches for testing
- 0.5 GB is plenty for development/MVP (PAYOS schema is ~50KB)
- Autosuspend after 5 minutes of inactivity

### Option B: Supabase

**Free Tier:** 500 MB storage, 2 projects, 50K monthly active users

1. Create project at [supabase.com](https://supabase.com)
2. Go to Settings > Database > Connection string
3. Use the "URI" format connection string

**Note:** Supabase pauses projects after 1 week of inactivity on free tier.

### Option C: CockroachDB Serverless

**Free Tier:** 10 GB storage, 50M request units/month

CockroachDB is PostgreSQL-compatible. Most PAYOS queries will work without modification.

```bash
DB_HOST=free-tier.cockroachlabs.cloud
DB_PORT=26257
DB_SSL_MODE=verify-full
```

---

## Redis / Cache

### Option A: Upstash (Recommended)

**Free Tier:** 10,000 commands/day, 256 MB storage, REST API

1. Create account at [upstash.com](https://upstash.com)
2. Create Redis database
3. Copy connection details

**Configuration:**
```bash
REDIS_HOST=<your-id>.upstash.io
REDIS_PORT=6379
REDIS_PASSWORD=<your-password>
# For TLS (recommended):
REDIS_TLS=true
```

**Why Upstash:**
- REST API means no persistent connections (works with serverless)
- Global replication available
- 10K commands/day is enough for development

**Optimization tips for staying within limits:**
- Cache aggressively (set longer TTLs)
- Batch operations where possible
- Use idempotency keys only for write operations

### Option B: Redis Cloud (Redis Labs)

**Free Tier:** 30 MB storage, 30 connections

1. Sign up at [redis.com/try-free](https://redis.com/try-free/)
2. Create a free subscription
3. Create a database

### Option C: Momento

**Free Tier:** 5 GB transfer/month

Momento is a serverless cache with a generous free tier but uses a proprietary SDK.

---

## Frontend Deployment (Next.js Dashboard)

### Option A: Vercel (Recommended)

**Free Tier:** Unlimited deploys, 100 GB bandwidth, serverless functions

The `vercel.json` in the `dashboard/` directory configures:
- Build settings for Next.js
- API rewrites to the Go backend
- Edge caching headers

```bash
cd dashboard
npx vercel
```

**Configuration:**
- Framework Preset: Next.js
- Root Directory: `dashboard`
- Build Command: `npm run build`
- Output Directory: `.next`
- Environment: `NEXT_PUBLIC_API_URL=https://your-backend.onrender.com/v1`

### Option B: Netlify

**Free Tier:** 100 GB bandwidth, 300 build minutes/month

```bash
cd dashboard
npx netlify-cli deploy --prod
```

Uses `netlify.toml` for configuration (provided in this repo).

### Option C: Cloudflare Pages

**Free Tier:** Unlimited bandwidth, 500 builds/month

```bash
cd dashboard
npx wrangler pages deploy .next
```

**Note:** Requires Next.js to be configured for static export or use `@cloudflare/next-on-pages`.

---

## CI/CD Pipeline

### GitHub Actions (Already Configured)

**Free Tier:** 2,000 minutes/month for public repos, 500 min for private

The existing `.github/workflows/ci.yml` handles:
- Go build and test
- Linting with golangci-lint
- Docker image build

### Adding Auto-Deploy

Add deployment steps to CI by adding the deploy workflow (`.github/workflows/deploy.yml` in this repo):

```yaml
# Triggers on push to main, deploys to Render via deploy hook
```

---

## Monitoring and Observability

### Grafana Cloud (Recommended)

**Free Tier:** 10,000 series metrics, 50GB logs, 50GB traces

1. Sign up at [grafana.com/products/cloud](https://grafana.com/products/cloud/)
2. Get your Prometheus remote write credentials
3. Configure OTEL exporter:

```bash
OTEL_EXPORTER_ENDPOINT=https://otlp-gateway-prod-us-east-0.grafana.net/otlp
OTEL_EXPORTER_AUTH=<instance-id>:<api-key>
```

### Better Stack (formerly Logtail)

**Free Tier:** 1 GB logs/month, uptime monitoring

1. Sign up at [betterstack.com](https://betterstack.com)
2. Create a source for your logs
3. Add uptime monitors for your endpoints

### Sentry (Error Tracking)

**Free Tier:** 5,000 errors/month, performance monitoring

```bash
SENTRY_DSN=https://xxx@yyy.ingest.sentry.io/zzz
```

---

## Custom Domain Options

### Free Subdomain (Included with Providers)

Each provider gives you a free subdomain:
- Render: `your-service.onrender.com`
- Vercel: `your-project.vercel.app`
- Railway: `your-project.up.railway.app`
- Fly.io: `your-app.fly.dev`

### Free Custom Domain Options

| Provider | Domain Type | Notes |
|----------|------------|-------|
| **Freenom alternatives** | `.tk`, `.ml`, `.ga` | Unreliable, not recommended for production |
| **DuckDNS** | `yourname.duckdns.org` | Free dynamic DNS |
| **afraid.org** | Various subdomains | Free DNS hosting |
| **is-a.dev** | `yourname.is-a.dev` | Free for developers (GitHub verification) |
| **js.org** | `yourname.js.org` | Free for JavaScript projects |

### Recommended Approach

Use the free subdomains from your hosting providers. They include TLS and are perfectly fine for development/MVP:
- API: `payos-api.onrender.com`
- Dashboard: `payos.vercel.app`

---

## Environment Variables Reference

### Backend (.env for free deployment)

```bash
# Application
APP_ENV=production
APP_PORT=8080
APP_LOG_LEVEL=info

# Database (Neon)
DB_HOST=ep-xxx-yyy-123456.us-east-2.aws.neon.tech
DB_PORT=5432
DB_USER=payos_owner
DB_PASSWORD=your-neon-password
DB_NAME=payos
DB_SSL_MODE=require
DB_MAX_OPEN_CONNS=5
DB_MAX_IDLE_CONNS=2

# Redis (Upstash)
REDIS_HOST=your-id.upstash.io
REDIS_PORT=6379
REDIS_PASSWORD=your-upstash-password
REDIS_TLS=true
REDIS_DB=0

# Payment Providers (use test keys)
STRIPE_API_KEY=sk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# Observability (Grafana Cloud)
OTEL_EXPORTER_ENDPOINT=https://otlp-gateway-prod-us-east-0.grafana.net/otlp
SENTRY_DSN=https://xxx@yyy.ingest.sentry.io/zzz

# Security
JWT_SECRET=generate-a-strong-random-string-here
ENCRYPTION_KEY=generate-a-32-byte-hex-string-here
```

### Frontend (Vercel Environment Variables)

```bash
NEXT_PUBLIC_API_URL=https://payos-api.onrender.com/v1
```

### Connection Pool Sizing for Free Tier

Free-tier databases have connection limits. Use conservative pool settings:

```bash
# Neon free tier: max 100 connections (shared)
DB_MAX_OPEN_CONNS=5
DB_MAX_IDLE_CONNS=2

# Upstash: connection limits vary
# Use REST API mode if available for lowest connection count
```

---

## Provider Comparison Table

### Backend Hosting

| Provider | RAM | CPU | Sleep? | Cold Start | Deploy Method | Verdict |
|----------|-----|-----|--------|------------|---------------|---------|
| Render | 512MB | Shared | Yes (15min) | ~30s | Git push | Best free DX |
| Railway | 512MB | Shared | No | N/A | Git push / CLI | Best if you need always-on |
| Fly.io | 256MB | Shared | No | N/A | CLI | Best multi-region |
| Koyeb | 256MB | 0.1 vCPU | Yes | ~5s | Docker / Git | Simplest setup |
| Cloud Run | 256MB+ | 0.08-1 | Yes (0 req) | 2-5s | Docker | Most scalable free tier |

### Database

| Provider | Storage | Connections | Sleep? | Branching | Verdict |
|----------|---------|-------------|--------|-----------|---------|
| Neon | 0.5 GB | 100 (shared) | Yes (5min) | Yes | Best serverless PG |
| Supabase | 500 MB | 60 | Yes (7 days) | No | Best if you want auth too |
| CockroachDB | 10 GB | Unlimited | No | No | Most storage |
| Railway | 1 GB | Unlimited | No | No | Simplest but costs credits |

### Redis/Cache

| Provider | Storage | Daily Limit | Connections | Verdict |
|----------|---------|-------------|-------------|---------|
| Upstash | 256 MB | 10K cmds | Unlimited (REST) | Best serverless |
| Redis Cloud | 30 MB | None | 30 | Best traditional Redis |
| Momento | N/A | 5GB transfer | N/A | Best if you use their SDK |

---

## Scaling Beyond Free Tier

When your project grows beyond free tier limits, here is the upgrade path:

### Phase 1: MVP (Free - current guide)
- All services on free tiers
- Acceptable cold starts and sleep cycles
- Good for development and demos

### Phase 2: Early Traction ($0-20/month)
- Upgrade Render to Starter ($7/month) - no sleep, more RAM
- Keep Neon free tier (0.5GB is plenty for early stage)
- Upgrade Upstash to Pay-as-you-go (~$0-5/month)
- Total: ~$7-12/month

### Phase 3: Growing ($50-100/month)
- Render Pro or Railway Pro ($20/month)
- Neon Pro or managed Postgres ($19/month)
- Dedicated Redis ($10-30/month)
- Total: ~$50-70/month

### Phase 4: Scale (Use the existing Terraform)
- Migrate to AWS/GCP using `deploy/terraform/main.tf`
- RDS PostgreSQL, ElastiCache Redis, ECS/EKS
- Full infrastructure-as-code

---

## Troubleshooting

### Common Issues

**1. Database connection timeout on free tier**

Neon suspends after 5 minutes. Your app needs to handle reconnection:
```go
// Already handled in PAYOS - the database package retries on connection errors
DB_MAX_OPEN_CONNS=5  // Keep low to avoid exhausting free tier limits
```

**2. Service sleeping on Render**

Set up a health check ping:
- Use [cron-job.org](https://cron-job.org) (free)
- Ping `https://your-app.onrender.com/health` every 14 minutes
- Or use GitHub Actions scheduled workflow (see deploy workflow)

**3. Upstash daily command limit reached**

Symptoms: Redis commands return errors after 10K commands/day.

Solutions:
- Increase cache TTLs
- Disable non-essential Redis usage (e.g., skip idempotency for reads)
- Use in-memory cache as L1, Redis as L2

**4. Cold start latency**

The Go binary starts in ~1-2 seconds, but connection setup adds time:
- Pre-warm database connections on startup
- Use connection pooling (PgBouncer on Neon is automatic)
- Accept 3-5s cold starts on free tier

**5. CORS issues between Vercel frontend and Render backend**

Ensure your API sets proper CORS headers:
```
Access-Control-Allow-Origin: https://your-project.vercel.app
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

**6. Build fails - Go module download**

Render sometimes has slow Go module downloads. Add to build:
```bash
GOFLAGS=-mod=readonly go build -o bin/payos-api ./cmd/api/
```

### Getting Help

- Render: [community.render.com](https://community.render.com)
- Neon: [community.neon.tech](https://community.neon.tech)
- Upstash: [docs.upstash.com](https://docs.upstash.com)
- Vercel: [vercel.com/docs](https://vercel.com/docs)

---

## Files Reference

This repository includes ready-to-use configuration files:

| File | Purpose |
|------|---------|
| `render.yaml` | Render.com blueprint (auto-configures services) |
| `fly.toml` | Fly.io configuration |
| `railway.json` | Railway.app configuration |
| `dashboard/vercel.json` | Vercel deployment settings |
| `dashboard/netlify.toml` | Netlify deployment settings |
| `.env.free-tier` | Environment template for free deployment |
| `.github/workflows/deploy.yml` | Auto-deploy on push to main |
| `docker-compose.yml` | Local development (unchanged) |
| `docker-compose.dev.yml` | Lightweight local dev (no Docker build) |
