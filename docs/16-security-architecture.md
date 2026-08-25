# Parts XX & XXI: Security Architecture

## 1. Formal Threat Model

### 1.1 Trust Boundaries

```
┌─────────────────────────────────────────────────────────────────────────┐
│ EXTERNAL (Untrusted)                                                     │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │   Merchant   │  │  End User    │  │  Attacker    │                  │
│  │   App/SDK    │  │  Browser     │  │              │                  │
│  └──────┬───────┘  └──────┬───────┘  └──────────────┘                  │
│         │                  │                                             │
└─────────┼──────────────────┼─────────────────────────────────────────────┘
          │ TB1              │ TB2
          ▼                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ DMZ (Semi-Trusted)                                                       │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────┐           │
│  │  Cloudflare WAF → API Gateway → Auth Service             │           │
│  └──────────────────────────────┬───────────────────────────┘           │
│                                  │                                       │
└──────────────────────────────────┼───────────────────────────────────────┘
                                   │ TB3
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ APPLICATION LAYER (Trusted)                                              │
│                                                                          │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐         │
│  │Payment  │ │Routing  │ │Risk     │ │Webhook  │ │Ledger   │         │
│  │Service  │ │Service  │ │Service  │ │Service  │ │Service  │         │
│  └────┬────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘         │
│       │                                                                  │
└───────┼──────────────────────────────────────────────────────────────────┘
        │ TB4
        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ DATA LAYER (Restricted)                                                  │
│                                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐       │
│  │PostgreSQL│  │  Redis   │  │  Kafka   │  │ Secrets Manager  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘       │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
        │ TB5
        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ EXTERNAL PROVIDERS (Semi-Trusted)                                        │
│                                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │Razorpay  │  │Cashfree  │  │  PayU    │  │  Stripe  │              │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘              │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Data Flow Diagram

```
┌────────────┐    API Key + Payment Data     ┌─────────────┐
│  Merchant  │ ──────────────────────────────►│ API Gateway │
│   Server   │◄────────────────────────────── │             │
└────────────┘    Payment Response            └──────┬──────┘
                                                      │
                                                      ▼
                                              ┌──────────────┐
                                              │Auth Service  │
                                              │(Key Verify)  │
                                              └──────┬───────┘
                                                      │ Merchant Context
                                                      ▼
┌────────────┐    Provider Credentials        ┌──────────────┐
│  Provider  │◄──────────────────────────────│Payment Engine│
│   API      │ ──────────────────────────────►│              │
└────────────┘    Transaction Response        └──────┬───────┘
                                                      │ Events
                                                      ▼
                                              ┌──────────────┐
                                              │  Kafka Bus   │
                                              │  (Events)    │
                                              └──────────────┘

