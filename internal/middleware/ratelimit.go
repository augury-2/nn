package middleware

import (
	"context"
	"encoding/json"
	"net/http"
	"strconv"
	"time"

	"github.com/redis/go-redis/v9"
)

const (
	// rateLimitPrefix is the Redis key prefix for rate limiting.
	rateLimitPrefix = "ratelimit:"
)

// RateLimitConfig defines the configuration for rate limiting.
type RateLimitConfig struct {
	// RequestsPerWindow is the maximum number of requests allowed per window.
	RequestsPerWindow int

	// Window is the time window for rate limiting.
	Window time.Duration

	// KeyFunc extracts the rate limit key from the request (e.g., merchant ID, IP).
	KeyFunc func(r *http.Request) string
}

// RateLimitMiddleware implements token bucket rate limiting using Redis.
type RateLimitMiddleware struct {
	redis  *redis.Client
	config RateLimitConfig
}

// NewRateLimitMiddleware creates a new rate limiting middleware.
func NewRateLimitMiddleware(redisClient *redis.Client, config RateLimitConfig) *RateLimitMiddleware {
	if config.RequestsPerWindow <= 0 {
		config.RequestsPerWindow = 100
	}
	if config.Window == 0 {
		config.Window = time.Minute
	}
	if config.KeyFunc == nil {
		config.KeyFunc = defaultKeyFunc
	}

	return &RateLimitMiddleware{
		redis:  redisClient,
		config: config,
	}
}

// Middleware returns an HTTP handler that enforces rate limiting.
func (m *RateLimitMiddleware) Middleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx := r.Context()
		key := rateLimitPrefix + m.config.KeyFunc(r)

		allowed, remaining, resetAt, err := m.checkRateLimit(ctx, key)
		if err != nil {
			// On Redis error, allow the request through (fail open)
			next.ServeHTTP(w, r)
			return
		}

		// Set rate limit headers
		w.Header().Set("X-RateLimit-Limit", strconv.Itoa(m.config.RequestsPerWindow))
		w.Header().Set("X-RateLimit-Remaining", strconv.Itoa(remaining))
		w.Header().Set("X-RateLimit-Reset", strconv.FormatInt(resetAt, 10))

		if !allowed {
			w.Header().Set("Retry-After", strconv.FormatInt(resetAt-time.Now().Unix(), 10))
			w.Header().Set("Content-Type", "application/json")
			w.WriteHeader(http.StatusTooManyRequests)
			_ = json.NewEncoder(w).Encode(map[string]interface{}{
				"error":   "rate_limit_exceeded",
				"message": "Too many requests. Please retry after the reset time.",
				"retry_after": resetAt - time.Now().Unix(),
			})
			return
		}

		next.ServeHTTP(w, r)
	})
}

// checkRateLimit checks and increments the rate limit counter.
// Returns whether the request is allowed, remaining requests, and the reset timestamp.
func (m *RateLimitMiddleware) checkRateLimit(ctx context.Context, key string) (bool, int, int64, error) {
	now := time.Now()
	windowEnd := now.Truncate(m.config.Window).Add(m.config.Window)
	ttl := time.Until(windowEnd)

	// Use Redis INCR with expiry for atomic counter
	pipe := m.redis.Pipeline()
	incrCmd := pipe.Incr(ctx, key)
	pipe.Expire(ctx, key, ttl)
	_, err := pipe.Exec(ctx)
	if err != nil {
		return true, m.config.RequestsPerWindow, windowEnd.Unix(), err
	}

	count := int(incrCmd.Val())
	remaining := m.config.RequestsPerWindow - count
	if remaining < 0 {
		remaining = 0
	}

	allowed := count <= m.config.RequestsPerWindow
	return allowed, remaining, windowEnd.Unix(), nil
}

// defaultKeyFunc extracts the client identifier for rate limiting.
// Uses merchant ID from context if available, otherwise falls back to IP.
func defaultKeyFunc(r *http.Request) string {
	// Try to use merchant context for per-merchant rate limiting
	mc, ok := GetMerchantContext(r.Context())
	if ok {
		return "merchant:" + mc.MerchantID.String()
	}

	// Fall back to IP-based rate limiting
	ip := r.Header.Get("X-Forwarded-For")
	if ip == "" {
		ip = r.RemoteAddr
	}
	return "ip:" + ip
}
