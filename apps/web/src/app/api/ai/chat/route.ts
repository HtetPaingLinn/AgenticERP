import { NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';

// FastAPI server configuration
// Function to get the FastAPI URL at runtime (not build time)
function getBackendUrl(): string {
  // For Docker: read from env at runtime using bracket notation to avoid webpack replacement
  const env: Record<string, string | undefined> = typeof process !== 'undefined' ? (process.env as Record<string, string | undefined>) : {};
  return env['FASTAPI_URL'] || env['NEXT_PUBLIC_FASTAPI_URL'] || 'http://ai-core:8000';
}

interface ChatRequest {
  message: string;
  session_id?: string;
  user_id?: number;
  context?: Record<string, unknown>;
}

interface ChatResponse {
  response: string;
  agent: string;
  session_id: string;
  category: string;
  confidence: number;
  tools_used: string[];
  processing_time_ms: number;
  suggestions: string[];
  timestamp: string;
}

export async function POST(request: NextRequest) {
  try {
    // Get auth token from cookie
    const cookieStore = await cookies();
    const authToken = cookieStore.get('auth-token');

    if (!authToken) {
      return NextResponse.json(
        { error: 'Authentication required' },
        { status: 401 }
      );
    }

    // Parse the request body
    const body: ChatRequest = await request.json();
    
    // Validate required fields
    if (!body.message || typeof body.message !== 'string') {
      return NextResponse.json(
        { error: 'Message is required and must be a string' },
        { status: 400 }
      );
    }

    // Prepare the request to FastAPI
    const fastApiRequest = {
      message: body.message.trim(),
      session_id: body.session_id || undefined,
      context: body.context || {}
    };

    // Call FastAPI with authentication
    const backendUrl = getBackendUrl();
    const fastApiResponse = await fetch(`${backendUrl}/ai/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken.value}`,
      },
      body: JSON.stringify(fastApiRequest),
    });

    if (!fastApiResponse.ok) {
      const errorText = await fastApiResponse.text();
      console.error('FastAPI error:', errorText);
      
      return NextResponse.json(
        { 
          error: 'AI service unavailable',
          details: fastApiResponse.status === 503 ? 'AI components not available' : 'Internal server error'
        },
        { status: fastApiResponse.status === 503 ? 503 : 500 }
      );
    }

    const chatResponse: ChatResponse = await fastApiResponse.json();

    // Return the response with additional metadata
    return NextResponse.json({
      ...chatResponse,
      // Add Next.js specific metadata
      nextjs_timestamp: new Date().toISOString(),
      api_version: '1.0.0'
    });

  } catch (error) {
    console.error('API route error:', error);
    
    return NextResponse.json(
      { 
        error: 'Failed to process chat request',
        details: error instanceof Error ? error.message : 'Unknown error'
      },
      { status: 500 }
    );
  }
}

// Health check endpoint
export async function GET() {
  try {
    // Check if FastAPI is available
    const backendUrl = getBackendUrl();
    const healthResponse = await fetch(`${backendUrl}/health`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    const isHealthy = healthResponse.ok;
    const fastApiHealth = isHealthy ? await healthResponse.json() : null;

    return NextResponse.json({
      status: 'ok',
      nextjs_api: 'healthy',
      fastapi_connection: isHealthy ? 'connected' : 'disconnected',
      fastapi_health: fastApiHealth,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    return NextResponse.json({
      status: 'error',
      nextjs_api: 'healthy',
      fastapi_connection: 'error',
      error: error instanceof Error ? error.message : 'Unknown error',
      timestamp: new Date().toISOString()
    }, { status: 503 });
  }
}
