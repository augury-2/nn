package middleware

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"strings"

	"github.com/google/uuid"
)

// contextKey is a private type for context keys to avoid collisions.
type contextKey string

const (
	// MerchantContextKey is the context key for the authenticated merchant.
	MerchantContextKey contextKey = "merchant"

	// APIKeyContextKey is the context key for the authenticated API key.
	APIKeyContextKey contextKey = "api_key"

	// AuthorizationHeader is the HTTP header used for API key authentication.
	AuthorizationHeader = "Authorization"

	// APIKeyPrefix is the expected prefix for API keys.
	APIKeyPrefix = "Bearer "
)

// MerchantContext contains the authenticated merchant information.
type MerchantContext struct {
	MerchantID uuid.UUID `json:"merchant_id"`
	KeyID      uuid.UUID `json:"key_id"`
	Scopes     []string  `json:"scopes"`
}

// APIKeyValidator defines the interface for validating API keys.
type APIKeyValidator interface {
	// ValidateKey validates an API key and returns the associated merchant context.
	ValidateKey(ctx context.Context, keyHash string) (*MerchantContext, error)
}

// AuthMiddleware provides API key authentication.
type AuthMiddleware struct {
	validator APIKeyValidator
}

// NewAuthMiddleware creates a new auth middleware instance.
func NewAuthMiddleware(validator APIKeyValidator) *AuthMiddleware {
	return &AuthMiddleware{
		validator: validator,
	}
}

// Middleware returns an HTTP handler that validates API key authentication.
func (m *AuthMiddleware) Middleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		authHeader := r.Header.Get(AuthorizationHeader)
		if authHeader == "" {
			writeAuthError(w, http.StatusUnauthorized, "missing_auth", "Authorization header is required")
			return
		}

		if !strings.HasPrefix(authHeader, APIKeyPrefix) {
			writeAuthError(w, http.StatusUnauthorized, "invalid_auth", "Authorization header must use Bearer scheme")
			return
		}

		apiKey := strings.TrimPrefix(authHeader, APIKeyPrefix)
		if apiKey == "" {
			writeAuthError(w, http.StatusUnauthorized, "invalid_auth", "API key is empty")
			return
		}

		// Hash the key for lookup (keys are stored hashed)
		keyHash := HashAPIKey(apiKey)

		// Validate the key
		merchantCtx, err := m.validator.ValidateKey(r.Context(), keyHash)
		if err != nil {
			writeAuthError(w, http.StatusUnauthorized, "invalid_key", "Invalid or expired API key")
			return
		}

		// Add merchant context to the request context
		ctx := context.WithValue(r.Context(), MerchantContextKey, merchantCtx)
		ctx = context.WithValue(ctx, APIKeyContextKey, keyHash)

		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

// HashAPIKey produces a SHA-256 hash of an API key for secure storage and lookup.
func HashAPIKey(key string) string {
	h := sha256.Sum256([]byte(key))
	return hex.EncodeToString(h[:])
}

// GetMerchantContext extracts the merchant context from the request context.
func GetMerchantContext(ctx context.Context) (*MerchantContext, bool) {
	mc, ok := ctx.Value(MerchantContextKey).(*MerchantContext)
	return mc, ok
}

// writeAuthError writes an authentication error response.
func writeAuthError(w http.ResponseWriter, statusCode int, code, message string) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(statusCode)
	_ = json.NewEncoder(w).Encode(map[string]string{
		"error":   code,
		"message": message,
	})
}
