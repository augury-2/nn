# PAYOS - Autonomous Payments Engine

## Part V: Core Differentiator Design

---

## 1. The Optimization Problem

### Objective

For every payment transaction, select the optimal provider (and configuration) to maximize the probability of successful payment completion while minimizing cost and latency, subject to merchant constraints and regulatory requirements.

### Decision Variables

For each transaction, the routing engine must determine:
- **Which provider** to attempt first
- **Which provider(s)** to use as fallback(s) and in what order
- **Whether to retry** a failed attempt and with what timing
- **Whether to route to alternate payment method** if primary fails
- **What authentication level** to request (3DS challenge vs. frictionless vs. no 3DS)

### Input Feature Space

The optimization considers the following variables (grouped by category):

#### Transaction Attributes
| Variable | Type | Cardinality | Example Values |
|----------|------|-------------|----------------|
| Transaction amount | Continuous | Infinite | INR 100 to INR 10,00,000 |
| Currency | Categorical | ~180 | INR, USD, EUR, GBP |
| Payment method type | Categorical | ~15 | card, upi, netbanking, wallet, bnpl |
| Transaction type | Categorical | ~5 | one-time, recurring, pre-auth, capture |

#### Card/Instrument Attributes
| Variable | Type | Cardinality | Example Values |
|----------|------|-------------|----------------|
| Card network | Categorical | ~8 | Visa, Mastercard, Amex, RuPay, Maestro |
| Issuing bank | Categorical | ~500 | HDFC, ICICI, SBI, Chase, Barclays |
| BIN range | Categorical | ~100,000 | First 6-8 digits of card |
| Card type | Categorical | ~4 | credit, debit, prepaid, corporate |
| Card country of issue | Categorical | ~200 | IN, US, GB, SG |
| Tokenized vs. raw | Binary | 2 | network_token, vault_token, raw |

#### Customer Attributes
| Variable | Type | Cardinality | Example Values |
|----------|------|-------------|----------------|
| Customer location (country) | Categorical | ~200 | India, US, UK |
| Customer device type | Categorical | ~4 | mobile_android, mobile_ios, desktop, tablet |
| Customer history with merchant | Continuous | Infinite | first_purchase, 5_purchases, 100_purchases |
| Customer risk score | Continuous | 0-100 | 15, 45, 78 |
| Customer authentication history | Categorical | ~3 | never_authenticated, recently_authenticated, expired |

#### Merchant Attributes
| Variable | Type | Cardinality | Example Values |
|----------|------|-------------|----------------|
| Merchant category code (MCC) | Categorical | ~400 | 5411 (grocery), 7372 (software) |
| Merchant risk tier | Categorical | ~5 | very_low, low, medium, high, very_high |
| Merchant volume tier | Categorical | ~5 | starter, growth, scale, enterprise, strategic |
| Provider agreements | Set | Variable | [razorpay, cashfree, payu, stripe] |
| Merchant routing preferences | Structured | Variable | priority_list, constraints |

#### Provider State (Real-Time)
| Variable | Type | Update Frequency | Example Values |
|----------|------|-----------------|----------------|
| Provider availability | Binary | Every 10s | up, degraded, down |
| Current success rate (last 1h) | Continuous | Every 1 min | 94.2%, 87.5%, 99.1% |
| Current latency (p50, p95, p99) | Continuous | Every 1 min | 450ms, 1200ms, 3500ms |
| Current queue depth | Continuous | Every 30s | 0, 150, 2000 |
| Maintenance window active | Binary | On change | true, false |
| Rate limit remaining | Continuous | Per request | 450/500 |

#### Temporal Factors
| Variable | Type | Values | Rationale |
|----------|------|--------|-----------|
| Hour of day (local) | Cyclical | 0-23 | Bank processing windows, batch cycles |
| Day of week | Cyclical | 0-6 | Weekend bank closures, salary days |
| Day of month | Cyclical | 1-31 | Salary credit patterns, bill due dates |
| Month | Cyclical | 1-12 | Seasonal patterns, year-end effects |
| Time since last failure on provider | Continuous | 0-inf seconds | Provider recovery patterns |

