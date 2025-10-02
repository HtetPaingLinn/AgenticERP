// API service functions to connect frontend to FastAPI backend

const API_BASE_URL = process.env.NEXT_PUBLIC_FASTAPI_URL || 'http://localhost:8000';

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
    return apiRequest<any[]>(`/customers/${query ? `?${query}` : ''}`);
  },

  getById: (id: number) => 
    apiRequest<any>(`/customers/${id}`),

  create: (customerData: any) =>
    apiRequest<any>('/customers/', {
      method: 'POST',
      body: JSON.stringify(customerData),
    }),

  update: (id: number, customerData: any) =>
    apiRequest<any>(`/customers/${id}`, {
      method: 'PUT',
      body: JSON.stringify(customerData),
    }),

  delete: (id: number) =>
    apiRequest<any>(`/customers/${id}`, {
      method: 'DELETE',
    }),

  getStats: () =>
    apiRequest<any>('/customers/stats/summary'),

  getOrders: (customerId: number) =>
    apiRequest<any[]>(`/customers/${customerId}/orders`),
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
    return apiRequest<any[]>(`/products/${query ? `?${query}` : ''}`);
  },

  getById: (id: number) =>
    apiRequest<any>(`/products/${id}`),

  create: (productData: any) =>
    apiRequest<any>('/products/', {
      method: 'POST',
      body: JSON.stringify(productData),
    }),

  update: (id: number, productData: any) =>
    apiRequest<any>(`/products/${id}`, {
      method: 'PUT',
      body: JSON.stringify(productData),
    }),

  delete: (id: number) =>
    apiRequest<any>(`/products/${id}`, {
      method: 'DELETE',
    }),

  getInventory: (productId: number) =>
    apiRequest<any>(`/products/${productId}/inventory`),

  updateInventory: (productId: number, inventoryData: any) =>
    apiRequest<any>(`/products/${productId}/inventory`, {
      method: 'PUT',
      body: JSON.stringify(inventoryData),
    }),

  getCategories: () =>
    apiRequest<any[]>('/products/categories/list'),

  getStats: () =>
    apiRequest<any>('/products/stats/summary'),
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
    return apiRequest<any[]>(`/sales/orders${query ? `?${query}` : ''}`);
  },

  getOrderById: (id: number) =>
    apiRequest<any>(`/sales/orders/${id}`),

  createOrder: (orderData: any) =>
    apiRequest<any>('/sales/orders', {
      method: 'POST',
      body: JSON.stringify(orderData),
    }),

  updateOrderStatus: (id: number, status: string) =>
    apiRequest<any>(`/sales/orders/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status }),
    }),

  deleteOrder: (id: number) =>
    apiRequest<any>(`/sales/orders/${id}`, {
      method: 'DELETE',
    }),

  getStats: () =>
    apiRequest<any>('/sales/stats/summary'),

  getTopProducts: (limit?: number) => {
    const query = limit ? `?limit=${limit}` : '';
    return apiRequest<any[]>(`/sales/reports/top-products${query}`);
  },
};

// Dashboard API function
export const dashboardAPI = {
  getSummary: () =>
    apiRequest<any>('/erp/dashboard'),
};

// Generic error handler for React components
export const handleAPIError = (error: any, fallbackMessage = 'An error occurred') => {
  console.error('API Error:', error);
  return error.message || fallbackMessage;
};
