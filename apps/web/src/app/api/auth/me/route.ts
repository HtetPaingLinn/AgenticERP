import { NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';

// For Docker: use service name 'ai-core', for local dev: use 127.0.0.1
const FASTAPI_BASE_URL = process.env.FASTAPI_URL || 'http://127.0.0.1:8000';

export async function GET(request: NextRequest) {
  try {
    // Get auth token from cookie
    const cookieStore = await cookies();
    const authToken = cookieStore.get('auth-token');

    if (!authToken) {
      return NextResponse.json(
        { error: 'Not authenticated' },
        { status: 401 }
      );
    }

    // Call FastAPI to get current user info
    const response = await fetch(`${FASTAPI_BASE_URL}/auth/me`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${authToken.value}`,
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      // Token might be expired or invalid
      if (response.status === 401) {
        // Clear invalid token
        const cookieStore = await cookies();
        cookieStore.delete('auth-token');
      }
      
      const errorData = await response.json().catch(() => ({}));
      let errorMessage = 'Failed to get user info';
      
      if (response.status === 401) {
        errorMessage = 'Session expired. Please log in again.';
      } else if (response.status === 404) {
        errorMessage = 'User not found';
      }
      
      return NextResponse.json(
        { error: errorMessage },
        { status: response.status }
      );
    }

    const userData = await response.json();
    return NextResponse.json(userData);

  } catch (error) {
    console.error('Get user API error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