#### Historical Provider Performance (Per Segment)
| Variable | Type | Granularity | Example |
|----------|------|-------------|---------|
| Historical success rate | Continuous | Per (provider, BIN, amount_bucket) | Razorpay + HDFC Visa + INR 1K-5K = 96.2% |
| Historical latency | Continuous | Per (provider, payment_method) | Cashfree + UPI = 320ms p50 |
| Historical fraud rate | Continuous | Per (provider, MCC, card_country) | PayU + gaming + international = 2.1% |
| Recovery rate on retry | Continuous | Per (provider, failure_reason) | Razorpay + soft_decline = 45% recovery |

---

## 2. The Optimization Function

### Initial Formulation

```
maximize: E[Revenue] = P(success) * amount - cost - risk_cost

where:
  P(success) = f(transaction_features, provider, provider_state, temporal)
  cost = provider_fee(provider, amount, payment_method)
  risk_cost = P(fraud) * amount * chargeback_cost_multiplier
```

### Refined Multi-Objective Function

The simple formulation above does not capture the full optimization. We refine to:

```
maximize: Utility(provider_i) = 
    w1 * P(auth_success | features, provider_i, state)
    - w2 * cost(provider_i, amount, method)
    - w3 * P(fraud | features, provider_i) * fraud_cost
    + w4 * speed_bonus(latency(provider_i))
    + w5 * retry_value(provider_i)

subject to:
    provider_i in merchant.authorized_providers
    provider_i.available = true
    provider_i.rate_limit_remaining > 0
    regulatory_constraint(transaction, provider_i) = satisfied
    merchant.volume_commitment(provider_i) = satisfiable
```

### Weight Determination

| Weight | Default | Merchant-Configurable | Range |
|--------|---------|----------------------|-------|
| w1 (success probability) | 0.70 | Yes | 0.5 - 0.9 |
| w2 (cost) | 0.15 | Yes | 0.05 - 0.3 |
| w3 (fraud risk) | 0.10 | Yes | 0.05 - 0.2 |
| w4 (speed) | 0.03 | Yes | 0.01 - 0.1 |
| w5 (retry value) | 0.02 | Yes | 0.01 - 0.05 |

Weights can be merchant-configured based on their priorities:
- **Conversion-maximizing**: w1=0.85, w2=0.05, w3=0.07, w4=0.02, w5=0.01
- **Cost-minimizing**: w1=0.50, w2=0.35, w3=0.10, w4=0.03, w5=0.02
- **Speed-optimizing**: w1=0.60, w2=0.10, w3=0.10, w4=0.15, w5=0.05
- **Risk-averse**: w1=0.55, w2=0.10, w3=0.30, w4=0.03, w5=0.02

### Further Refinement: Cascade Optimization

The routing decision is not a single choice but a **cascade strategy**:

```
Strategy = {
    primary: provider_1 (highest utility)
    fallback_1: provider_2 (if primary fails)
    fallback_2: provider_3 (if fallback_1 fails)
    retry_same: bool (retry same provider for transient failures)
    max_attempts: int (total attempts allowed)
    timeout_per_attempt: duration
}
```

The cascade optimizer considers:
- **Marginal value of additional attempt**: Is the probability of success on attempt N worth the latency?
- **Failure correlation**: If providers share an acquirer, failing on one predicts failure on the other
- **Customer experience**: More attempts = more time = customer may abandon
- **Cost accumulation**: Some providers charge for failed attempts

### Final Optimization Function (Production)

```
maximize: E[Cascade_Value] = 
    Sum over attempts k=1..K:
        P(all previous failed) * P(success_k) * amount 
        - cost_k 
        - P(all previous failed) * P(fraud_k) * fraud_cost
        - latency_penalty(cumulative_latency_k)
    
where:
    P(success_k) = model.predict(features, provider_k, state_k)
    P(all previous failed) = Product(1 - P(success_j)) for j < k
    cost_k = fee(provider_k, amount) + attempt_cost_k
    latency_penalty = lambda * max(0, cumulative_latency - threshold)
```

---

## 3. Methodology Comparison

### Approach 1: Static Rules

**Description**: IF-THEN-ELSE rules configured by merchant or PAYOS operations team.

