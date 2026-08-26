# Part XXIV: AI Intelligence Layer

## 1. Intelligence Maturity Model

The PAYOS AI intelligence layer is built incrementally through five stages. Each stage builds on the data and infrastructure of the previous stage. No stage is skipped.

```
Stage 5: Controlled Autonomous Operations
    ▲ (requires proven prescriptive accuracy + human trust)
Stage 4: Prescriptive Intelligence  
    ▲ (requires predictive models + action framework)
Stage 3: Predictive Intelligence
    ▲ (requires diagnostic data + ML infrastructure)
Stage 2: Diagnostic Intelligence
    ▲ (requires analytics data + pattern detection)
Stage 1: Payment Analytics
    ▲ (requires data collection infrastructure)
[Data Foundation: Events, metrics, provider responses, outcomes]
```

---

## 2. Stage 1: Payment Analytics (What Happened)

### 2.1 Purpose

Provide comprehensive visibility into payment operations through structured data collection, aggregation, and reporting. This stage collects the data foundation for all subsequent AI capabilities.

### 2.2 Capabilities

| Capability | Description | Data Source |
|-----------|-------------|-------------|
| Transaction Reporting | Full transaction history with filters | payment_intents, payment_attempts, payments |
| Provider Performance | Success rates, latency, error distribution per provider | payment_attempts, provider_transactions |
| Failure Analysis | Categorized failure reasons with frequency | payment_attempts.failure_code, failure_category |
| Volume Analytics | TPV, transaction count, trends by time/merchant/method | payments, payment_intents |
| Cost Analysis | Provider fees, platform revenue, cost per transaction | payments.fee_amount, provider_fee |
| Settlement Tracking | Settlement status, timing, reconciliation results | settlements, reconciliation_records |
| Routing Analytics | Which providers were selected and why | routing_decisions |
| Cohort Analysis | Merchant performance by segment, onboarding date, volume | organizations, merchants, payments |

### 2.3 Implementation

```go
// Analytics pipeline: Event -> Aggregation -> Storage -> Query
type AnalyticsPipeline struct {
    eventConsumer    kafka.Consumer
    aggregator       *Aggregator
    clickhouseWriter *ClickHouseWriter
}

// Real-time aggregation for dashboard metrics
type PaymentMetricsAggregator struct {
    // 1-minute buckets for real-time
    minuteSuccessCount  map[string]*atomic.Int64  // key: provider:method:merchant
    minuteFailureCount  map[string]*atomic.Int64
    minuteLatencySum    map[string]*atomic.Int64
    
    // Hourly rollups for trend analysis
    hourlyRollups       map[string]*HourlyMetric
}

func (a *PaymentMetricsAggregator) ProcessEvent(event *PaymentEvent) {
    key := fmt.Sprintf("%s:%s:%s", event.ProviderID, event.MethodType, event.MerchantID)
    
    switch event.Type {
    case "payment_attempt.captured":
        a.minuteSuccessCount[key].Add(1)
        a.minuteLatencySum[key].Add(int64(event.LatencyMs))
    case "payment_attempt.failed":
        a.minuteFailureCount[key].Add(1)
    }
}
```

### 2.4 Deliverables

- Real-time dashboards (updated every 10 seconds)
- Daily/weekly/monthly reports (automated)
- Custom report builder (merchant self-service)
- Data export API (CSV, JSON)
- Provider scorecard (weekly summary per provider)

---

## 3. Stage 2: Diagnostic Intelligence (Why It Happened)

### 3.1 Purpose

Automatically identify patterns, anomalies, and root causes in payment failures. Move from "what happened" to "why it happened" without manual investigation.

### 3.2 Capabilities

| Capability | Description | Technique |
|-----------|-------------|-----------|
| Anomaly Detection | Detect unusual patterns in success rates, latency, volumes | Statistical (z-score, isolation forest) |
| Failure Clustering | Group similar failures to identify systematic issues | DBSCAN on error features |
| Root Cause Analysis | Identify the likely root cause of a failure pattern | Decision tree on failure features |
| Provider Degradation | Detect provider degradation before full outage | Sliding window change detection (CUSUM) |
| Correlation Analysis | Link failures to external factors (time, geography, method) | Correlation matrix, feature importance |
| Impact Assessment | Quantify revenue impact of identified issues | Counterfactual estimation |

