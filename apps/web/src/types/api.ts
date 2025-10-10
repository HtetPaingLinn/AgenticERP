// API Types for Agentic ERP

export interface ChatRequest {
  message: string;
  session_id?: string;
  user_id?: number;
  context?: Record<string, any>;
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
  fastapi_health?: any;
  timestamp: string;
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
