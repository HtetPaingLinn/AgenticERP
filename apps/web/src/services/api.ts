// API service functions to connect frontend to FastAPI backend

import type {
  Customer,
  CustomerStats,
  Product,
  ProductInventory,
  ProductStats,
  Order,
  SalesStats,
  TopProduct,
  DashboardSummary,
  GmailScanResponse,
} from '@/types/api';

// Use 127.0.0.1 instead of localhost to avoid IPv6 (::1) connection issues
const API_BASE_URL = process.env.NEXT_PUBLIC_FASTAPI_URL || 'http://127.0.0.1:8000';

// Generic API request function
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const defaultOptions: RequestInit = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  };

  try {
    const response = await fetch(url, defaultOptions);
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ error: 'Request failed' }));
      throw new Error(errorData.error || `HTTP ${response.status}: ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error(`API request failed for ${endpoint}:`, error);
    throw error;
  }
}

// Customer API functions
export const customerAPI = {
  getAll: (params?: {
    status?: string;
    search?: string;
    limit?: number;
    offset?: number;
  }) => {
    const searchParams = new URLSearchParams();
    if (params?.status) searchParams.append('status', params.status);
    if (params?.search) searchParams.append('search', params.search);
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.offset) searchParams.append('offset', params.offset.toString());
    
    const query = searchParams.toString();
    return apiRequest<Customer[]>(`/customers/${query ? `?${query}` : ''}`);
  },

  getById: (id: number) => 
    apiRequest<Customer>(`/customers/${id}`),

  create: (customerData: Partial<Customer>) =>
    apiRequest<Customer>('/customers/', {
      method: 'POST',
      body: JSON.stringify(customerData),
    }),

  update: (id: number, customerData: Partial<Customer>) =>
    apiRequest<Customer>(`/customers/${id}`, {
      method: 'PUT',
      body: JSON.stringify(customerData),
    }),

  delete: (id: number) =>
    apiRequest<{ success: boolean }>(`/customers/${id}`, {
      method: 'DELETE',
    }),

  getStats: () =>
    apiRequest<CustomerStats>('/customers/stats/summary'),

  getOrders: (customerId: number) =>
    apiRequest<Order[]>(`/customers/${customerId}/orders`),
};

// Product API functions
export const productAPI = {
  getAll: (params?: {
    category?: string;
    search?: string;
    min_price?: number;
    max_price?: number;
    limit?: number;
    offset?: number;
  }) => {
    const searchParams = new URLSearchParams();
    if (params?.category) searchParams.append('category', params.category);
    if (params?.search) searchParams.append('search', params.search);
    if (params?.min_price) searchParams.append('min_price', params.min_price.toString());
    if (params?.max_price) searchParams.append('max_price', params.max_price.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.offset) searchParams.append('offset', params.offset.toString());
    
    const query = searchParams.toString();
    return apiRequest<Product[]>(`/products/${query ? `?${query}` : ''}`);
  },

  getById: (id: number) =>
    apiRequest<Product>(`/products/${id}`),

  create: (productData: Partial<Product>) =>
    apiRequest<Product>('/products/', {
      method: 'POST',
      body: JSON.stringify(productData),
    }),

  update: (id: number, productData: Partial<Product>) =>
    apiRequest<Product>(`/products/${id}`, {
      method: 'PUT',
      body: JSON.stringify(productData),
    }),

  delete: (id: number) =>
    apiRequest<{ success: boolean }>(`/products/${id}`, {
      method: 'DELETE',
    }),

  getInventory: (productId: number) =>
    apiRequest<ProductInventory>(`/products/${productId}/inventory`),

  updateInventory: (productId: number, inventoryData: Partial<ProductInventory>) =>
    apiRequest<ProductInventory>(`/products/${productId}/inventory`, {
      method: 'PUT',
      body: JSON.stringify(inventoryData),
    }),

  getCategories: () =>
    apiRequest<string[]>('/products/categories/list'),

  getStats: () =>
    apiRequest<ProductStats>('/products/stats/summary'),
};

// Sales API functions
export const salesAPI = {
  getOrders: (params?: {
    status?: string;
    customer_id?: number;
    start_date?: string;
    end_date?: string;
    limit?: number;
    offset?: number;
  }) => {
    const searchParams = new URLSearchParams();
    if (params?.status) searchParams.append('status', params.status);
    if (params?.customer_id) searchParams.append('customer_id', params.customer_id.toString());
    if (params?.start_date) searchParams.append('start_date', params.start_date);
    if (params?.end_date) searchParams.append('end_date', params.end_date);
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.offset) searchParams.append('offset', params.offset.toString());
    
    const query = searchParams.toString();
    return apiRequest<Order[]>(`/sales/orders${query ? `?${query}` : ''}`);
  },

  getOrderById: (id: number) =>
    apiRequest<Order>(`/sales/orders/${id}`),

  createOrder: (orderData: Partial<Order>) =>
    apiRequest<Order>('/sales/orders', {
      method: 'POST',
      body: JSON.stringify(orderData),
    }),

  updateOrderStatus: (id: number, status: string) =>
    apiRequest<Order>(`/sales/orders/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status }),
    }),

  deleteOrder: (id: number) =>
    apiRequest<{ success: boolean }>(`/sales/orders/${id}`, {
      method: 'DELETE',
    }),

  getStats: () =>
    apiRequest<SalesStats>('/sales/stats/summary'),

  getTopProducts: (limit?: number) => {
    const query = limit ? `?limit=${limit}` : '';
    return apiRequest<TopProduct[]>(`/sales/reports/top-products${query}`);
  },
};

// Dashboard API function
export const dashboardAPI = {
  getSummary: () =>
    apiRequest<DashboardSummary>('/erp/dashboard'),
};

// Generic error handler for React components
// Gmail Agent API functions
export const gmailAPI = {
  scan: (num_emails: number = 10) =>
    apiRequest<GmailScanResponse>('/gmail/scan', {
      method: 'POST',
      body: JSON.stringify({ num_emails }),
    }),

  chat: (message: string, session_id?: string) =>
    apiRequest<{
      success: boolean;
      response: string;
      data?: unknown[];
      draft?: string;
      message?: string;
      session_id?: string;
    }>('/gmail/chat', {
      method: 'POST',
      body: JSON.stringify({ message, session_id }),
    }),

  generateDraft: (email_id: string) =>
    apiRequest<{ draft: string }>(`/gmail/draft/${email_id}`, { method: 'POST' }),
};

export const handleAPIError = (error: unknown, fallbackMessage = 'An error occurred'): string => {
  console.error('API Error:', error);
  if (error instanceof Error) {
    return error.message || fallbackMessage;
  }
  return fallbackMessage;
};