### 3.3 Diagnostic Agent: Failure Classifier

```go
type FailureClassifierAgent struct {
    // Agent Definition
    Name          string
    Permissions   []Permission
    InputData     []DataSource
    OutputFormat  FailureClassification
    Confidence    float64
    AuditTrail    bool
}

// Permissions: Read-only access to payment attempts and provider responses
var failureClassifierPermissions = []Permission{
    {Resource: "payment_attempts", Action: "read"},
    {Resource: "provider_transactions", Action: "read"},
    {Resource: "routing_decisions", Action: "read"},
}

// Input: Recent failures (last 1 hour, grouped by pattern)
type FailureClassifierInput struct {
    Failures        []PaymentAttempt
    ProviderHealth  map[string]ProviderHealthSnapshot
    RecentChanges   []SystemChange  // deployments, config changes
    ExternalSignals []ExternalSignal // provider status pages, etc.
}

// Output: Classified failure with root cause hypothesis
type FailureClassification struct {
    Pattern         string   // "provider_timeout_spike", "card_decline_increase", etc.
    RootCause       string   // "Provider Razorpay experiencing elevated latency"
    Confidence      float64  // 0.0 to 1.0
    Explanation     string   // Human-readable explanation
    AffectedScope   string   // "All UPI payments via Razorpay"
    RevenueImpact   int64    // Estimated revenue impact in paisa
    StartedAt       time.Time
    Evidence        []Evidence
}

// Decision: No autonomous action - diagnostic only
// Human Approval: Not required (read-only)
// Execution Boundary: Cannot modify any system state
// Audit Trail: All classifications logged to ai_decisions table
// Rollback: N/A (no state changes)
```

### 3.4 Anomaly Detection System

```go
type AnomalyDetector struct {
    windowSize    time.Duration // 5-minute windows
    baseline      map[string]*BaselineStats
    alertThreshold float64 // z-score threshold (default: 3.0)
}

type BaselineStats struct {
    Mean          float64
    StdDev        float64
    Samples       int
    LastUpdated   time.Time
}

func (ad *AnomalyDetector) CheckMetric(metric string, value float64) *Anomaly {
    baseline := ad.baseline[metric]
    if baseline == nil || baseline.Samples < 100 {
        return nil // Insufficient data for detection
    }
    
    zScore := (value - baseline.Mean) / baseline.StdDev
    
    if math.Abs(zScore) > ad.alertThreshold {
        return &Anomaly{
            Metric:     metric,
            Value:      value,
            Expected:   baseline.Mean,
            ZScore:     zScore,
            Direction:  direction(zScore),
            Confidence: confidenceFromZScore(zScore),
            DetectedAt: time.Now(),
        }
    }
    return nil
}
```

---

## 4. Stage 3: Predictive Intelligence (What Will Happen)

### 4.1 Purpose

Predict future payment outcomes, provider behavior, and system health to enable proactive decision-making.

### 4.2 AI Agent: Payment Success Predictor

