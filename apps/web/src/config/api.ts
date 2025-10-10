// API Configuration for Agentic ERP
export const API_CONFIG = {
  // FastAPI backend URL
  // Use 127.0.0.1 instead of localhost to avoid IPv6 (::1) connection issues
  FASTAPI_BASE_URL: process.env.NEXT_PUBLIC_FASTAPI_URL || 'http://127.0.0.1:8000',
  
  // API endpoints
  ENDPOINTS: {
    AI_CHAT: '/ai/chat',
    AI_STATUS: '/ai/status',
    AI_SEARCH: '/ai/search',
    AI_AGENTS: '/ai/agents',
    HEALTH: '/health'
  },
  
  // Request configuration
  REQUEST_CONFIG: {
    timeout: 30000, // 30 seconds
    headers: {
      'Content-Type': 'application/json',
    }
  },
  
  // Default values
  DEFAULTS: {
    USER_ID: 1,
    SESSION_TIMEOUT: 30 * 60 * 1000, // 30 minutes
  }
} as const;

// Helper function to build full URLs
export function buildApiUrl(endpoint: string): string {
  return `${API_CONFIG.FASTAPI_BASE_URL}${endpoint}`;
}

// Environment check
export function isProduction(): boolean {
  return process.env.NODE_ENV === 'production';
}

// API health check
export async function checkApiHealth(): Promise<boolean> {
  try {
    const response = await fetch(buildApiUrl(API_CONFIG.ENDPOINTS.HEALTH), {
      method: 'GET',
      ...API_CONFIG.REQUEST_CONFIG
    });
    return response.ok;
  } catch {
    return false;
  }
}
