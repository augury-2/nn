package main

import (
	"context"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/augury-2/nn/cmd/api/handlers"
	"github.com/augury-2/nn/internal/middleware"
	"github.com/augury-2/nn/internal/provider"
	"github.com/augury-2/nn/internal/provider/razorpay"
	"github.com/augury-2/nn/internal/provider/stripe"
	"github.com/augury-2/nn/internal/routing"
	"github.com/augury-2/nn/internal/store"
	"github.com/augury-2/nn/internal/webhook"
	"github.com/go-chi/chi/v5"
	chimiddleware "github.com/go-chi/chi/v5/middleware"
	"github.com/google/uuid"
	"github.com/redis/go-redis/v9"
)

func main() {
	// Configuration from environment
	port := getEnv("APP_PORT", "8080")
	redisAddr := getEnv("REDIS_ADDR", "localhost:6379")
	redisPassword := getEnv("REDIS_PASSWORD", "")

	// Initialize Redis client
	redisClient := redis.NewClient(&redis.Options{
		Addr:     redisAddr,
		Password: redisPassword,
		DB:       0,
	})

	// Initialize stores
	memStore := store.NewInMemoryStore()
	redisStore := store.NewRedisStore(redisClient)
	_ = redisStore // Used by middleware

	// Initialize provider registry
	registry := provider.NewRegistry()

	// Register providers (configured via environment variables)
	stripeAdapter := stripe.New(stripe.Config{
		APIKey:        getEnv("STRIPE_API_KEY", ""),
		WebhookSecret: getEnv("STRIPE_WEBHOOK_SECRET", ""),
	})
	_ = registry.Register(stripeAdapter)

	razorpayAdapter := razorpay.New(razorpay.Config{
		KeyID:         getEnv("RAZORPAY_KEY_ID", ""),
		KeySecret:     getEnv("RAZORPAY_KEY_SECRET", ""),
		WebhookSecret: getEnv("RAZORPAY_WEBHOOK_SECRET", ""),
	})
	_ = registry.Register(razorpayAdapter)

	// Initialize routing engine
	routingEngine := routing.NewEngine(registry)

	// Initialize webhook processor
	webhookProcessor := webhook.NewProcessor(memStore, nil, 3)
	webhookHandler := webhook.NewHandler(registry, memStore, webhookProcessor)

	// Initialize HTTP handlers
	paymentIntentHandler := handlers.NewPaymentIntentHandler(memStore)
	paymentHandler := handlers.NewPaymentHandler(memStore, routingEngine, registry)
	refundHandler := handlers.NewRefundHandler(memStore)
	providerHandler := handlers.NewProviderHandler(registry)
	routingHandler := handlers.NewRoutingHandler(memStore)
	webhookHTTPHandler := handlers.NewWebhookHandler(webhookHandler)

	// Initialize middleware
	idempotencyMW := middleware.NewIdempotencyMiddleware(redisClient, 24*time.Hour)
	rateLimitMW := middleware.NewRateLimitMiddleware(redisClient, middleware.RateLimitConfig{
		RequestsPerWindow: 1000,
		Window:            time.Minute,
	})

	// Build router
	r := chi.NewRouter()

	// Global middleware
	r.Use(chimiddleware.RequestID)
	r.Use(chimiddleware.RealIP)
	r.Use(chimiddleware.Logger)
	r.Use(chimiddleware.Recoverer)
	r.Use(chimiddleware.Timeout(60 * time.Second))

	// Health check (no auth required)
	r.Get("/health", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte(`{"status":"healthy","service":"payos-api"}`))
	})

	r.Get("/", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte(`{"service":"payos-api","version":"0.1.0"}`))
	})

	// Webhook endpoints (no API key auth, signature verified per-provider)
	r.Post("/v1/webhooks/{provider}", webhookHTTPHandler.Receive)

	// API v1 routes (with authentication)
	r.Route("/v1", func(r chi.Router) {
		// Select API key validator based on environment.
		// The devAPIKeyValidator is only allowed in development mode.
		// In production, use a real validator that performs key lookups.
		var validator middleware.APIKeyValidator
		if getEnv("APP_ENV", "development") == "development" {
			validator = &devAPIKeyValidator{}
		} else {
			validator = &productionAPIKeyValidator{}
		}
		authMW := middleware.NewAuthMiddleware(validator)
		r.Use(authMW.Middleware)

		// Rate limiting runs after auth so that GetMerchantContext can extract
		// the authenticated merchant for per-merchant rate limiting.
		r.Use(rateLimitMW.Middleware)

		// Idempotency middleware for mutating operations
		r.Use(idempotencyMW.Middleware)

		// Payment Intent endpoints
		r.Post("/payment-intents", paymentIntentHandler.Create)
		r.Get("/payment-intents/{id}", paymentIntentHandler.Get)

		// Payment endpoints
		r.Post("/payments/{id}/confirm", paymentHandler.Confirm)
		r.Post("/payments/{id}/capture", paymentHandler.Capture)

		// Refund endpoints
		r.Post("/refunds", refundHandler.Create)
		r.Get("/refunds/{id}", refundHandler.Get)

		// Provider endpoints
		r.Get("/providers", providerHandler.List)
		r.Get("/providers/{id}/health", providerHandler.Health)

		// Routing endpoints
		r.Post("/routing-rules", routingHandler.CreateRule)
		r.Get("/routing-decisions", routingHandler.GetDecisions)
	})

	// Create HTTP server
	srv := &http.Server{
		Addr:         ":" + port,
		Handler:      r,
		ReadTimeout:  15 * time.Second,
		WriteTimeout: 30 * time.Second,
		IdleTimeout:  60 * time.Second,
	}

	// Start server in a goroutine
	go func() {
		log.Printf("PAYOS API server starting on :%s", port)
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("Server failed to start: %v", err)
		}
	}()

	// Graceful shutdown
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	log.Println("PAYOS API server shutting down...")

	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	if err := srv.Shutdown(ctx); err != nil {
		log.Fatalf("Server forced to shutdown: %v", err)
	}

	// Close connections
	_ = redisClient.Close()

	log.Println("PAYOS API server stopped")
}

// devAPIKeyValidator is a development-mode API key validator.
// It accepts any non-empty bearer token and returns a hardcoded merchant context.
// This validator MUST only be used when APP_ENV=development.
type devAPIKeyValidator struct{}

func (v *devAPIKeyValidator) ValidateKey(_ context.Context, keyHash string) (*middleware.MerchantContext, error) {
	if keyHash == "" {
		return nil, fmt.Errorf("empty key")
	}

	return &middleware.MerchantContext{
		MerchantID: uuid.MustParse("00000000-0000-0000-0000-000000000001"),
		KeyID:      uuid.MustParse("00000000-0000-0000-0000-000000000002"),
		Scopes:     []string{"payments:read", "payments:write", "refunds:read", "refunds:write"},
	}, nil
}

// productionAPIKeyValidator enforces real API key validation.
// It rejects all requests until a real key lookup implementation is provided,
// preventing accidental deployment with development-mode authentication.
type productionAPIKeyValidator struct{}

func (v *productionAPIKeyValidator) ValidateKey(_ context.Context, _ string) (*middleware.MerchantContext, error) {
	// TODO: Implement real API key lookup against the database.
	// Until a real implementation is provided, reject all requests to prevent
	// running in production without proper authentication.
	return nil, fmt.Errorf("production API key validation not yet implemented: configure a real key store")
}

func getEnv(key, defaultValue string) string {
	if val := os.Getenv(key); val != "" {
		return val
	}
	return defaultValue
}
