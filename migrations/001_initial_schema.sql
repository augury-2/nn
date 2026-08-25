-- PAYOS Financial Operating System - Initial Database Schema
-- PostgreSQL 15+
-- All monetary amounts stored as BIGINT in smallest currency unit (cents/paise)

BEGIN;

-- ===========================================================================
-- ORGANIZATIONS & MERCHANTS
-- ===========================================================================

-- Organizations represent top-level business entities
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) NOT NULL UNIQUE,
    settings JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE organizations IS 'Top-level business entities that own merchants';

-- Merchants operate under an organization
CREATE TABLE merchants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE RESTRICT,
    name VARCHAR(255) NOT NULL,
    business_type VARCHAR(100),
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended', 'onboarding')),
    mcc VARCHAR(4),
    website VARCHAR(512),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_merchants_organization_id ON merchants(organization_id);
CREATE INDEX idx_merchants_status ON merchants(status);

COMMENT ON TABLE merchants IS 'Merchants that process payments under an organization';

-- ===========================================================================
-- USERS & AUTHENTICATION
-- ===========================================================================

-- Users with access to the platform
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL UNIQUE,
    role VARCHAR(50) NOT NULL DEFAULT 'member' CHECK (role IN ('owner', 'admin', 'member', 'viewer')),
    permissions JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_organization_id ON users(organization_id);

COMMENT ON TABLE users IS 'Platform users with role-based access control';

-- API keys for merchant authentication
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
    key_hash VARCHAR(128) NOT NULL,
    prefix VARCHAR(12) NOT NULL,
    name VARCHAR(255) NOT NULL,
    permissions JSONB NOT NULL DEFAULT '[]',
    last_used_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    revoked_at TIMESTAMPTZ
);

CREATE INDEX idx_api_keys_merchant_id ON api_keys(merchant_id);
CREATE INDEX idx_api_keys_prefix ON api_keys(prefix);

COMMENT ON TABLE api_keys IS 'API keys for authenticating merchant API requests';

-- ===========================================================================
-- CUSTOMERS & PAYMENT METHODS
-- ===========================================================================

-- Customers making payments
CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
    external_id VARCHAR(255),
    email VARCHAR(255),
    name VARCHAR(255),
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_customers_merchant_id ON customers(merchant_id);
CREATE INDEX idx_customers_external_id ON customers(merchant_id, external_id);
CREATE INDEX idx_customers_email ON customers(email);

COMMENT ON TABLE customers IS 'End customers making payments through the platform';

-- Stored payment methods for customers
CREATE TABLE payment_methods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL CHECK (type IN ('card', 'bank_account', 'upi', 'wallet', 'netbanking')),
    provider_token VARCHAR(255),
    last_four VARCHAR(4),
    brand VARCHAR(50),
    expiry_month SMALLINT CHECK (expiry_month BETWEEN 1 AND 12),
    expiry_year SMALLINT CHECK (expiry_year >= 2020),
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payment_methods_customer_id ON payment_methods(customer_id);

COMMENT ON TABLE payment_methods IS 'Tokenized payment methods stored for customers';

-- ===========================================================================
-- PROVIDERS
-- ===========================================================================

-- Payment provider configurations
CREATE TABLE providers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('payment_gateway', 'acquirer', 'aggregator', 'wallet')),
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'maintenance', 'deprecated')),
    config JSONB NOT NULL DEFAULT '{}',
    supported_currencies TEXT[] NOT NULL DEFAULT '{}',
    supported_countries TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_providers_status ON providers(status);

COMMENT ON TABLE providers IS 'Payment provider configurations and capabilities';

-- Merchant-specific provider accounts
CREATE TABLE provider_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
    provider_id UUID NOT NULL REFERENCES providers(id) ON DELETE RESTRICT,
    credentials_encrypted BYTEA,
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'pending_verification')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(merchant_id, provider_id)
);

CREATE INDEX idx_provider_accounts_merchant_id ON provider_accounts(merchant_id);
CREATE INDEX idx_provider_accounts_provider_id ON provider_accounts(provider_id);

COMMENT ON TABLE provider_accounts IS 'Merchant credentials and accounts with specific providers';

-- ===========================================================================
-- PAYMENTS CORE
-- ===========================================================================

