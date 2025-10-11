import { NextResponse } from 'next/server';

// Use 127.0.0.1 instead of localhost to avoid IPv6 (::1) connection issues
const FASTAPI_BASE_URL = process.env.FASTAPI_URL || 'http://127.0.0.1:8000';

interface AIStatus {
  status: string;
  agents_available: string[];
  tools_available: string[];
  database_connected: boolean;
  vector_search_enabled: boolean;
}

export async function GET() {
  try {
    // Get AI status from FastAPI
    const response = await fetch(`${FASTAPI_BASE_URL}/ai/status`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      return NextResponse.json({
        status: 'error',
        message: 'FastAPI AI status unavailable',
        fastapi_status: response.status,
        timestamp: new Date().toISOString()
      }, { status: 503 });
    }

    const aiStatus: AIStatus = await response.json();

    return NextResponse.json({
      ...aiStatus,
      nextjs_proxy: 'active',
      integration_status: 'connected',
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('AI status error:', error);
    
    return NextResponse.json({
      status: 'error',
      message: 'Failed to get AI status',
      error: error instanceof Error ? error.message : 'Unknown error',
      timestamp: new Date().toISOString()
    }, { status: 500 });
  }
}
