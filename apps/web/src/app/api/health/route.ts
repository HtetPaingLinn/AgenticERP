import { NextResponse } from 'next/server';

const FASTAPI_BASE_URL = process.env.FASTAPI_URL || process.env.NEXT_PUBLIC_FASTAPI_URL || 'http://localhost:8000';

export async function GET() {
  try {
    // Test connection to FastAPI
    const response = await fetch(`${FASTAPI_BASE_URL}/health`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    const fastapiHealth = response.ok ? 'connected' : 'error';
    const fastapiStatus = response.status;

    return NextResponse.json({
      status: 'ok',
      timestamp: new Date().toISOString(),
      services: {
        nextjs: 'running',
        fastapi: {
          status: fastapiHealth,
          url: FASTAPI_BASE_URL,
          response_status: fastapiStatus,
        }
      }
    });

  } catch (error) {
    return NextResponse.json({
      status: 'error',
      timestamp: new Date().toISOString(),
      services: {
        nextjs: 'running',
        fastapi: {
          status: 'unreachable',
          url: FASTAPI_BASE_URL,
          error: error instanceof Error ? error.message : 'Unknown error',
        }
      }
    }, { status: 503 });
  }
}