```
Rule 1: IF payment_method = "UPI" THEN provider = "Cashfree"
Rule 2: IF card_network = "Visa" AND amount > 10000 THEN provider = "Razorpay"
Rule 3: IF card_country != "IN" THEN provider = "Stripe"
Rule 4: DEFAULT provider = "Razorpay"
```

**Advantages**:
- Transparent and explainable
- Zero latency overhead
- No data requirements (works from Day 1)
- Easy to implement and debug
- Merchants understand and trust rules
- Deterministic (same input = same output)

**Disadvantages**:
- Cannot capture complex interactions
- Does not adapt to real-time conditions
- Maintenance burden grows with rule count
- Suboptimal for cases not covered by rules
- Cannot explore new opportunities
- Requires human expertise to create/update

**Expected Performance**: Baseline (0% improvement over random within segments)

**When to Use**: Phase 1-2, or as constraints on top of ML recommendations.

---

### Approach 2: Weighted Routing (Statistical)

**Description**: Route based on historical success rates, weighted by recency and volume.

```
score(provider_i) = 
    recent_success_rate(provider_i, segment) * w_recent
    + overall_success_rate(provider_i, segment) * w_overall
    + cost_score(provider_i) * w_cost
    
Select: argmax(score) over available providers
```

**Advantages**:
- Simple to implement and understand
- Adapts to provider performance changes (with recency weighting)
- No ML infrastructure required
- Transparent scoring
- Works with moderate data (100+ transactions per segment)

**Disadvantages**:
- Cannot capture complex feature interactions
- Segment definition is manual (which features define a "segment"?)
- Cold start for new segments
- No exploration mechanism (always exploits current best)
- Cannot model non-linear relationships

**Expected Performance**: +1-2% authorization rate improvement over static rules

**When to Use**: Phase 2-3, as the first "intelligent" routing approach.

---

### Approach 3: Statistical Models (Logistic Regression, Bayesian)

**Description**: Train a logistic regression or Bayesian model to predict P(success | features, provider).

```
P(success | X, provider_i) = sigmoid(w^T * features(X, provider_i))

Select: argmax over providers of Utility(P_success, cost, fraud_risk)
```

**Advantages**:
- Captures linear feature interactions
- Well-understood model behavior
- Fast inference (<5ms)
- Interpretable coefficients
- Works with moderate data (10,000+ transactions)
- Bayesian variant provides confidence intervals

**Disadvantages**:
- Cannot capture non-linear relationships
- Feature engineering required (manual interaction terms)
- Limited expressiveness for complex patterns
- May underperform on rare segments

**Expected Performance**: +2-3% authorization rate improvement over static rules

**When to Use**: Phase 3, as a stepping stone to more complex models.

---

### Approach 4: Contextual Bandits

**Description**: Multi-armed bandit with context. Each provider is an "arm", transaction features are context. Balances exploration (trying less-used providers to learn) with exploitation (using known-best provider).

```
Algorithm: LinUCB or Thompson Sampling

For each provider_i:
    estimated_reward = model.predict(context) 
    uncertainty = model.uncertainty(context)
    score = estimated_reward + alpha * uncertainty  # UCB approach

Select: argmax(score) over available providers
```

**Advantages**:
- Naturally handles exploration vs. exploitation
- Adapts online (no batch retraining needed)
- Handles cold start for new providers (explores them)
- Principled uncertainty quantification
- Good theoretical guarantees on regret

**Disadvantages**:
- Linear contextual bandits (LinUCB) assume linear reward
- Thompson Sampling requires careful prior specification
- Exploration has real cost (some transactions routed suboptimally to learn)
- Can be slow to converge in high-dimensional feature spaces
- Requires careful handling of delayed feedback

**Expected Performance**: +3-4% authorization rate improvement over static rules

**When to Use**: Phase 4, alongside gradient boosting for hybrid approach.

---

### Approach 5: Gradient Boosting (XGBoost/LightGBM)

**Description**: Train gradient boosted decision trees to predict P(success | features, provider). Separate model per major segment or single model with provider as feature.

```
P(success | X, provider_i) = GBM.predict(features(X) + provider_features(provider_i))

Select: argmax over providers of Utility(P_success, cost, fraud_risk)
```