```go
type PaymentSuccessPredictorAgent struct {
    Name            string   // "payment_success_predictor"
    Permissions     []Permission
    InputData       []DataSource
    Decision        PredictionDecision
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "not_required" (prediction only)
    ExecutionBound  string  // "read_only"
    AuditTrail      bool
    Rollback        string  // "N/A"
}

// Permissions: Read payment history and provider metrics
var predictorPermissions = []Permission{
    {Resource: "payment_attempts", Action: "read"},
    {Resource: "provider_metrics", Action: "read"},
    {Resource: "routing_decisions", Action: "read"},
    {Resource: "customer_history", Action: "read"},
}

// Input features for prediction
type PredictionInput struct {
    // Payment features
    Amount          int64
    Currency        string
    PaymentMethod   string
    CardBrand       string  // if card
    CardIssuer      string  // if card
    IsInternational bool
    
    // Customer features
    CustomerHistory  CustomerMetrics
    PreviousAttempts int
    
    // Provider features
    ProviderID             string
    ProviderCurrentSuccess float64
    ProviderCurrentLatency float64
    ProviderRecentFailures int
    
    // Temporal features
    HourOfDay    int
    DayOfWeek    int
    IsWeekend    bool
    IsHoliday    bool
    
    // Merchant features
    MerchantSuccessRate float64
    MerchantVolume      int
    MerchantRiskLevel   string
}

// Output: Probability of success for each provider
type SuccessPrediction struct {
    PaymentIntentID string
    Predictions     []ProviderPrediction
    ModelVersion    string
    PredictedAt     time.Time
}

type ProviderPrediction struct {
    ProviderID        string
    SuccessProbability float64  // 0.0 to 1.0
    PredictedLatency  int      // milliseconds
    Confidence        float64
    TopFactors        []Factor // Explainability
}

type Factor struct {
    Name        string
    Impact      float64 // SHAP value
    Direction   string  // "positive" or "negative"
    Description string
}
```

### 4.3 AI Agent: Provider Health Scorer

```go
type ProviderScorerAgent struct {
    Name            string  // "provider_health_scorer"
    Permissions     []Permission
    InputData       []DataSource
    Decision        ProviderScore
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "not_required" (scoring only)
    ExecutionBound  string  // "read_only, update_provider_scores"
    AuditTrail      bool
    Rollback        string  // "revert_to_previous_scores"
}

// Permissions
var scorerPermissions = []Permission{
    {Resource: "provider_metrics", Action: "read"},
    {Resource: "provider_transactions", Action: "read"},
    {Resource: "provider_scores", Action: "write"},  // Can update scores
}

// Real-time provider scoring (updated every minute)
type ProviderHealthScore struct {
    ProviderID      string
    OverallScore    float64  // 0.0 to 1.0
    Components      ScoreComponents
    Trend           string   // "improving", "stable", "degrading"
    PredictedScore  float64  // Score predicted for next 5 minutes
    UpdatedAt       time.Time
}

type ScoreComponents struct {
    SuccessRate     float64  // Weight: 40%
    Latency         float64  // Weight: 25%
    ErrorDiversity  float64  // Weight: 15% (many different errors = worse)
    Stability       float64  // Weight: 10% (variance in success rate)
    Recovery        float64  // Weight: 10% (how quickly it recovers from issues)
}
```

### 4.4 AI Agent: Fraud Probability Estimator

```go
type FraudProbabilityAgent struct {
    Name            string  // "fraud_probability_estimator"
    Permissions     []Permission
    InputData       []DataSource
    Decision        FraudProbabilityDecision
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "required_for_block" (can flag, humans block)
    ExecutionBound  string  // "can_flag, cannot_block_without_approval"
    AuditTrail      bool
    Rollback        string  // "unblock_payment, remove_flag"
}

// Permissions: Read transaction data, can flag but not block
var fraudPermissions = []Permission{
    {Resource: "payment_attempts", Action: "read"},
    {Resource: "customers", Action: "read"},
    {Resource: "risk_events", Action: "read"},
    {Resource: "risk_events", Action: "write"},  // Can create risk events
    {Resource: "fraud_decisions", Action: "write"}, // Can record decision
    // CANNOT: block payments, decline payments, freeze accounts
}

type FraudProbabilityDecision struct {
    PaymentIntentID  string
    FraudProbability float64  // 0.0 to 1.0
    RiskCategory     string   // "low", "medium", "high", "critical"
    Signals          []RiskSignal
    RecommendedAction string  // "approve", "challenge", "flag_for_review"
    // NOTE: "decline" requires human approval
    Explanation      string
    ModelVersion     string
}

type RiskSignal struct {
    Name        string  // "velocity_24h", "amount_deviation", "new_device"
    Value       string
    RiskWeight  float64
    Threshold   string
    Breached    bool
}
```

---

## 5. Stage 4: Prescriptive Intelligence (What Should We Do)

### 5.1 Purpose