Data Classification:
- RED: Card numbers, CVV, provider credentials (never stored in PAYOS)
- ORANGE: API keys, webhook secrets, bank account details (encrypted at rest)
- YELLOW: Payment amounts, merchant IDs, transaction details (access controlled)
- GREEN: Aggregate metrics, public documentation (minimal protection)
```

---

## 2. Threat Register

### 2.1 Account Takeover

| Attribute | Detail |
|-----------|--------|
| **Threat** | Attacker gains access to merchant's PAYOS dashboard or API keys |
| **Attack Vector** | Credential stuffing, phishing, session hijacking, insider threat |
| **Impact** | Critical - Can initiate refunds, view transaction data, modify routing |
| **Likelihood** | High |
| **Risk Score** | Critical |
| **Mitigating Controls** | |
| - Authentication | Mandatory MFA for dashboard access (TOTP or WebAuthn) |
| - API Keys | Separate live/test keys, IP allowlisting, key rotation reminders |
| - Session Management | Short session TTL (1h), re-auth for sensitive operations |
| - Monitoring | Anomaly detection on login patterns, geographic impossibility alerts |
| - Lockout | Account locked after 5 failed attempts (30-minute cooldown) |
| - Notification | Email/SMS on new login, key creation, settings changes |

### 2.2 API Key Theft

| Attribute | Detail |
|-----------|--------|
| **Threat** | API keys extracted from merchant code, logs, or compromised systems |
| **Attack Vector** | Hardcoded in client-side code, leaked in logs, Git history exposure |
| **Impact** | High - Unauthorized payment operations |
| **Likelihood** | High |
| **Mitigating Controls** | |
| - Key Design | Prefix-based identification (pk_live_, sk_live_) for secret scanning |
| - Scope Limits | Keys scoped to specific operations, merchants, IP ranges |
| - Rate Limiting | Per-key rate limits prevent mass exploitation |
| - Rotation | API to rotate keys without downtime (old key grace period) |
| - Detection | GitHub secret scanning integration, anomaly detection on usage patterns |
| - Expiration | Optional key expiration dates |
| - Restricted Keys | Separate publishable (read-only) and secret (write) keys |

### 2.3 Webhook Forgery

| Attribute | Detail |
|-----------|--------|
| **Threat** | Attacker sends fake webhook events to PAYOS or merchant endpoints |
| **Attack Vector** | Replay attacks, signature bypass, endpoint discovery |
| **Impact** | High - False payment confirmations, state manipulation |
| **Likelihood** | Medium |
| **Mitigating Controls** | |
| - Inbound (from providers) | HMAC signature verification per provider |
| - Outbound (to merchants) | HMAC-SHA256 signatures with timestamp |
| - Timestamp | Reject webhooks with timestamps > 5 minutes from current time |
| - Replay Protection | Event ID deduplication prevents replay |
| - IP Verification | Verify inbound webhooks come from provider IP ranges |
| - Secret Rotation | Webhook secrets rotatable without downtime |

### 2.4 Payment Manipulation

| Attribute | Detail |
|-----------|--------|
| **Threat** | Attacker modifies payment amounts, currencies, or recipients |
| **Attack Vector** | Man-in-the-middle (unlikely with TLS), parameter tampering, race conditions |
| **Impact** | Critical - Direct financial loss |
| **Likelihood** | Low (with proper controls) |
| **Mitigating Controls** | |
| - TLS | All communication over TLS 1.3, certificate pinning for provider APIs |
| - Input Validation | Strict schema validation, amount range checks, currency verification |
| - Idempotency | Prevents double-charge through replay |
| - State Machine | Prevents illegal transitions (e.g., capture > authorized amount) |
| - Reconciliation | Daily automated reconciliation detects discrepancies |
| - Audit Trail | All changes logged with before/after state |

### 2.5 Refund Fraud

| Attribute | Detail |
|-----------|--------|
| **Threat** | Unauthorized refunds initiated through compromised access or insider |
| **Attack Vector** | Compromised API key, malicious employee, social engineering |
| **Impact** | High - Direct financial loss |
| **Likelihood** | Medium |
| **Mitigating Controls** | |
| - Amount Limits | Refund cannot exceed original payment amount |
| - Approval Workflow | Refunds above threshold require manual approval |
| - Velocity Checks | Alert on unusual refund patterns (high volume, high value) |
| - Separation of Duties | Person initiating refund differs from person approving |
| - Cooling Period | Optional delay between refund request and execution |
| - Audit | Complete refund audit trail with initiator, approver, reason |

### 2.6 Merchant Fraud

| Attribute | Detail |
|-----------|--------|
| **Threat** | Merchant uses platform to process fraudulent transactions |
| **Attack Vector** | Fake transactions for money laundering, card testing, collusion |
| **Impact** | High - Regulatory risk, financial loss, reputational damage |
| **Likelihood** | Medium |
| **Mitigating Controls** | |
| - KYC | Merchant identity verification during onboarding |
| - Volume Limits | Progressive limits based on merchant history |
| - Pattern Detection | ML-based detection of suspicious transaction patterns |
| - Chargeback Monitoring | Alert on high chargeback rates (>1%) |
| - Reserve | Hold reserve for high-risk merchants |
| - Termination | Automated suspension on policy violation |

### 2.7 Privilege Escalation

| Attribute | Detail |
|-----------|--------|
| **Threat** | User gains access to resources or operations beyond their role |
| **Attack Vector** | IDOR vulnerabilities, role manipulation, JWT tampering |
| **Impact** | High - Cross-merchant data access, unauthorized operations |
| **Likelihood** | Medium |
| **Mitigating Controls** | |
| - RBAC | Role-based access control with least privilege |
| - Tenant Isolation | All queries scoped by organization_id (RLS) |
| - IDOR Prevention | UUID-based resource IDs, ownership verification on every request |
| - JWT Validation | Short-lived tokens, audience/issuer verification, no sensitive claims |
| - API Gateway | Request authorization enforced before reaching services |

### 2.8 Insider Threat

| Attribute | Detail |
|-----------|--------|
| **Threat** | PAYOS employee abuses access to steal data or funds |
| **Attack Vector** | Database access, admin panel abuse, credential theft |
| **Impact** | Critical - Full system compromise potential |
| **Likelihood** | Low |
| **Mitigating Controls** | |
| - Principle of Least Privilege | Minimal access granted per role |
| - Just-In-Time Access | Production access requires approval and is time-limited |
| - Audit Logging | All admin actions logged and monitored |
| - Database Access | No direct database access; all through audited tools |
| - Separation of Duties | No single person can create payments AND approve settlements |
| - Background Checks | For employees with financial system access |
| - Code Review | All changes require peer review before deployment |

### 2.9 Database Compromise

| Attribute | Detail |
|-----------|--------|
| **Threat** | Attacker gains access to PostgreSQL database |
| **Attack Vector** | SQL injection, credential theft, network penetration |
| **Impact** | Critical - Full data exposure |
| **Likelihood** | Low (with proper controls) |
| **Mitigating Controls** | |
| - Encryption at Rest | AES-256 encryption for all database volumes |
| - Encryption in Transit | TLS for all database connections |
| - Field-Level Encryption | Sensitive fields (credentials, bank details) encrypted with KMS |
| - SQL Injection Prevention | Parameterized queries only, no string concatenation |
| - Network Isolation | Database in private subnet, security group restricted |
| - Access Control | Database credentials rotated, IAM authentication |
| - Backups | Encrypted backups, tested restore procedures |

### 2.10 Cloud Account Compromise

| Attribute | Detail |
|-----------|--------|
| **Threat** | Attacker gains access to AWS account |
| **Attack Vector** | Credential theft, social engineering, supply chain |
| **Impact** | Critical - Full infrastructure control |
| **Likelihood** | Low |
| **Mitigating Controls** | |
| - MFA | Mandatory for all AWS console access |
| - IAM Policies | Least privilege, deny-by-default |
| - Service Control Policies | Organization-level guardrails |
| - CloudTrail | All API calls logged and monitored |
| - GuardDuty | Automated threat detection |
| - Config | Compliance rules for security baseline |
| - Root Account | MFA-protected, no access keys, emergency use only |

### 2.11 Supply-Chain Attack

| Attribute | Detail |
|-----------|--------|
| **Threat** | Compromised dependency introduces malicious code |
| **Attack Vector** | Malicious package update, typosquatting, compromised maintainer |
| **Impact** | High - Code execution in payment processing pipeline |
| **Likelihood** | Medium (increasing trend) |
| **Mitigating Controls** | |
| - Dependency Pinning | All dependencies pinned to exact versions |
| - Lock Files | go.sum, package-lock.json verified in CI |
| - Vulnerability Scanning | Automated scanning (Snyk, Dependabot) on every build |
| - Minimal Dependencies | Prefer standard library, minimize external packages |
| - SBOM | Software Bill of Materials generated and tracked |
| - Review | Major dependency updates reviewed by security team |
| - Container Scanning | Trivy scans on all container images |

### 2.12 DDoS Attack

| Attribute | Detail |
|-----------|--------|
| **Threat** | Volumetric or application-layer attack overwhelms payment processing |
| **Attack Vector** | L3/L4 flood, L7 application abuse, slow-read attacks |
| **Impact** | High - Service unavailability for all merchants |
| **Likelihood** | High |
| **Mitigating Controls** | |
| - Cloudflare | L3/L4/L7 DDoS protection at edge |
| - WAF | Rate limiting, bot detection, challenge pages |
| - Rate Limiting | Per-API-key, per-IP, per-merchant limits |
| - Auto-Scaling | Application scales horizontally under load |
| - Circuit Breakers | Shed load gracefully under extreme pressure |
| - Geo-Blocking | Block traffic from unexpected geographies |
| - Monitoring | Real-time traffic anomaly detection |

### 2.13 Credential Stuffing

| Attribute | Detail |
|-----------|--------|
| **Threat** | Automated login attempts using stolen credential databases |
| **Attack Vector** | Botnets testing username/password combinations |
| **Impact** | Medium - Account takeover for reused passwords |
| **Likelihood** | High |
| **Mitigating Controls** | |
| - Rate Limiting | Aggressive rate limits on login endpoint |
| - CAPTCHA | Challenge after 3 failed attempts |
| - Password Policy | Minimum complexity, breach database check (HaveIBeenPwned) |
| - MFA | Mandatory MFA prevents access even with valid password |
| - IP Reputation | Block known malicious IPs |
| - Monitoring | Alert on bulk login failures |

### 2.14 Data Leakage

| Attribute | Detail |
|-----------|--------|
| **Threat** | Sensitive data exposed through logs, error messages, or APIs |
| **Attack Vector** | Verbose error responses, log injection, excessive API responses |
| **Impact** | High - PII/financial data exposure |
| **Likelihood** | Medium |
| **Mitigating Controls** | |
| - Log Sanitization | Automatic PII redaction in all log outputs |
| - Error Messages | Generic errors to clients, detailed errors internal only |
| - API Response | Only return fields merchant needs, never internal IDs |
| - Data Classification | All fields classified, handling rules per classification |
| - DLP | Data loss prevention rules on egress |
| - Encryption | All PII encrypted at rest and in transit |

---

## 3. Attack Tree: Payment Manipulation

```
Goal: Manipulate payment to steal funds
│
├── 1. Modify payment amount
│   ├── 1.1 Man-in-the-middle
│   │   └── Mitigated: TLS 1.3, certificate pinning
│   ├── 1.2 Parameter tampering
│   │   └── Mitigated: Server-side validation, signed requests
│   └── 1.3 Race condition on amount
│       └── Mitigated: Serializable transactions, state machine
│
├── 2. Initiate unauthorized refund
│   ├── 2.1 Stolen API key
│   │   └── Mitigated: Key rotation, IP allowlist, anomaly detection
│   ├── 2.2 Compromised dashboard
│   │   └── Mitigated: MFA, session management, approval workflow
│   └── 2.3 Insider abuse
│       └── Mitigated: Separation of duties, dual approval, audit
│
├── 3. Redirect settlement funds
│   ├── 3.1 Modify bank details
│   │   └── Mitigated: Verification process, cooling period, notification
│   └── 3.2 Create fake merchant
│       └── Mitigated: KYC verification, progressive limits
│
└── 4. Exploit state machine
    ├── 4.1 Double capture
    │   └── Mitigated: State machine, distributed lock, idempotency
    ├── 4.2 Capture > authorized amount
    │   └── Mitigated: Amount validation, provider verification
    └── 4.3 Forge webhook to mark payment succeeded
        └── Mitigated: Signature verification, state reconciliation