**Advantages**:
- Captures non-linear relationships and complex interactions
- Handles categorical features natively (LightGBM)
- Fast inference (<10ms for typical model)
- Feature importance provides interpretability
- Robust to missing features
- Battle-tested in production ML systems
- Does not require GPU infrastructure

**Disadvantages**:
- Requires batch retraining (hourly/daily)
- No native exploration mechanism (must be added separately)
- Can overfit on rare segments
- Feature engineering still valuable (though less critical)
- No native uncertainty estimation
- Delayed feedback between routing and outcome

**Expected Performance**: +3-5% authorization rate improvement over static rules

**When to Use**: Phase 4-5, as primary production model.

---

### Approach 6: Reinforcement Learning (Deep RL)

**Description**: Model the routing problem as a Markov Decision Process. State = transaction features + provider state. Action = provider selection. Reward = payment success (minus cost, fraud).

```
State: s = (transaction_features, provider_states, historical_context)
Action: a = (primary_provider, fallback_strategy)
Reward: r = success_indicator * amount - cost - fraud_loss
Policy: pi(a|s) = neural_network(s) -> probability over actions
```

**Advantages**:
- Can optimize for long-term outcomes (not just immediate success)
- Handles sequential decisions (cascade routing naturally)
- Can learn provider interaction effects
- Self-improving over time
- Can model non-stationarity

**Disadvantages**:
- Requires massive data (millions of transactions)
- Training instability (reward sparsity, delayed feedback)
- Hard to debug and interpret
- Requires GPU infrastructure for training
- Can behave unexpectedly (reward hacking)
- Difficult to enforce constraints
- Overkill for most routing scenarios
- High infrastructure cost

**Expected Performance**: +4-6% authorization rate improvement over static rules (theoretical; practical improvement over GBM is often marginal)

**When to Use**: Phase 5-6, only if data volume and infrastructure justify it.

---

## 4. Recommended Approach: Staged Intelligence

### The Hybrid Architecture

Rather than choosing one approach, PAYOS should implement a **staged hybrid** that combines approaches:

```
Layer 1 (Constraints): Static Rules / Business Logic
    - Hard constraints that cannot be violated
    - Regulatory routing requirements
    - Merchant preferences and provider authorization
    - Provider availability (circuit breaker)
    
Layer 2 (Baseline): Weighted Statistical Routing
    - Historical success rate by (provider, segment)
    - Recency-weighted performance scores
    - Deterministic and explainable
    
Layer 3 (Intelligence): Gradient Boosting Prediction
    - Predict P(success) for each available provider
    - Rich feature engineering from transaction attributes
    - Retrained daily/hourly with latest outcomes
    
Layer 4 (Exploration): Contextual Bandit Overlay
    - Thompson Sampling for exploration allocation
    - 5-10% of traffic used for exploration
    - Ensures new providers and edge cases are tested
    
Layer 5 (Cascade): Cascade Optimizer
    - Determines optimal fallback sequence
    - Balances marginal value of retry vs. latency cost
    - Models failure correlation between providers
```

### Decision Flow

```
Transaction Received
    |
    v
[Layer 1: Constraints]
    - Filter to available, authorized providers
    - Apply hard rules (regulatory, merchant preferences)
    - Output: Set of eligible providers
    |
    v
[Layer 2: Baseline Score]
    - Calculate historical success rate per eligible provider
    - Apply recency weighting
    - Output: Baseline ranking
    |
    v
[Layer 3: ML Prediction]  (if sufficient data exists)
    - Compute features from transaction
    - Predict P(success) for each eligible provider
    - Output: ML-adjusted ranking
    |
    v
[Layer 4: Exploration]
    - With probability epsilon, perturb ranking for exploration
    - Thompson Sampling to balance explore/exploit
    - Output: Final ranking (with exploration noise)
    |
    v
[Layer 5: Cascade Strategy]
    - Determine primary + fallback sequence
    - Calculate max attempts based on customer tolerance
    - Output: Complete routing strategy
    |
    v
[Execute & Log]
    - Route to primary provider
    - If fail: execute cascade
    - Log full decision context + outcome
    - Feed back to models
```

---

## 5. Deterministic Baseline (Must Establish First)

### Why Baseline First

