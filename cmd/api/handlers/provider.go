package handlers

import (
	"net/http"

	"github.com/augury-2/nn/internal/provider"
	"github.com/go-chi/chi/v5"
)

// ProviderHandler handles HTTP requests for provider management.
type ProviderHandler struct {
	registry *provider.Registry
}

// NewProviderHandler creates a new ProviderHandler.
func NewProviderHandler(registry *provider.Registry) *ProviderHandler {
	return &ProviderHandler{
		registry: registry,
	}
}

// ProviderResponse represents the API response for a provider.
type ProviderResponse struct {
	Name      string `json:"name"`
	IsHealthy bool   `json:"is_healthy"`
}

// ProviderHealthResponse represents the health check response for a provider.
type ProviderHealthResponse struct {
	Provider  string `json:"provider"`
	IsHealthy bool   `json:"is_healthy"`
	Latency   string `json:"latency"`
	Message   string `json:"message"`
	CheckedAt string `json:"checked_at"`
}

// List handles GET /v1/providers
func (h *ProviderHandler) List(w http.ResponseWriter, r *http.Request) {
	providers := h.registry.List()

	responses := make([]ProviderResponse, 0, len(providers))
	for _, p := range providers {
		responses = append(responses, ProviderResponse{
			Name:      p.Name(),
			IsHealthy: true,
		})
	}

	writeJSON(w, http.StatusOK, map[string]interface{}{
		"providers": responses,
		"total":     len(responses),
	})
}

// Health handles GET /v1/providers/{id}/health
func (h *ProviderHandler) Health(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	providerID := chi.URLParam(r, "id")
	if providerID == "" {
		writeJSON(w, http.StatusBadRequest, ErrorResponse{
			Error:   "validation_error",
			Message: "provider id is required",
		})
		return
	}

	p, err := h.registry.Get(providerID)
	if err != nil {
		writeJSON(w, http.StatusNotFound, ErrorResponse{
			Error:   "not_found",
			Message: "Provider not found",
		})
		return
	}

	health, err := p.HealthCheck(ctx)
	if err != nil {
		writeJSON(w, http.StatusServiceUnavailable, ProviderHealthResponse{
			Provider:  providerID,
			IsHealthy: false,
			Message:   err.Error(),
		})
		return
	}

	writeJSON(w, http.StatusOK, ProviderHealthResponse{
		Provider:  health.Provider,
		IsHealthy: health.IsHealthy,
		Latency:   health.Latency.String(),
		Message:   health.Message,
		CheckedAt: health.CheckedAt.String(),
	})
}