```

---

## 4. Card Data Strategy

### 4.1 PCI Scope Minimization

PAYOS does NOT process, store, or transmit raw card data (PAN, CVV, expiry). This minimizes PCI DSS scope significantly.

**Strategy: Provider-Hosted Payment Fields**

```
┌─────────────────────────────────────────────────────────┐
│ Merchant's Checkout Page                                 │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │ Customer Name: [John Doe                      ] │    │
│  │ Email:         [john@example.com              ] │    │
│  └─────────────────────────────────────────────────┘    │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │ ╔══════════════════════════════════════════════╗ │    │
│  │ ║  Card Number: [4242 4242 4242 4242]         ║ │    │
│  │ ║  Expiry:      [12/25]    CVV: [***]         ║ │    │
│  │ ║                                              ║ │    │
│  │ ║  (Hosted iframe from provider - NOT PAYOS)  ║ │    │
│  │ ╚══════════════════════════════════════════════╝ │    │
│  └─────────────────────────────────────────────────┘    │
│                                                          │
│  [Pay INR 1,000]                                        │
│                                                          │
└─────────────────────────────────────────────────────────┘

Card data flows: Customer browser → Provider iframe → Provider servers
PAYOS receives: Provider token/reference (NOT card data)
```

### 4.2 Tokenization Architecture

```
1. Customer enters card in provider-hosted field
2. Provider tokenizes card, returns token to PAYOS
3. PAYOS stores only:
   - Provider token reference (opaque string)
   - Card fingerprint (for deduplication)
   - Last 4 digits (for display)
   - Card brand (Visa, Mastercard, etc.)
   - Expiry month/year (for proactive notifications)