Before any ML optimization, PAYOS must establish a **deterministic baseline** that:
1. Proves the orchestration layer works correctly (no bugs in routing)
2. Provides a comparison point for ML improvement claims
3. Builds merchant trust (transparent, predictable behavior)
4. Generates training data for ML models (labeled outcomes)
5. Identifies data quality issues before they corrupt models

### Baseline Implementation

**Phase 1 Baseline: Priority-Based Routing**

```go
func route(tx Transaction, config MerchantConfig) Provider {
    // 1. Filter available providers
    eligible := filterAvailable(config.Providers)
    
    // 2. Apply hard constraints
    eligible = applyConstraints(eligible, tx)
    
    // 3. Select by merchant priority
    for _, provider := range config.ProviderPriority {
        if contains(eligible, provider) {
            return provider
        }
    }
    
    // 4. Fallback to default
    return config.DefaultProvider
}
```

**Phase 2 Baseline: Weighted Performance Routing**

```go
func route(tx Transaction, config MerchantConfig) Provider {
    eligible := filterAvailable(config.Providers)
    eligible = applyConstraints(eligible, tx)
    
    segment := computeSegment(tx) // (payment_method, card_network, amount_bucket)
    
    var bestProvider Provider
    var bestScore float64
    
    for _, provider := range eligible {
        successRate := getRecentSuccessRate(provider, segment, 24*time.Hour)
        costScore := 1.0 - normalizedCost(provider, tx.Amount)
        
        score := 0.8*successRate + 0.2*costScore
        
        if score > bestScore {
            bestScore = score
            bestProvider = provider
        }
    }
    
    return bestProvider
}
```

### Baseline Metrics to Track

| Metric | Definition | Target |
|--------|-----------|--------|
| Authorization Rate | Successful auths / total auth attempts | Measure baseline, then improve |
| Cost per Transaction | Total provider fees / total transactions | Measure and minimize |
| Routing Latency | Time from request to provider selection | <10ms p95 |
| Fallback Rate | % of transactions requiring fallback | Minimize |
| Provider Distribution | % of traffic per provider | Match constraints |
| False Decline Rate | Legitimate transactions declined by risk | Minimize |

### A/B Testing Framework

Every improvement must be validated against baseline:

```
Traffic Split:
- Control (baseline routing): 50% of traffic
- Treatment (ML routing): 50% of traffic

Minimum sample size: 10,000 transactions per variant (for 0.5% MDE)
Duration: 7-14 days minimum (capture weekly patterns)
Primary metric: Authorization success rate
Secondary metrics: Cost, latency, fraud rate, customer complaints
Guardrail metrics: No provider gets <5% of eligible traffic (exploration requirement)
```

### Measurement Rigor

- All routing decisions logged with full feature context
- Outcome tracked to final state (settled, disputed, charged back)
- Delayed outcomes (chargebacks at 30-120 days) tracked and attributed to original routing decision
- Statistical significance required before declaring improvement (p < 0.05, power > 0.8)
- Seasonal effects controlled (compare same day-of-week, time-of-day distributions)

---

## 6. Feature Engineering

### Real-Time Features (Computed Per Transaction)

| Feature | Computation | Latency Budget |
|---------|-------------|----------------|
| Provider success rate (last 1h) | Sliding window counter | Pre-computed, <1ms lookup |
| Provider success rate (last 24h) | Sliding window counter | Pre-computed, <1ms lookup |
| Provider latency (p50, p95 last 1h) | Streaming percentile | Pre-computed, <1ms lookup |
| Provider error rate by type (last 1h) | Sliding window by error code | Pre-computed, <1ms lookup |
| BIN-provider success rate (last 7d) | Pre-computed daily + incremental | Pre-computed, <1ms lookup |
| Customer payment history score | Pre-computed on customer events | Pre-computed, <1ms lookup |
| Merchant volume today vs. average | Running counter vs. stored average | <2ms compute |
| Time since last provider outage | Event-driven state | <1ms lookup |

### Batch Features (Computed Periodically)

| Feature | Computation | Refresh |
|---------|-------------|---------|
| Provider-BIN success matrix | Full historical aggregation | Hourly |
| Merchant risk score | ML model on merchant behavior | Daily |
| Seasonal patterns by segment | Time-series decomposition | Weekly |
| Provider cost optimization scores | Fee structure analysis | Daily |
| Cross-provider failure correlation | Correlation matrix computation | Daily |
| Customer lifetime payment behavior | Historical aggregation | Daily |