-- Payment intents represent the intention to collect a payment
CREATE TABLE payment_intents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE RESTRICT,
    customer_id UUID REFERENCES customers(id) ON DELETE SET NULL,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'created' CHECK (status IN ('created', 'processing', 'authorized', 'captured', 'failed', 'refunded', 'partially_refunded', 'disputed', 'cancelled')),
    description TEXT,
    metadata JSONB NOT NULL DEFAULT '{}',
    idempotency_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payment_intents_merchant_id ON payment_intents(merchant_id);
CREATE INDEX idx_payment_intents_customer_id ON payment_intents(customer_id);
CREATE INDEX idx_payment_intents_status ON payment_intents(status);
CREATE INDEX idx_payment_intents_created_at ON payment_intents(created_at);

COMMENT ON TABLE payment_intents IS 'Payment intents representing the intention to collect a payment';

-- Routing decisions log
CREATE TABLE routing_decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_intent_id UUID NOT NULL REFERENCES payment_intents(id) ON DELETE CASCADE,
    provider_id UUID REFERENCES providers(id),
    rule_id UUID,
    reason TEXT,
    score DECIMAL(10, 4),
    alternatives JSONB,
    latency_ms INT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_routing_decisions_payment_intent_id ON routing_decisions(payment_intent_id);

COMMENT ON TABLE routing_decisions IS 'Records of routing engine decisions for payment processing';

-- Payment attempts through providers
CREATE TABLE payment_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_intent_id UUID NOT NULL REFERENCES payment_intents(id) ON DELETE CASCADE,
    provider_id UUID REFERENCES providers(id),
    provider_transaction_id VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'sent', 'succeeded', 'failed')),
    error_code VARCHAR(100),
    error_message TEXT,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL,
    latency_ms INT,
    routing_decision_id UUID REFERENCES routing_decisions(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payment_attempts_payment_intent_id ON payment_attempts(payment_intent_id);
CREATE INDEX idx_payment_attempts_provider_id ON payment_attempts(provider_id);
CREATE INDEX idx_payment_attempts_status ON payment_attempts(status);

COMMENT ON TABLE payment_attempts IS 'Individual payment processing attempts through providers';

-- Successful payments
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_intent_id UUID NOT NULL UNIQUE REFERENCES payment_intents(id) ON DELETE RESTRICT,
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE RESTRICT,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'authorized' CHECK (status IN ('authorized', 'captured', 'refunded', 'partially_refunded', 'disputed')),
    captured_amount BIGINT NOT NULL DEFAULT 0,
    refunded_amount BIGINT NOT NULL DEFAULT 0,
    provider_id UUID REFERENCES providers(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payments_merchant_id ON payments(merchant_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_provider_id ON payments(provider_id);
CREATE INDEX idx_payments_created_at ON payments(created_at);

COMMENT ON TABLE payments IS 'Successful payments that have been authorized or captured';

-- Provider transaction records
CREATE TABLE provider_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID NOT NULL REFERENCES providers(id) ON DELETE RESTRICT,
    provider_reference VARCHAR(255) UNIQUE,
    payment_attempt_id UUID REFERENCES payment_attempts(id),
    type VARCHAR(50) NOT NULL CHECK (type IN ('authorization', 'capture', 'refund', 'void', 'chargeback')),
    status VARCHAR(50) NOT NULL,
    amount BIGINT NOT NULL,
    currency VARCHAR(3) NOT NULL,
    raw_response JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_provider_transactions_provider_id ON provider_transactions(provider_id);
CREATE INDEX idx_provider_transactions_payment_attempt_id ON provider_transactions(payment_attempt_id);

COMMENT ON TABLE provider_transactions IS 'Raw transaction records from payment providers';

-- ===========================================================================
-- REFUNDS & DISPUTES
-- ===========================================================================

-- Refunds against captured payments
CREATE TABLE refunds (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_id UUID NOT NULL REFERENCES payments(id) ON DELETE RESTRICT,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'succeeded', 'failed')),
    reason TEXT,
    provider_refund_id VARCHAR(255),
    idempotency_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_refunds_payment_id ON refunds(payment_id);
CREATE INDEX idx_refunds_status ON refunds(status);

COMMENT ON TABLE refunds IS 'Refund records against captured payments';

-- Payment disputes and chargebacks
CREATE TABLE disputes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_id UUID NOT NULL REFERENCES payments(id) ON DELETE RESTRICT,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'under_review', 'won', 'lost', 'closed')),
    reason TEXT,
    provider_dispute_id VARCHAR(255),
    evidence_due_by TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_disputes_payment_id ON disputes(payment_id);
