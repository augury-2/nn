package store

import (
	"context"
	"encoding/json"
	"fmt"
	"time"

	"github.com/redis/go-redis/v9"
)

// RedisConfig holds configuration for the Redis connection.
type RedisConfig struct {
	Host     string
	Port     int
	Password string
	DB       int
}

// Addr returns the Redis address string.
func (c RedisConfig) Addr() string {
	return fmt.Sprintf("%s:%d", c.Host, c.Port)
}

// RedisStore provides Redis-based storage for idempotency keys, rate limiting, and caching.
type RedisStore struct {
	client *redis.Client
}

// NewRedisStore creates a new Redis store.
func NewRedisStore(client *redis.Client) *RedisStore {
	return &RedisStore{
		client: client,
	}
}

// NewRedisClient creates a new Redis client from configuration.
func NewRedisClient(cfg RedisConfig) *redis.Client {
	return redis.NewClient(&redis.Options{
		Addr:     cfg.Addr(),
		Password: cfg.Password,
		DB:       cfg.DB,
	})
}

// Client returns the underlying Redis client.
func (s *RedisStore) Client() *redis.Client {
	return s.client
}

// --- Idempotency Key Operations ---

const idempotencyKeyPrefix = "idempotency:"

// SetIdempotencyKey stores an idempotency key with the given value and TTL.
func (s *RedisStore) SetIdempotencyKey(ctx context.Context, key string, value interface{}, ttl time.Duration) error {
	data, err := json.Marshal(value)
	if err != nil {
		return fmt.Errorf("failed to marshal idempotency value: %w", err)
	}

	return s.client.Set(ctx, idempotencyKeyPrefix+key, data, ttl).Err()
}

// GetIdempotencyKey retrieves the value associated with an idempotency key.
func (s *RedisStore) GetIdempotencyKey(ctx context.Context, key string, dest interface{}) error {
	data, err := s.client.Get(ctx, idempotencyKeyPrefix+key).Bytes()
	if err != nil {
		return err
	}

	return json.Unmarshal(data, dest)
}

// DeleteIdempotencyKey removes an idempotency key.
func (s *RedisStore) DeleteIdempotencyKey(ctx context.Context, key string) error {
	return s.client.Del(ctx, idempotencyKeyPrefix+key).Err()
}

// --- Rate Limiting Operations ---

const rateLimitKeyPrefix = "ratelimit:"

// IncrementRateLimit atomically increments a rate limit counter and sets expiry.
func (s *RedisStore) IncrementRateLimit(ctx context.Context, key string, window time.Duration) (int64, error) {
	fullKey := rateLimitKeyPrefix + key

	pipe := s.client.Pipeline()
	incrCmd := pipe.Incr(ctx, fullKey)
	pipe.Expire(ctx, fullKey, window)
	_, err := pipe.Exec(ctx)
	if err != nil {
		return 0, err
	}

	return incrCmd.Val(), nil
}

// GetRateLimitCount retrieves the current count for a rate limit key.
func (s *RedisStore) GetRateLimitCount(ctx context.Context, key string) (int64, error) {
	val, err := s.client.Get(ctx, rateLimitKeyPrefix+key).Int64()
	if err == redis.Nil {
		return 0, nil
	}
	return val, err
}

// --- Cache Operations ---

const cacheKeyPrefix = "cache:"

// CacheSet stores a value in cache with TTL.
func (s *RedisStore) CacheSet(ctx context.Context, key string, value interface{}, ttl time.Duration) error {
	data, err := json.Marshal(value)
	if err != nil {
		return fmt.Errorf("failed to marshal cache value: %w", err)
	}

	return s.client.Set(ctx, cacheKeyPrefix+key, data, ttl).Err()
}

// CacheGet retrieves a value from cache.
func (s *RedisStore) CacheGet(ctx context.Context, key string, dest interface{}) error {
	data, err := s.client.Get(ctx, cacheKeyPrefix+key).Bytes()
	if err != nil {
		return err
	}

	return json.Unmarshal(data, dest)
}

// CacheDelete removes a value from cache.
func (s *RedisStore) CacheDelete(ctx context.Context, key string) error {
	return s.client.Del(ctx, cacheKeyPrefix+key).Err()
}

// --- Lock Operations ---

const lockKeyPrefix = "lock:"

// AcquireLock attempts to acquire a distributed lock with the given TTL.
func (s *RedisStore) AcquireLock(ctx context.Context, key string, ttl time.Duration) (bool, error) {
	return s.client.SetNX(ctx, lockKeyPrefix+key, "locked", ttl).Result()
}

// ReleaseLock releases a distributed lock.
func (s *RedisStore) ReleaseLock(ctx context.Context, key string) error {
	return s.client.Del(ctx, lockKeyPrefix+key).Err()
}

// --- Health Check ---

// Ping checks Redis connectivity.
func (s *RedisStore) Ping(ctx context.Context) error {
	return s.client.Ping(ctx).Err()
}