4. PAYOS never sees: Full PAN, CVV, magnetic stripe data
```

### 4.3 PCI DSS Scope Assessment

| PCI Requirement | PAYOS Applicability | Notes |
|-----------------|--------------------|----|
| Req 1: Network Security | Applicable (reduced) | VPC, security groups, no CDE |
| Req 2: Secure Configurations | Applicable | Standard hardening |
| Req 3: Protect Stored Data | Minimal | No card data stored |
| Req 4: Encrypt Transmission | Applicable | TLS everywhere |
| Req 5: Anti-Malware | Applicable | Container scanning |
| Req 6: Secure Development | Applicable | SDLC, code review |
| Req 7: Access Control | Applicable | RBAC, least privilege |
| Req 8: Authentication | Applicable | MFA, key management |
| Req 9: Physical Security | AWS responsibility | Managed infrastructure |
| Req 10: Logging & Monitoring | Applicable | Comprehensive audit |
| Req 11: Security Testing | Applicable | Pen testing, scanning |
| Req 12: Security Policy | Applicable | Policies, procedures |

**PCI DSS SAQ Eligibility:** SAQ A (card-not-present, all card processing outsourced to PCI-compliant providers)

**Note:** Formal PCI DSS assessment and compliance determination requires a Qualified Security Assessor (QSA). The above represents the intended approach; legal and compliance counsel should validate.

### 4.4 SOC 2 Readiness Approach

PAYOS SOC 2 Type II readiness focuses on the Trust Service Criteria:

| Criteria | Approach |
|----------|----------|
| Security | Access controls, encryption, network security, vulnerability management |
| Availability | SLOs, redundancy, DR, incident management |
| Processing Integrity | State machine, reconciliation, financial controls |
| Confidentiality | Data classification, encryption, access controls, DLP |
| Privacy | DPDP compliance, consent management, data minimization |

**Readiness Timeline:**
- Months 1-3: Gap assessment, policy development
- Months 4-6: Control implementation, evidence collection
- Months 7-9: Internal audit, remediation
- Months 10-12: External audit (Type I)
- Months 13-18: Observation period for Type II

### 4.5 ISO 27001 Readiness Approach

| Phase | Activities | Timeline |
|-------|------------|----------|
| Gap Analysis | Compare current state to ISO 27001:2022 requirements | Month 1-2 |
| ISMS Establishment | Define scope, policy, risk assessment methodology | Month 2-3 |
| Risk Assessment | Identify, analyze, evaluate information security risks | Month 3-4 |
| Control Implementation | Implement Annex A controls relevant to payment processing | Month 4-8 |
| Internal Audit | Verify ISMS effectiveness | Month 9 |
| Management Review | Leadership review of ISMS performance | Month 10 |
| Certification Audit | Stage 1 (documentation) and Stage 2 (implementation) | Month 11-12 |

---

## 5. Security Architecture Controls

### 5.1 Authentication and Authorization

```go
// API Key Authentication
func authenticateAPIKey(key string) (*AuthContext, error) {
    // Extract prefix for mode determination
    prefix := key[:8] // pk_live_, sk_live_, pk_test_, sk_test_
    
    // Hash the key for lookup
    keyHash := sha256Hex(key)
    
    // Lookup in database (cached in Redis)
    apiKey, err := keyStore.GetByHash(keyHash)
    if err != nil || apiKey == nil {
        return nil, ErrInvalidAPIKey
    }
    
    // Verify key is active
    if apiKey.Status != "active" {
        return nil, ErrKeyRevoked
    }
    
    // Check expiration
    if apiKey.ExpiresAt != nil && time.Now().After(*apiKey.ExpiresAt) {
        return nil, ErrKeyExpired
    }
    
    // Check IP allowlist
    if len(apiKey.AllowedIPs) > 0 && !containsIP(apiKey.AllowedIPs, requestIP) {
        return nil, ErrIPNotAllowed
    }
    
    // Build auth context
    return &AuthContext{
        OrganizationID: apiKey.OrganizationID,
        MerchantID:     apiKey.MerchantID,
        Mode:           apiKey.Mode,
        Permissions:    apiKey.Permissions,
        RateLimit:      apiKey.RateLimit,
    }, nil
}
```

### 5.2 Encryption Strategy

| Data | At Rest | In Transit | Key Management |
|------|---------|------------|----------------|
| Database volumes | AES-256 (AWS EBS encryption) | TLS 1.2+ (RDS) | AWS-managed |
| Provider credentials | AES-256-GCM (field-level) | TLS 1.3 | AWS KMS CMK |
| Webhook secrets | AES-256-GCM (field-level) | TLS 1.3 | AWS KMS CMK |
| Bank account details | AES-256-GCM (field-level) | TLS 1.3 | AWS KMS CMK |
| API key hashes | SHA-256 (one-way) | TLS 1.3 | N/A |
| Backups | AES-256 (S3 SSE-KMS) | TLS 1.3 | AWS KMS CMK |
| Kafka messages | AES-256 (MSK encryption) | TLS 1.2+ | AWS-managed |
| Redis data | AES-256 (ElastiCache) | TLS 1.2+ | AWS-managed |

### 5.3 Network Security

```
Internet → Cloudflare (DDoS, WAF) → ALB (TLS termination) → Application
                                                                    │
                                            ┌───────────────────────┤
                                            │ Private Subnet        │
                                            │                       │
                                            ▼                       ▼
                                      PostgreSQL              Provider APIs
                                      (port 5432)             (outbound only)
                                      Redis (6379)
                                      Kafka (9092)
