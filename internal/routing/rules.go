package routing

import (
	"strings"

	"github.com/augury-2/nn/internal/domain"
	"github.com/shopspring/decimal"
)

// evaluateConditions checks if all conditions of a rule are satisfied by the payment intent.
func evaluateConditions(conditions []domain.RuleCondition, intent *domain.PaymentIntent) bool {
	for _, cond := range conditions {
		if !evaluateCondition(cond, intent) {
			return false
		}
	}
	return true
}

// evaluateCondition checks a single condition against the payment intent.
func evaluateCondition(cond domain.RuleCondition, intent *domain.PaymentIntent) bool {
	switch cond.Field {
	case "currency":
		return evaluateStringCondition(cond.Operator, strings.ToUpper(intent.Currency), strings.ToUpper(cond.Value))

	case "amount":
		return evaluateAmountCondition(cond.Operator, intent.Amount, cond.Value)

	case "country":
		country := intent.Metadata["country"]
		return evaluateStringCondition(cond.Operator, strings.ToUpper(country), strings.ToUpper(cond.Value))

	case "payment_method_type":
		pmType := intent.Metadata["payment_method_type"]
		return evaluateStringCondition(cond.Operator, pmType, cond.Value)

	case "merchant_id":
		return evaluateStringCondition(cond.Operator, intent.MerchantID.String(), cond.Value)

	default:
		// Unknown field - check metadata
		val, exists := intent.Metadata[cond.Field]
		if !exists {
			return false
		}
		return evaluateStringCondition(cond.Operator, val, cond.Value)
	}
}

// evaluateStringCondition evaluates a string comparison.
func evaluateStringCondition(operator, actual, expected string) bool {
	switch operator {
	case "eq", "equals", "==":
		return actual == expected
	case "neq", "not_equals", "!=":
		return actual != expected
	case "in":
		values := strings.Split(expected, ",")
		for _, v := range values {
			if strings.TrimSpace(v) == actual {
				return true
			}
		}
		return false
	case "not_in":
		values := strings.Split(expected, ",")
		for _, v := range values {
			if strings.TrimSpace(v) == actual {
				return false
			}
		}
		return true
	case "contains":
		return strings.Contains(actual, expected)
	default:
		return false
	}
}

// evaluateAmountCondition evaluates an amount comparison.
func evaluateAmountCondition(operator string, amount decimal.Decimal, value string) bool {
	threshold, err := decimal.NewFromString(value)
	if err != nil {
		return false
	}

	switch operator {
	case "gt", ">":
		return amount.GreaterThan(threshold)
	case "gte", ">=":
		return amount.GreaterThanOrEqual(threshold)
	case "lt", "<":
		return amount.LessThan(threshold)
	case "lte", "<=":
		return amount.LessThanOrEqual(threshold)
	case "eq", "==":
		return amount.Equal(threshold)
	case "between":
		parts := strings.Split(value, ",")
		if len(parts) != 2 {
			return false
		}
		low, err1 := decimal.NewFromString(strings.TrimSpace(parts[0]))
		high, err2 := decimal.NewFromString(strings.TrimSpace(parts[1]))
		if err1 != nil || err2 != nil {
			return false
		}
		return amount.GreaterThanOrEqual(low) && amount.LessThanOrEqual(high)
	default:
		return false
	}
}

// RuleBuilder provides a fluent API for building routing rules.
type RuleBuilder struct {
	rule domain.RoutingRule
}

// NewRuleBuilder creates a new RuleBuilder.
func NewRuleBuilder(name string) *RuleBuilder {
	return &RuleBuilder{
		rule: domain.RoutingRule{
			Name:     name,
			IsActive: true,
		},
	}
}

// WithPriority sets the rule priority.
func (b *RuleBuilder) WithPriority(priority int) *RuleBuilder {
	b.rule.Priority = priority
	return b
}

// WithType sets the rule type.
func (b *RuleBuilder) WithType(ruleType domain.RoutingRuleType) *RuleBuilder {
	b.rule.Type = ruleType
	return b
}

// WhereCurrency adds a currency condition.
func (b *RuleBuilder) WhereCurrency(operator, value string) *RuleBuilder {
	b.rule.Conditions = append(b.rule.Conditions, domain.RuleCondition{
		Field:    "currency",
		Operator: operator,
		Value:    value,
	})
	return b
}

// WhereAmount adds an amount condition.
func (b *RuleBuilder) WhereAmount(operator string, value decimal.Decimal) *RuleBuilder {
	b.rule.Conditions = append(b.rule.Conditions, domain.RuleCondition{
		Field:    "amount",
		Operator: operator,
		Value:    value.String(),
	})
	return b
}

// WhereCountry adds a country condition.
func (b *RuleBuilder) WhereCountry(operator, value string) *RuleBuilder {
	b.rule.Conditions = append(b.rule.Conditions, domain.RuleCondition{
		Field:    "country",
		Operator: operator,
		Value:    value,
	})
	return b
}

// RouteToProvider sets a direct route action.
func (b *RuleBuilder) RouteToProvider(providerID string) *RuleBuilder {
	b.rule.Action = domain.RuleAction{
		Type:       "direct",
		ProviderID: providerID,
	}
	return b
}

// RouteWithWeights sets a weighted distribution action.
func (b *RuleBuilder) RouteWithWeights(providers []domain.WeightedProvider) *RuleBuilder {
	b.rule.Action = domain.RuleAction{
		Type:      "weighted",
		Providers: providers,
	}
	return b
}

// RouteWithFallbacks sets a priority list with fallbacks.
func (b *RuleBuilder) RouteWithFallbacks(providers []string) *RuleBuilder {
	b.rule.Action = domain.RuleAction{
		Type:      "priority",
		Fallbacks: providers,
	}
	return b
}

// Build returns the constructed routing rule.
func (b *RuleBuilder) Build() domain.RoutingRule {
	return b.rule
}