Recommend specific actions to improve payment success, reduce costs, and recover revenue. Recommendations are presented to humans for approval before execution.

### 5.2 AI Agent: Routing Optimizer

```go
type RoutingOptimizerAgent struct {
    Name            string  // "routing_optimizer"
    Permissions     []Permission
    InputData       []DataSource
    Decision        RoutingRecommendation
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "required_for_rule_changes, not_required_for_weights"
    ExecutionBound  string  // "can_adjust_weights_within_10%, rule_changes_need_approval"
    AuditTrail      bool
    Rollback        string  // "revert_to_previous_routing_config"
}

// Permissions: Read all routing data, limited write to weights
var routingOptimizerPermissions = []Permission{
    {Resource: "routing_decisions", Action: "read"},
    {Resource: "payment_attempts", Action: "read"},
    {Resource: "provider_metrics", Action: "read"},
    {Resource: "routing_rules", Action: "read"},
    {Resource: "routing_weights", Action: "write_limited"},  // Max 10% change per interval
}

type RoutingRecommendation struct {
    Type            string  // "weight_adjustment", "rule_change", "provider_addition", "provider_removal"
    CurrentConfig   RoutingConfig
    ProposedConfig  RoutingConfig
    ExpectedImpact  ImpactEstimate
    Confidence      float64
    Reasoning       string
    RiskAssessment  string
    RevertPlan      string
}

type ImpactEstimate struct {
    SuccessRateChange    float64  // e.g., +2.3% expected improvement
    LatencyChange        int      // milliseconds change
    CostChange           int64    // paisa per transaction change
    RevenueImpact        int64    // daily revenue impact in paisa
    AffectedTransactions int      // estimated daily affected transaction count
}
```

### 5.3 AI Agent: Revenue Recovery Predictor

```go
type RevenueRecoveryAgent struct {
    Name            string  // "revenue_recovery_predictor"
    Permissions     []Permission
    InputData       []DataSource
    Decision        RecoveryRecommendation
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "not_required_for_retry, required_for_merchant_contact"
    ExecutionBound  string  // "can_trigger_retry_within_policy, cannot_override_merchant_limits"
    AuditTrail      bool
    Rollback        string  // "cancel_retry_if_not_yet_processed"
}

type RecoveryRecommendation struct {
    PaymentIntentID   string
    RecoveryStrategy  string   // "retry_different_provider", "retry_same_provider_later", "notify_merchant"
    OptimalRetryTime  time.Time
    OptimalProvider   string
    SuccessProbability float64
    ExpectedRevenue   int64    // Amount that would be recovered
    Reasoning         string
}
```

### 5.4 AI Agent: Failure Classification (Actionable)

```go
type ActionableFailureAgent struct {
    Name            string  // "actionable_failure_classifier"
    Permissions     []Permission
    InputData       []DataSource
    Decision        ActionableRecommendation
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "required_for_all_actions"
    ExecutionBound  string  // "recommend_only, cannot_execute"
    AuditTrail      bool
    Rollback        string  // "N/A (recommendations only)"
}

type ActionableRecommendation struct {
    Problem           string   // "Razorpay UPI success rate dropped 15% in last hour"
    RootCause         string   // "Provider infrastructure issue based on error pattern"
    RecommendedActions []Action
    FinancialImpact   FinancialImpact
    Urgency           string   // "immediate", "within_1h", "within_24h"
}

type Action struct {
    Description     string   // "Reduce Razorpay UPI weight from 60% to 20%"
    ExpectedEffect  string   // "Recover ~85% of lost success rate"
    Risk            string   // "Increased load on Cashfree UPI, monitor for capacity"
    Confidence      float64
    RequiresApproval bool
}

type FinancialImpact struct {
    CurrentLossRate   int64   // Revenue being lost per hour
    ExpectedRecovery  int64   // Revenue recovered if action taken
    CostOfInaction    int64   // Revenue lost per hour of delay
}
```

---

## 6. Stage 5: Controlled Autonomous Operations

### 6.1 Purpose

