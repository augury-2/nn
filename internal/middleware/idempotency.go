// Package middleware provides HTTP middleware for the PAYOS API server.
package middleware

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"time"

	"github.com/redis/go-redis/v9"
)

const (
	// IdempotencyKeyHeader is the header name for idempotency keys.
	IdempotencyKeyHeader = "Idempotency-Key"

	// DefaultIdempotencyTTL is the default time-to-live for cached responses.
	DefaultIdempotencyTTL = 24 * time.Hour

	// idempotencyPrefix is the Redis key prefix for idempotency entries.
	idempotencyPrefix = "idempotency:"
)

// CachedResponse represents a cached HTTP response for idempotent requests.
type CachedResponse struct {
	StatusCode int               `json:"status_code"`
	Headers    map[string]string `json:"headers"`
	Body       []byte            `json:"body"`
	BodyHash   string            `json:"body_hash"`
	CreatedAt  time.Time         `json:"created_at"`
}

// IdempotencyMiddleware provides HTTP-level idempotency using Redis.
type IdempotencyMiddleware struct {
	redis *redis.Client
	ttl   time.Duration
}

// NewIdempotencyMiddleware creates a new idempotency middleware instance.
func NewIdempotencyMiddleware(redisClient *redis.Client, ttl time.Duration) *IdempotencyMiddleware {
	if ttl == 0 {
		ttl = DefaultIdempotencyTTL
	}
	return &IdempotencyMiddleware{
		redis: redisClient,
		ttl:   ttl,
	}
}

// Middleware returns an HTTP handler that enforces idempotency for mutating requests.
func (m *IdempotencyMiddleware) Middleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		// Only enforce idempotency for mutating methods
		if r.Method != http.MethodPost && r.Method != http.MethodPut && r.Method != http.MethodPatch {
			next.ServeHTTP(w, r)
			return
		}

		idempotencyKey := r.Header.Get(IdempotencyKeyHeader)
		if idempotencyKey == "" {
			next.ServeHTTP(w, r)
			return
		}

		ctx := r.Context()
		cacheKey := idempotencyPrefix + idempotencyKey

		// Check for existing cached response
		cached, err := m.getCachedResponse(ctx, cacheKey)
		if err == nil && cached != nil {
			// Verify request body hash matches (detect conflicting requests with same key)
			body, _ := io.ReadAll(r.Body)
			r.Body = io.NopCloser(bytes.NewReader(body))

			bodyHash := hashBody(body)
			if cached.BodyHash != "" && cached.BodyHash != bodyHash {
				w.Header().Set("Content-Type", "application/json")
				w.WriteHeader(http.StatusConflict)
				_ = json.NewEncoder(w).Encode(map[string]string{
					"error":   "idempotency_conflict",
					"message": "Idempotency key used with different request parameters",
				})
				return
			}

			// Return cached response
			for key, val := range cached.Headers {
				w.Header().Set(key, val)
			}
			w.WriteHeader(cached.StatusCode)
			_, _ = w.Write(cached.Body)
			return
		}

		// Read and buffer the request body for hashing
		body, _ := io.ReadAll(r.Body)
		r.Body = io.NopCloser(bytes.NewReader(body))
		bodyHash := hashBody(body)

		// Lock the key to prevent concurrent processing
		lockKey := cacheKey + ":lock"
		locked, err := m.redis.SetNX(ctx, lockKey, "1", 30*time.Second).Result()
		if err != nil {
			// Redis is unavailable - fail open (like the rate limiter does).
			// Allow the request through rather than blocking all idempotent requests.
			next.ServeHTTP(w, r)
			return
		}
		if !locked {
			// Another request is actively processing with this key (Redis is healthy,
			// lock was taken by another process).
			w.Header().Set("Content-Type", "application/json")
			w.WriteHeader(http.StatusConflict)
			_ = json.NewEncoder(w).Encode(map[string]string{
				"error":   "idempotency_in_progress",
				"message": "Request with this idempotency key is already being processed",
			})
			return
		}
		defer m.redis.Del(ctx, lockKey)

		// Wrap the response writer to capture the response
		recorder := &responseRecorder{
			ResponseWriter: w,
			body:           &bytes.Buffer{},
			statusCode:     http.StatusOK,
		}

		// Process the request
		next.ServeHTTP(recorder, r)

		// Cache the response
		cachedResp := &CachedResponse{
			StatusCode: recorder.statusCode,
			Headers: map[string]string{
				"Content-Type": recorder.Header().Get("Content-Type"),
			},
			Body:      recorder.body.Bytes(),
			BodyHash:  bodyHash,
			CreatedAt: time.Now().UTC(),
		}

		_ = m.setCachedResponse(ctx, cacheKey, cachedResp)
	})
}

// getCachedResponse retrieves a cached response from Redis.
func (m *IdempotencyMiddleware) getCachedResponse(ctx context.Context, key string) (*CachedResponse, error) {
	data, err := m.redis.Get(ctx, key).Bytes()
	if err != nil {
		return nil, err
	}

	var cached CachedResponse
	if err := json.Unmarshal(data, &cached); err != nil {
		return nil, err
	}

	return &cached, nil
}

// setCachedResponse stores a response in Redis with TTL.
func (m *IdempotencyMiddleware) setCachedResponse(ctx context.Context, key string, resp *CachedResponse) error {
	data, err := json.Marshal(resp)
	if err != nil {
		return err
	}

	return m.redis.Set(ctx, key, data, m.ttl).Err()
}

// hashBody produces a SHA-256 hash of the request body for conflict detection.
func hashBody(body []byte) string {
	h := sha256.Sum256(body)
	return hex.EncodeToString(h[:])
}

// responseRecorder captures HTTP response data for caching.
type responseRecorder struct {
	http.ResponseWriter
	body       *bytes.Buffer
	statusCode int
	written    bool
}

func (r *responseRecorder) WriteHeader(statusCode int) {
	r.statusCode = statusCode
	r.written = true
	r.ResponseWriter.WriteHeader(statusCode)
}

func (r *responseRecorder) Write(b []byte) (int, error) {
	if !r.written {
		r.statusCode = http.StatusOK
		r.written = true
	}
	r.body.Write(b)
	return r.ResponseWriter.Write(b)
}