```

- No direct internet access for application or data layer
- NAT Gateway for outbound connections (provider APIs)
- VPC Flow Logs for all network traffic
- Security groups: explicit allow, implicit deny
- NACLs: additional subnet-level filtering

### 5.4 Secret Management

```go
// AWS Secrets Manager integration
type SecretManager struct {
    client *secretsmanager.Client
    cache  map[string]*CachedSecret
}

func (sm *SecretManager) GetProviderCredentials(providerAccountID string) (*ProviderCredentials, error) {
    secretID := fmt.Sprintf("payos/provider/%s/credentials", providerAccountID)
    
    // Check cache (short TTL: 5 minutes)
    if cached, ok := sm.cache[secretID]; ok && !cached.Expired() {
        return cached.Value.(*ProviderCredentials), nil
    }
    
    // Fetch from Secrets Manager
    result, err := sm.client.GetSecretValue(ctx, &secretsmanager.GetSecretValueInput{
        SecretId: aws.String(secretID),
    })
    if err != nil {
        return nil, err
    }
    
    var creds ProviderCredentials
    json.Unmarshal([]byte(*result.SecretString), &creds)
    
    sm.cache[secretID] = &CachedSecret{
        Value:     &creds,
        ExpiresAt: time.Now().Add(5 * time.Minute),
    }
    
    return &creds, nil
}
```

### 5.5 Input Validation

```go
// Strict validation for all financial inputs
type CreatePaymentIntentRequest struct {
    Amount              int64    `json:"amount" validate:"required,gt=0,lte=100000000"` // Max 10 lakh INR
    Currency            string   `json:"currency" validate:"required,len=3,oneof=INR USD EUR GBP"`
    PaymentMethodTypes  []string `json:"payment_method_types" validate:"required,min=1,dive,oneof=card upi netbanking wallet"`
    Description         string   `json:"description" validate:"max=500"`
    StatementDescriptor string   `json:"statement_descriptor" validate:"max=22,ascii"`
    Metadata            map[string]string `json:"metadata" validate:"max=50"` // Max 50 keys
    IdempotencyKey      string   `json:"idempotency_key" validate:"required,max=255,alphanumunicode"`
}

