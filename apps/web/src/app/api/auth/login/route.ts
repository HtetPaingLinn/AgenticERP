import { NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';

// For Docker: use service name 'ai-core', for local dev: use 127.0.0.1
const FASTAPI_BASE_URL = process.env.FASTAPI_URL || 'http://127.0.0.1:8000';

interface LoginRequest {
  username: string;
  password: string;
}

interface LoginResponse {
  access_token: string;
  token_type: string;
  user: {
    id: number;
    username: string;
    email: string;
    full_name: string;
    role: string;
    is_active: boolean;
  };
  expires_in: number;
}

export async function POST(request: NextRequest) {
  try {
    const body: LoginRequest = await request.json();

    // Validate input
    if (!body.username || !body.password) {
      return NextResponse.json(
        { error: 'Username and password are required' },
        { status: 400 }
      );
    }

    // Call FastAPI login endpoint with timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
    
    const response = await fetch(`${FASTAPI_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
      signal: controller.signal,
    }).catch((error) => {
      clearTimeout(timeoutId);
      console.error('FastAPI connection error:', error);
      if (error.name === 'AbortError') {
        throw new Error('Authentication service timeout. Please try again.');
      }
      throw new Error('Unable to connect to authentication service. Please ensure the backend server is running.');
    }).finally(() => {
      clearTimeout(timeoutId);
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      let errorMessage = 'Login failed';
      
      if (response.status === 401) {
        errorMessage = errorData.detail || 'Incorrect username or password';
      } else if (response.status === 404) {
        errorMessage = 'Authentication service not available';
      } else if (response.status >= 500) {
        errorMessage = 'Server error. Please try again later.';
      } else {
        errorMessage = errorData.detail || `Login failed (${response.status})`;
      }
      
      return NextResponse.json(
        { error: errorMessage },
        { status: response.status }
      );
    }

    const loginData: LoginResponse = await response.json();

    // Set HTTP-only cookie with the JWT token
    const cookieStore = await cookies();
    cookieStore.set('auth-token', loginData.access_token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      maxAge: loginData.expires_in,
      path: '/',
    });

    // Return user data (without token for security)
    return NextResponse.json({
      user: loginData.user,
      message: 'Login successful',
      expires_in: loginData.expires_in,
    });

  } catch (error) {
    console.error('Login API error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