CREATE INDEX idx_disputes_status ON disputes(status);

COMMENT ON TABLE disputes IS 'Payment disputes and chargebacks from card networks';

-- ===========================================================================
-- ROUTING
-- ===========================================================================

-- Routing rules for payment orchestration
CREATE TABLE routing_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    priority INT NOT NULL DEFAULT 0,
    conditions JSONB NOT NULL DEFAULT '[]',
    provider_id UUID REFERENCES providers(id),
    weight INT NOT NULL DEFAULT 100,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_routing_rules_merchant_id ON routing_rules(merchant_id);
CREATE INDEX idx_routing_rules_is_active ON routing_rules(is_active);
CREATE INDEX idx_routing_rules_priority ON routing_rules(merchant_id, priority);

COMMENT ON TABLE routing_rules IS 'Configurable rules for routing payments to providers';

-- ===========================================================================
-- WEBHOOKS & EVENTS
-- ===========================================================================

-- Incoming webhook events from providers
CREATE TABLE webhook_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID NOT NULL REFERENCES providers(id) ON DELETE RESTRICT,
    provider_event_id VARCHAR(255) UNIQUE,
    event_type VARCHAR(100) NOT NULL,
    payload JSONB NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'received' CHECK (status IN ('received', 'processing', 'processed', 'failed')),
    processed_at TIMESTAMPTZ,
    retry_count INT NOT NULL DEFAULT 0,
    next_retry_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_webhook_events_provider_id ON webhook_events(provider_id);
CREATE INDEX idx_webhook_events_status ON webhook_events(status);
CREATE INDEX idx_webhook_events_created_at ON webhook_events(created_at);

COMMENT ON TABLE webhook_events IS 'Webhook events received from payment providers';

-- General event log for auditing and event sourcing
CREATE TABLE event_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    data JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_event_log_entity ON event_log(entity_type, entity_id);
CREATE INDEX idx_event_log_event_type ON event_log(event_type);
CREATE INDEX idx_event_log_created_at ON event_log(created_at);

COMMENT ON TABLE event_log IS 'Immutable event log for auditing and event replay';

-- ===========================================================================
-- SETTLEMENTS & RECONCILIATION
-- ===========================================================================

-- Provider settlements
CREATE TABLE settlements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID NOT NULL REFERENCES providers(id) ON DELETE RESTRICT,
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE RESTRICT,
    settlement_date DATE NOT NULL,
    amount BIGINT NOT NULL,
    currency VARCHAR(3) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    provider_reference VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_settlements_merchant_id ON settlements(merchant_id);
CREATE INDEX idx_settlements_provider_id ON settlements(provider_id);
CREATE INDEX idx_settlements_status ON settlements(status);
CREATE INDEX idx_settlements_date ON settlements(settlement_date);

COMMENT ON TABLE settlements IS 'Settlement batches received from providers';

-- Individual settlement line items
CREATE TABLE settlement_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    settlement_id UUID NOT NULL REFERENCES settlements(id) ON DELETE CASCADE,
    payment_id UUID REFERENCES payments(id),
    type VARCHAR(50) NOT NULL CHECK (type IN ('payment', 'refund', 'chargeback', 'fee', 'adjustment')),
    amount BIGINT NOT NULL,
    fee BIGINT NOT NULL DEFAULT 0,
    net BIGINT NOT NULL,
    currency VARCHAR(3) NOT NULL
);

CREATE INDEX idx_settlement_lines_settlement_id ON settlement_lines(settlement_id);
CREATE INDEX idx_settlement_lines_payment_id ON settlement_lines(payment_id);

COMMENT ON TABLE settlement_lines IS 'Individual line items within a settlement batch';

-- Reconciliation records
CREATE TABLE reconciliation_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    settlement_id UUID NOT NULL REFERENCES settlements(id) ON DELETE CASCADE,
    payment_id UUID REFERENCES payments(id),
    status VARCHAR(50) NOT NULL CHECK (status IN ('matched', 'unmatched', 'duplicate', 'partial_settlement', 'fee_mismatch', 'refund_mismatch', 'missing_transaction', 'unexpected_transaction')),
    payos_amount BIGINT,
    provider_amount BIGINT,
    difference BIGINT,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reconciliation_records_settlement_id ON reconciliation_records(settlement_id);