// Custom validators
func validateAmount(amount int64, currency string) error {
    minAmounts := map[string]int64{
        "INR": 100,    // Min INR 1.00
        "USD": 50,     // Min $0.50
    }
    
    if min, ok := minAmounts[currency]; ok && amount < min {
        return fmt.Errorf("amount below minimum for %s: %d < %d", currency, amount, min)
    }
    return nil
}
```

### 5.6 Security Headers

```go
func securityHeaders(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.Header().Set("X-Content-Type-Options", "nosniff")
        w.Header().Set("X-Frame-Options", "DENY")
        w.Header().Set("X-XSS-Protection", "0") // Disabled, use CSP instead
        w.Header().Set("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        w.Header().Set("Content-Security-Policy", "default-src 'none'")
        w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")
        w.Header().Set("Pragma", "no-cache")
        next.ServeHTTP(w, r)
    })
}
```

---

## 6. Security Testing Program

### 6.1 Automated Security Testing

| Test Type | Tool | Frequency | Scope |
|-----------|------|-----------|-------|
| SAST | gosec, semgrep | Every commit | All Go code |
| Dependency Scanning | Snyk, Dependabot | Daily | All dependencies |
| Container Scanning | Trivy | Every build | All Docker images |
| DAST | OWASP ZAP | Weekly | All API endpoints |
| Infrastructure Scanning | AWS Config, ScoutSuite | Daily | All AWS resources |
| Secret Scanning | GitLeaks, GitHub scanning | Every commit | All repositories |

### 6.2 Penetration Testing

- **Frequency:** Annual (minimum), or after significant architectural changes
- **Scope:** Full application, API, infrastructure, social engineering
- **Provider:** Independent third-party security firm
- **Findings:** Tracked to resolution with SLA (Critical: 24h, High: 7d, Medium: 30d, Low: 90d)

### 6.3 Bug Bounty Program (Future)

- Responsible disclosure policy published
- Scope: PAYOS APIs, dashboard, SDK vulnerabilities
- Rewards: Based on severity and impact
- Exclusions: DoS, social engineering, physical access

---

## 7. Incident Response

### 7.1 Security Incident Classification

| Severity | Examples | Response Time | Escalation |
|----------|----------|--------------|------------|
| P1 - Critical | Data breach, system compromise, active exploitation | 15 minutes | CEO, CTO, Legal |
| P2 - High | Unauthorized access, credential leak, vulnerability exploitation | 1 hour | CTO, Security Lead |
| P3 - Medium | Failed attack attempt, policy violation, suspicious activity | 4 hours | Security Team |
| P4 - Low | Informational, false positive, minor policy deviation | 24 hours | Security Team |

### 7.2 Incident Response Process

1. **Detection:** Automated alerts, manual reports, third-party notification
2. **Triage:** Classify severity, identify scope, assign incident commander
3. **Containment:** Isolate affected systems, revoke compromised credentials
4. **Eradication:** Remove threat, patch vulnerability, update controls
5. **Recovery:** Restore services, verify integrity, monitor for recurrence
6. **Post-Incident:** Root cause analysis, lessons learned, control improvements
7. **Notification:** Affected parties notified per regulatory requirements and contractual obligations
