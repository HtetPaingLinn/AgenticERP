// API Client for Agentic ERP
import { API_CONFIG, buildApiUrl } from '@/config/api';
import type { 
  ChatRequest, 
  ChatResponse, 
  AIStatus, 
  AgentInfo, 
  VectorSearchRequest, 
  VectorSearchResponse,
  ApiError,
  HealthResponse 
} from '@/types/api';

class ApiClient {
  private baseUrl: string;

  constructor() {
    this.baseUrl = API_CONFIG.FASTAPI_BASE_URL;
  }

  // Generic request method
  private async request<T>(
    endpoint: string, 
    options: RequestInit = {}
  ): Promise<T> {
    const url = buildApiUrl(endpoint);
    
    const config: RequestInit = {
      ...API_CONFIG.REQUEST_CONFIG,
      ...options,
      headers: {
        ...API_CONFIG.REQUEST_CONFIG.headers,
        ...options.headers,
      },
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData: ApiError = await response.json().catch(() => ({
          error: `HTTP ${response.status}: ${response.statusText}`,
          details: 'Failed to parse error response'
        }));
        
        throw new Error(errorData.error || `Request failed with status ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      throw error;
    }
  }

  // Chat with AI
  async chat(request: ChatRequest): Promise<ChatResponse> {
    return this.request<ChatResponse>(API_CONFIG.ENDPOINTS.AI_CHAT, {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  // Get AI status
  async getAIStatus(): Promise<AIStatus> {
    return this.request<AIStatus>(API_CONFIG.ENDPOINTS.AI_STATUS);
  }

  // Get available agents
  async getAgents(): Promise<AgentInfo[]> {
    return this.request<AgentInfo[]>(API_CONFIG.ENDPOINTS.AI_AGENTS);
  }

  // Vector search
  async vectorSearch(request: VectorSearchRequest): Promise<VectorSearchResponse> {
    const params = new URLSearchParams({
      query: request.query,
      top_k: (request.top_k || 3).toString(),
    });
    
    return this.request<VectorSearchResponse>(`${API_CONFIG.ENDPOINTS.AI_SEARCH}?${params}`);
  }

  // Health check
  async healthCheck(): Promise<HealthResponse> {
    return this.request<HealthResponse>(API_CONFIG.ENDPOINTS.HEALTH);
  }
}

// Singleton instance
export const apiClient = new ApiClient();

// Next.js API route helpers (for use in frontend)
export class NextApiClient {
  private baseUrl: string;

  constructor() {
    this.baseUrl = typeof window !== 'undefined' ? window.location.origin : '';
  }

  // Chat via Next.js API route
  async chat(request: ChatRequest): Promise<ChatResponse> {
    const response = await fetch('/api/ai/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const errorData: ApiError = await response.json().catch(() => ({
        error: `HTTP ${response.status}: ${response.statusText}`
      }));
      throw new Error(errorData.error || 'Chat request failed');
    }

    return response.json();
  }

  // Get AI status via Next.js API route
  async getAIStatus(): Promise<AIStatus> {
    const response = await fetch('/api/ai/status');
    
    if (!response.ok) {
      const errorData: ApiError = await response.json().catch(() => ({
        error: `HTTP ${response.status}: ${response.statusText}`
      }));
      throw new Error(errorData.error || 'Status request failed');
    }

    return response.json();
  }

  // Health check via Next.js API route
  async healthCheck(): Promise<HealthResponse> {
    const response = await fetch('/api/ai/chat', { method: 'GET' });
    
    if (!response.ok) {
      const errorData: ApiError = await response.json().catch(() => ({
        error: `HTTP ${response.status}: ${response.statusText}`
      }));
      throw new Error(errorData.error || 'Health check failed');
    }

    return response.json();
  }
}

// Frontend API client (uses Next.js API routes)
export const nextApiClient = new NextApiClient();

// Direct FastAPI client (for server-side use)
export { apiClient as fastApiClient };