### Feature Store Architecture

```
Real-Time Store (Redis Cluster):
    - Provider metrics (windowed counters)
    - Customer features (recent activity)
    - Transaction velocity features
    Latency: <1ms per lookup
    
Batch Store (PostgreSQL + Cache):
    - Historical aggregates
    - Precomputed matrices
    - Model features
    Latency: <5ms per lookup (cache hit)
    
Online Feature Computation:
    - Transaction-specific features computed at request time
    - Combine real-time + batch features into feature vector
    Latency: <10ms total feature computation
```

---

## 7. Model Training Pipeline

### Data Collection

```
For each transaction:
    - Input features (all variables listed above)
    - Routing decision (which provider, why)
    - Outcome: {success, soft_decline, hard_decline, timeout, error, fraud}
    - Latency: time to response
    - Cost: actual fee charged
    - Downstream: chargeback (30-120 day delayed signal)
```

### Training Schedule

| Model | Training Frequency | Data Window | Evaluation |
|-------|-------------------|-------------|------------|
| GBM success predictor | Every 6 hours | Last 30 days | AUC-ROC, calibration |
| Cost model | Daily | Last 90 days | MAE, MAPE |
| Fraud model | Daily | Last 180 days | Precision@recall, AUC |
| Cascade optimizer | Weekly | Last 60 days | Expected value improvement |
| Bandit parameters | Online (per transaction) | Lifetime | Cumulative regret |

### Model Validation

Before any model goes to production:
1. **Offline evaluation**: Compare to historical outcomes (AUC, calibration)
2. **Backtesting**: Simulate model on historical traffic, measure improvement
3. **Shadow mode**: Run in parallel with production (no actual routing), compare decisions
4. **Canary deployment**: 1% of traffic for 24 hours, monitor metrics
5. **Gradual rollout**: 1% -> 5% -> 25% -> 50% -> 100% over 1-2 weeks

### Monitoring

| Metric | Alert Threshold | Action |
|--------|----------------|--------|
| Model prediction drift | >5% shift in 1 hour | Alert, investigate |
| Feature distribution shift | KL divergence > 0.1 | Alert, potential retrain |
| Success rate drop | >2% below baseline for 30 min | Fallback to baseline |
| Latency increase | p95 > 50ms | Alert, investigate |
| Provider concentration | >80% to single provider | Alert, check exploration |

---

## 8. System Architecture

### Routing Service Design

```
                    +------------------+
                    |   API Gateway    |
                    +--------+---------+
                             |
                    +--------+---------+
                    |  Routing Service  |
                    |                   |
                    |  +------------+   |
                    |  | Constraint |   |
                    |  |   Engine   |   |
                    |  +-----+------+   |
                    |        |          |
                    |  +-----+------+   |
                    |  |  Feature   |   |
                    |  | Assembler  |   |
                    |  +-----+------+   |
                    |        |          |
                    |  +-----+------+   |
                    |  |   Model    |   |
                    |  |  Scorer    |   |
                    |  +-----+------+   |
                    |        |          |
                    |  +-----+------+   |
                    |  | Exploration|   |
                    |  |  Overlay   |   |
                    |  +-----+------+   |
                    |        |          |
                    |  +-----+------+   |
                    |  |  Cascade   |   |
                    |  | Optimizer  |   |
                    |  +-----+------+   |
                    |        |          |
                    +--------+---------+
                             |
              +--------------+--------------+
              |              |              |
     +--------+---+  +------+----+  +------+------+
     |  Provider  |  | Provider  |  |  Provider   |
     |  Adapter A |  | Adapter B |  |  Adapter C  |
     +------------+  +-----------+  +-------------+
```

### Latency Budget

Total routing decision must complete in <50ms:

| Step | Budget | Implementation |
|------|--------|---------------|
| Feature lookup (real-time store) | 5ms | Redis cluster, connection pool |
| Feature computation | 5ms | In-memory calculation |
| Constraint evaluation | 2ms | In-memory rules |
| Model inference | 10ms | Preloaded model, CPU inference |
| Exploration computation | 3ms | Thompson Sampling (lightweight) |
| Cascade optimization | 5ms | Precomputed tables + simple logic |
| Decision serialization | 2ms | Protobuf encoding |
| **Total** | **32ms** | **Buffer: 18ms** |