Allow verified, bounded AI agents to take limited autonomous actions within strictly defined safety boundaries. Human oversight remains, but response time improves from minutes to seconds.

### 6.2 Autonomy Framework

```go
// Autonomy levels for each agent action
type AutonomyLevel int

const (
    // Human must approve every action
    AutonomyHumanRequired AutonomyLevel = iota
    
    // AI acts, human is notified immediately
    AutonomyActAndNotify
    
    // AI acts within bounds, human reviews periodically
    AutonomyBoundedAutonomous
    
    // AI acts freely (NEVER used for financial operations)
    AutonomyFullAutonomous
)

// Safety boundaries for autonomous operations
type SafetyBounds struct {
    MaxFinancialImpact   int64         // Maximum paisa impact per action
    MaxAffectedMerchants int           // Maximum merchants affected
    MaxRoutingChange     float64       // Maximum % change in routing weights
    CooldownPeriod       time.Duration // Minimum time between autonomous actions
    RequireConfidence    float64       // Minimum confidence for autonomous execution
    MaxActionsPerHour    int           // Rate limit on autonomous actions
    RollbackThreshold    float64       // Auto-rollback if metrics degrade by this %
}

var defaultSafetyBounds = SafetyBounds{
    MaxFinancialImpact:   10000000,  // Max INR 1 lakh impact per action
    MaxAffectedMerchants: 10,        // Max 10 merchants affected
    MaxRoutingChange:     0.10,      // Max 10% routing weight change
    CooldownPeriod:       5 * time.Minute,
    RequireConfidence:    0.90,      // 90% confidence required
    MaxActionsPerHour:    5,
    RollbackThreshold:    0.05,      // Auto-rollback if 5% degradation
}
```

### 6.3 Autonomous Routing Adjustment

```go
type AutonomousRoutingAgent struct {
    Name            string  // "autonomous_routing_adjuster"
    Permissions     []Permission
    InputData       []DataSource
    Decision        RoutingAdjustment
    Confidence      float64
    Explanation     string
    HumanApproval   string  // "not_required_within_bounds"
    ExecutionBound  string  // "max_10%_weight_change, max_5_actions_per_hour, auto_rollback_on_degradation"
    AuditTrail      bool    // ALWAYS true
    Rollback        string  // "automatic_if_metrics_degrade_5%_within_5_minutes"
}

func (agent *AutonomousRoutingAgent) Execute(ctx context.Context) error {
    // 1. Gather current state
    providerMetrics := agent.gatherProviderMetrics()
    currentRouting := agent.getCurrentRouting()
    
    // 2. Generate adjustment recommendation
    recommendation := agent.generateRecommendation(providerMetrics, currentRouting)
    
    // 3. Check safety bounds
    if err := agent.checkSafetyBounds(recommendation); err != nil {
        agent.logBoundaryViolation(recommendation, err)
        agent.notifyHuman(recommendation, err)
        return nil // Do not execute, escalate to human
    }
    
    // 4. Check confidence threshold
    if recommendation.Confidence < agent.safetyBounds.RequireConfidence {
        agent.logLowConfidence(recommendation)
        agent.notifyHuman(recommendation, "confidence below threshold")
        return nil
    }
    
    // 5. Check cooldown
    if time.Since(agent.lastAction) < agent.safetyBounds.CooldownPeriod {
        return nil // Wait for cooldown
    }
    
    // 6. Execute with rollback monitoring
    rollbackState := agent.captureState()
    
    if err := agent.applyRoutingChange(recommendation); err != nil {
        return err
    }
    
    // 7. Monitor for degradation (async)
    go agent.monitorAndRollback(rollbackState, recommendation)
    
    // 8. Record in audit trail
    agent.recordDecision(recommendation)
    agent.notifyHuman(recommendation, "executed_autonomously")
    
    return nil
}

func (agent *AutonomousRoutingAgent) monitorAndRollback(
    previousState *RoutingState, 
    recommendation *RoutingAdjustment,
) {
    ticker := time.NewTicker(30 * time.Second)
    timeout := time.After(5 * time.Minute)
    
    for {
        select {
        case <-ticker.C:
            currentMetrics := agent.gatherProviderMetrics()
            if agent.detectDegradation(currentMetrics, previousState) {
                agent.rollback(previousState)
                agent.notifyHuman(recommendation, "auto_rolled_back_due_to_degradation")
                return
            }
        case <-timeout:
            // Monitoring window complete, change is stable
            agent.confirmSuccess(recommendation)
            return
        }
    }
}
```