CREATE INDEX idx_reconciliation_records_payment_id ON reconciliation_records(payment_id);
CREATE INDEX idx_reconciliation_records_status ON reconciliation_records(status);

COMMENT ON TABLE reconciliation_records IS 'Results of reconciliation between PAYOS records and provider settlements';

-- ===========================================================================
-- RISK & FRAUD
-- ===========================================================================

-- Risk assessment events
CREATE TABLE risk_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_intent_id UUID NOT NULL REFERENCES payment_intents(id) ON DELETE CASCADE,
    risk_score DECIMAL(5, 4) NOT NULL CHECK (risk_score >= 0 AND risk_score <= 1),
    risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    signals JSONB NOT NULL DEFAULT '{}',
    decision VARCHAR(50) NOT NULL CHECK (decision IN ('allow', 'review', 'block', 'challenge')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_risk_events_payment_intent_id ON risk_events(payment_intent_id);
CREATE INDEX idx_risk_events_risk_level ON risk_events(risk_level);

COMMENT ON TABLE risk_events IS 'Risk assessment results for payment intents';

-- Fraud model decisions
CREATE TABLE fraud_decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    risk_event_id UUID NOT NULL REFERENCES risk_events(id) ON DELETE CASCADE,
    model_version VARCHAR(50) NOT NULL,
    score DECIMAL(5, 4) NOT NULL CHECK (score >= 0 AND score <= 1),
    recommendation VARCHAR(50) NOT NULL,
    factors JSONB NOT NULL DEFAULT '{}',
    overridden_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_fraud_decisions_risk_event_id ON fraud_decisions(risk_event_id);

COMMENT ON TABLE fraud_decisions IS 'ML model fraud detection decisions and manual overrides';

-- ===========================================================================
-- LEDGER (DOUBLE-ENTRY BOOKKEEPING)
-- ===========================================================================

-- Ledger accounts for double-entry bookkeeping
CREATE TABLE ledger_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id UUID NOT NULL REFERENCES merchants(id) ON DELETE RESTRICT,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('asset', 'liability', 'revenue', 'expense', 'equity')),
    currency VARCHAR(3) NOT NULL,
    balance BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(merchant_id, name, currency)
);

CREATE INDEX idx_ledger_accounts_merchant_id ON ledger_accounts(merchant_id);
CREATE INDEX idx_ledger_accounts_type ON ledger_accounts(type);

COMMENT ON TABLE ledger_accounts IS 'Double-entry ledger accounts for financial tracking';

-- Journal entries group related debits and credits
CREATE TABLE journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reference_type VARCHAR(100),
    reference_id UUID,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_journal_entries_reference ON journal_entries(reference_type, reference_id);

COMMENT ON TABLE journal_entries IS 'Journal entries grouping balanced debit/credit operations';

-- Individual journal lines (debits and credits)
CREATE TABLE journal_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    journal_entry_id UUID NOT NULL REFERENCES journal_entries(id) ON DELETE CASCADE,
    ledger_account_id UUID NOT NULL REFERENCES ledger_accounts(id) ON DELETE RESTRICT,
    amount BIGINT NOT NULL CHECK (amount > 0),
    type VARCHAR(10) NOT NULL CHECK (type IN ('debit', 'credit')),
    currency VARCHAR(3) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_journal_lines_journal_entry_id ON journal_lines(journal_entry_id);
CREATE INDEX idx_journal_lines_ledger_account_id ON journal_lines(ledger_account_id);

COMMENT ON TABLE journal_lines IS 'Individual debit/credit lines within a journal entry';

-- ===========================================================================
-- AUDIT
-- ===========================================================================

-- Audit log for tracking all changes
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    action VARCHAR(100) NOT NULL,
    old_value JSONB,
    new_value JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_log_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_log_user_id ON audit_log(user_id);
CREATE INDEX idx_audit_log_created_at ON audit_log(created_at);

COMMENT ON TABLE audit_log IS 'Comprehensive audit trail for all entity modifications';

COMMIT;