### Reliability Requirements

| Requirement | SLA | Implementation |
|-------------|-----|---------------|
| Availability | 99.99% | Multi-AZ deployment, auto-failover |
| Latency p50 | <20ms | In-memory processing, no disk I/O |
| Latency p99 | <50ms | Circuit breakers, timeout cascades |
| Fallback | Always available | Deterministic baseline as fallback |
| Data loss | Zero | Event sourcing, WAL for decisions |

### Graceful Degradation

```
If ML model unavailable:
    -> Fall back to weighted statistical routing
If feature store unavailable:
    -> Fall back to last-known-good features (cached locally)
If all intelligence fails:
    -> Fall back to merchant-configured priority list
If all providers fail:
    -> Return failure to merchant with retry recommendation
```

---

## 9. Expected Impact Modeling

### Authorization Rate Improvement

| Approach | Expected Improvement | Confidence | Data Required |
|----------|---------------------|------------|---------------|
| Baseline (priority routing) | 0% (reference) | N/A | None |
| Weighted historical | +1-2% | High | 1,000+ tx/segment |
| Statistical model | +2-3% | Medium-High | 10,000+ tx total |
| GBM + features | +3-5% | Medium | 100,000+ tx total |
| Full hybrid (GBM + bandit + cascade) | +4-7% | Medium-Low | 1,000,000+ tx total |
| Deep RL (theoretical maximum) | +5-8% | Low | 10,000,000+ tx total |

### Revenue Impact (Per $100M TPV Merchant)

| Scenario | Auth Rate Improvement | Revenue Recovered | PAYOS Revenue (20% of recovered) |
|----------|----------------------|-------------------|-----------------------------------|
| Conservative (+2%) | 2% | $2,000,000/year | $400,000/year |
| Moderate (+4%) | 4% | $4,000,000/year | $800,000/year |
| Optimistic (+6%) | 6% | $6,000,000/year | $1,200,000/year |

### Platform-Level Impact (At Scale)

| Platform TPV | Auth Improvement | Total Revenue Recovered | PAYOS Revenue |
|-------------|-----------------|------------------------|---------------|
| $1B | +3% | $30M/year | $3-6M/year |
| $10B | +4% | $400M/year | $40-80M/year |
| $100B | +5% | $5B/year | $500M-1B/year |

---

## 10. Implementation Roadmap

### Phase 2: Foundation (Months 3-6)
- Implement deterministic baseline routing
- Build provider health monitoring
- Create A/B testing framework
- Start collecting labeled outcome data
- Implement weighted statistical routing
- **Exit Criteria**: Baseline routing operational, A/B framework validated, 100K+ labeled transactions

### Phase 3: Statistical Intelligence (Months 6-12)
- Implement feature store (real-time + batch)
- Train first logistic regression model
- Deploy shadow-mode evaluation
- Implement basic cascade (primary + 1 fallback)
- **Exit Criteria**: Statistical model in shadow mode showing +1-2% improvement, feature store operational

### Phase 4: ML Intelligence (Months 12-18)
- Train GBM model on accumulated data
- Implement Thompson Sampling exploration
- Deploy full cascade optimizer
- Build model monitoring and auto-fallback
- **Exit Criteria**: GBM model in production showing +3-4% improvement (A/B validated), auto-fallback working

### Phase 5: Autonomous Optimization (Months 18-30)
- Self-improving model pipeline (auto-retrain, auto-deploy)
- Provider-specific sub-models for specialized optimization
- Cross-merchant intelligence (anonymized)
- Evaluate deep RL feasibility with accumulated data
- **Exit Criteria**: Fully autonomous routing with +5%+ improvement, no manual intervention for model updates

### Phase 6: Intelligence Platform (Months 30+)
- Routing intelligence as a differentiator for all products
- Merchant-facing routing insights and recommendations
- Industry benchmarking from aggregated anonymized data
- Predictive analytics for payment trends
- **Exit Criteria**: Routing intelligence integrated across all PAYOS products, merchant-facing analytics operational
