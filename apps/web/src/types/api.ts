// API Types for Agentic ERP

export interface ChatRequest {
  message: string;
  session_id?: string;
  user_id?: number;
  context?: Record<string, unknown>;
}

export interface ChatResponse {
  response: string;
  agent: string;
  session_id: string;
  category: string;
  confidence: number;
  tools_used: string[];
  processing_time_ms: number;
  suggestions: string[];
  timestamp: string;
  nextjs_timestamp?: string;
  api_version?: string;
}

export interface AIStatus {
  status: string;
  agents_available: string[];
  tools_available: string[];
  database_connected: boolean;
  vector_search_enabled: boolean;
  nextjs_proxy?: string;
  integration_status?: string;
  timestamp: string;
}

export interface AgentInfo {
  name: string;
  description: string;
  capabilities: string[];
  created_at: string;
}

export interface VectorSearchRequest {
  query: string;
  top_k?: number;
}

export interface VectorSearchResponse {
  query: string;
  results: SearchResult[];
  total_found: number;
  search_time_ms: number;
  method: string;
}

export interface SearchResult {
  id: string;
  content: string;
  category: string;
  relevance_score: number;
  search_score: number;
}

export interface ApiError {
  error: string;
  details?: string;
  timestamp?: string;
}

export interface HealthResponse {
  status: string;
  nextjs_api: string;
  fastapi_connection: string;
  fastapi_health?: Record<string, unknown>;
  timestamp: string;
}

// Customer types
export interface Customer {
  id: number;
  name: string;
  email: string;
  phone?: string;
  address?: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface CustomerStats {
  total_customers: number;
  active_customers: number;
  total_orders: number;
  total_revenue: number;
}

// Product types
export interface Product {
  id: number;
  name: string;
  description?: string;
  category: string;
  price: number;
  sku: string;
  stock_quantity: number;
  created_at: string;
  updated_at: string;
}

export interface ProductInventory {
  product_id: number;
  stock_quantity: number;
  reserved_quantity: number;
  available_quantity: number;
  last_updated: string;
}

export interface ProductStats {
  total_products: number;
  total_value: number;
  low_stock_count: number;
  categories: string[];
}

// Order types
export interface Order {
  id: number;
  customer_id: number;
  status: string;
  total_amount: number;
  order_date: string;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: number;
  product_id: number;
  quantity: number;
  unit_price: number;
  total_price: number;
}

export interface SalesStats {
  total_orders: number;
  total_revenue: number;
  pending_orders: number;
  completed_orders: number;
}

export interface TopProduct {
  product_id: number;
  product_name: string;
  total_sold: number;
  total_revenue: number;
}

export interface DashboardSummary {
  sales: SalesStats;
  customers: CustomerStats;
  products: ProductStats;
  recent_orders: Order[];
}

// Gmail types
export interface GmailScanRequest {
  num_emails: number;
}

export interface GmailScanResponse {
  success: boolean;
  data?: AnalyzedEmail[];
  message?: string;
}

export interface AnalyzedEmail {
  email: {
    id: string;
    subject: string;
    sender: string;
    body: string;
  };
  analysis: {
    risk_level: string;
    summary: string;
    is_phishing: boolean;
  };
  draft_reply: string;
}

// Chat message types for UI
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  metadata?: {
    agent?: string;
    confidence?: number;
    tools_used?: string[];
    suggestions?: string[];
    processing_time_ms?: number;
  };
}

// Session management
export interface ChatSession {
  id: string;
  user_id: number;
  messages: ChatMessage[];
  created_at: Date;
  updated_at: Date;
  is_active: boolean;
}
