// Package ledger implements a double-entry bookkeeping system for payment operations.
package ledger

// AccountType represents the classification of a ledger account.
type AccountType string

const (
	// AccountTypeAsset represents accounts that track resources owned.
	AccountTypeAsset AccountType = "asset"

	// AccountTypeLiability represents accounts that track obligations owed.
	AccountTypeLiability AccountType = "liability"

	// AccountTypeRevenue represents accounts that track income earned.
	AccountTypeRevenue AccountType = "revenue"

	// AccountTypeExpense represents accounts that track costs incurred.
	AccountTypeExpense AccountType = "expense"

	// AccountTypeEquity represents accounts that track owner's equity.
	AccountTypeEquity AccountType = "equity"
)

// Standard account names for payment operations.
const (
	// MerchantReceivable tracks amounts owed to the platform from payment processing.
	MerchantReceivable = "merchant_receivable"

	// MerchantPayable tracks amounts the platform owes to merchants after settlement.
	MerchantPayable = "merchant_payable"

	// ProviderSettlement tracks amounts expected from providers in settlement.
	ProviderSettlement = "provider_settlement"

	// FeeRevenue tracks platform fees earned on transactions.
	FeeRevenue = "fee_revenue"

	// RefundLiability tracks pending refund obligations.
	RefundLiability = "refund_liability"

	// DisputeReserve tracks funds held for active disputes and chargebacks.
	DisputeReserve = "dispute_reserve"
)

// StandardAccountDefinition describes a standard account in the chart of accounts.
type StandardAccountDefinition struct {
	Name        string
	Type        AccountType
	Description string
}

// ChartOfAccounts returns the standard chart of accounts for payment operations.
// Each merchant gets these accounts provisioned per currency.
func ChartOfAccounts() []StandardAccountDefinition {
	return []StandardAccountDefinition{
		{
			Name:        MerchantReceivable,
			Type:        AccountTypeAsset,
			Description: "Amounts receivable from payment processing before settlement",
		},
		{
			Name:        MerchantPayable,
			Type:        AccountTypeLiability,
			Description: "Amounts owed to merchants pending payout",
		},
		{
			Name:        ProviderSettlement,
			Type:        AccountTypeAsset,
			Description: "Amounts expected from payment providers in settlement batches",
		},
		{
			Name:        FeeRevenue,
			Type:        AccountTypeRevenue,
			Description: "Platform transaction fees earned on payment processing",
		},
		{
			Name:        RefundLiability,
			Type:        AccountTypeLiability,
			Description: "Pending refund obligations to be returned to customers",
		},
		{
			Name:        DisputeReserve,
			Type:        AccountTypeLiability,
			Description: "Funds reserved for active disputes and potential chargebacks",
		},
	}
}

// AccountTypeForName returns the standard account type for a given account name.
func AccountTypeForName(name string) AccountType {
	for _, acct := range ChartOfAccounts() {
		if acct.Name == name {
			return acct.Type
		}
	}
	return AccountTypeAsset // default
}
