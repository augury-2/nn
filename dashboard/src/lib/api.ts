import type {
  PaymentIntent,
  Payment,
  Provider,
  RoutingRule,
  RoutingDecision,
  Settlement,
  ReconciliationRecord,
  PaginatedResponse,
  ApiError,
} from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080/v1";

class ApiClientError extends Error {
  constructor(
    public statusCode: number,
    public apiError: ApiError
  ) {
    super(apiError.message);
    this.name = "ApiClientError";
  }
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;

  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error: ApiError = await response.json().catch(() => ({
      code: "UNKNOWN",
      message: `HTTP ${response.status}: ${response.statusText}`,
    }));
    throw new ApiClientError(response.status, error);
  }

  return response.json();
}

export const apiClient = {
  // Payment Intents
  getPaymentIntents(params?: {
    page?: number;
    per_page?: number;
    status?: string;
    currency?: string;
  }): Promise<PaginatedResponse<PaymentIntent>> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set("page", String(params.page));
    if (params?.per_page)
      searchParams.set("per_page", String(params.per_page));
    if (params?.status) searchParams.set("status", params.status);
    if (params?.currency) searchParams.set("currency", params.currency);
    const query = searchParams.toString();
    return request(`/payment-intents${query ? `?${query}` : ""}`);
  },

  getPaymentIntent(id: string): Promise<PaymentIntent> {
    return request(`/payment-intents/${id}`);
  },

  // Payments
  getPayments(params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }): Promise<PaginatedResponse<Payment>> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set("page", String(params.page));
    if (params?.per_page)
      searchParams.set("per_page", String(params.per_page));
    if (params?.status) searchParams.set("status", params.status);
    const query = searchParams.toString();
    return request(`/payments${query ? `?${query}` : ""}`);
  },

  // Providers
  getProviders(): Promise<Provider[]> {
    return request("/providers");
  },

  getProviderHealth(id: string): Promise<Provider> {
    return request(`/providers/${id}`);
  },

  // Routing
  getRoutingRules(): Promise<RoutingRule[]> {
    return request("/routing-rules");
  },

  getRoutingDecisions(params?: {
    page?: number;
    per_page?: number;
  }): Promise<PaginatedResponse<RoutingDecision>> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set("page", String(params.page));
    if (params?.per_page)
      searchParams.set("per_page", String(params.per_page));
    const query = searchParams.toString();
    return request(`/routing-decisions${query ? `?${query}` : ""}`);
  },

  createRoutingRule(
    rule: Omit<RoutingRule, "id" | "created_at">
  ): Promise<RoutingRule> {
    return request("/routing-rules", {
      method: "POST",
      body: JSON.stringify(rule),
    });
  },

  // Settlements
  getSettlements(params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }): Promise<PaginatedResponse<Settlement>> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set("page", String(params.page));
    if (params?.per_page)
      searchParams.set("per_page", String(params.per_page));
    if (params?.status) searchParams.set("status", params.status);
    const query = searchParams.toString();
    return request(`/settlements${query ? `?${query}` : ""}`);
  },

  // Reconciliation
  getReconciliationRecords(params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }): Promise<PaginatedResponse<ReconciliationRecord>> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set("page", String(params.page));
    if (params?.per_page)
      searchParams.set("per_page", String(params.per_page));
    if (params?.status) searchParams.set("status", params.status);
    const query = searchParams.toString();
    return request(`/reconciliation${query ? `?${query}` : ""}`);
  },

  // Refunds
  getRefunds(paymentId: string): Promise<PaginatedResponse<Payment>> {
    return request(`/refunds?payment_id=${paymentId}`);
  },
};

export { ApiClientError };
export default apiClient;