### 6.4 Human Override

```go
// Humans can always override any AI decision
type HumanOverride struct {
    AgentName     string
    DecisionID    UUID
    OverrideBy    UUID    // User ID
    OverrideType  string  // "approve", "reject", "modify", "rollback"
    Reason        string
    Timestamp     time.Time
}

// AI agents respect overrides and learn from them
func (agent *AutonomousRoutingAgent) handleOverride(override *HumanOverride) {
    if override.OverrideType == "rollback" {
        agent.rollback(override.DecisionID)
    }
    
    // Record for learning (future: retrain models with override signal)
    agent.recordOverride(override)
    
    // If frequent overrides, reduce autonomy level
    recentOverrides := agent.countRecentOverrides(7 * 24 * time.Hour)
    if recentOverrides > 5 {
        agent.reduceAutonomyLevel()
        agent.notifyTeam("Autonomy reduced due to frequent overrides")
    }
}
```

---

## 7. AI Infrastructure

### 7.1 ML Pipeline

```
Data Collection          Feature Engineering        Model Training
(Kafka events)    →     (Spark/ClickHouse)    →   (Python/scikit-learn)
                                                          │
                                                          ▼
Model Registry           Model Serving              Model Monitoring
(MLflow)          ←     (Go inference)        ←    (Prometheus)
```

### 7.2 Feature Store

```go
// Feature store for consistent feature computation
type FeatureStore struct {
    // Real-time features (Redis)
    realtimeStore  redis.Client
    
    // Batch features (ClickHouse)
    batchStore     clickhouse.Connection
}

// Example: Provider success rate feature (real-time, 5-minute window)
func (fs *FeatureStore) GetProviderSuccessRate5m(providerID string) float64 {
    key := fmt.Sprintf("feature:provider_success_5m:%s", providerID)
    value, err := fs.realtimeStore.Get(ctx, key).Float64()
    if err != nil {
        return 0.95 // Default if feature unavailable
    }
    return value
}
```

### 7.3 Model Governance

| Aspect | Policy |
|--------|--------|
| Training Data | Must use approved, anonymized datasets. No PII in features. |
| Model Versions | All models versioned in MLflow. A/B testing before full deployment. |
| Bias Testing | Models tested for bias across merchant segments, payment amounts. |
| Explainability | All predictions must include feature importance (SHAP values). |
| Performance Monitoring | Concept drift detection, accuracy tracking, alert on degradation. |
| Fallback | If model unavailable, fall back to rule-based logic (no AI dependency for critical path). |
| Audit | All predictions logged with input features, output, and actual outcome. |

---

## 8. AI Decision Audit Table

```sql
CREATE TABLE ai_decisions (
    id              UUID PRIMARY KEY,
    agent_name      VARCHAR(100) NOT NULL,
    decision_type   VARCHAR(100) NOT NULL,
    input_summary   JSONB NOT NULL,
    output          JSONB NOT NULL,
    confidence      DECIMAL(5,4) NOT NULL,
    explanation     TEXT NOT NULL,
    model_version   VARCHAR(50) NOT NULL,
    autonomy_level  VARCHAR(20) NOT NULL,
    executed        BOOLEAN NOT NULL DEFAULT false,
    execution_result JSONB,
    human_override  JSONB,
    rolled_back     BOOLEAN NOT NULL DEFAULT false,
    rollback_reason TEXT,
    latency_us      INTEGER NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ai_decisions_agent ON ai_decisions (agent_name, created_at);
CREATE INDEX idx_ai_decisions_executed ON ai_decisions (executed, created_at);
CREATE INDEX idx_ai_decisions_override ON ai_decisions (human_override) WHERE human_override IS NOT NULL;
```
