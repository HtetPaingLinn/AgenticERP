// Debug script to test authentication flow
const FASTAPI_BASE_URL = 'http://localhost:8000';

async function testAuth() {
  console.log('Testing FastAPI authentication...');
  
  try {
    // Test health endpoint
    console.log('\n1. Testing health endpoint...');
    const healthResponse = await fetch(`${FASTAPI_BASE_URL}/health`);
    console.log('Health status:', healthResponse.status);
    console.log('Health response:', await healthResponse.text());
    
    // Test demo users endpoint
    console.log('\n2. Testing demo users endpoint...');
    const demoResponse = await fetch(`${FASTAPI_BASE_URL}/auth/demo-users`);
    console.log('Demo users status:', demoResponse.status);
    console.log('Demo users response:', await demoResponse.text());
    
    // Test login endpoint
    console.log('\n3. Testing login endpoint...');
    const loginResponse = await fetch(`${FASTAPI_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username: 'admin',
        password: 'admin123'
      }),
    });
    
    console.log('Login status:', loginResponse.status);
    const loginText = await loginResponse.text();
    console.log('Login response:', loginText);
    
    if (!loginResponse.ok) {
      console.error('Login failed!');
      return;
    }
    
    console.log('\n✅ All tests passed!');
    
  } catch (error) {
    console.error('Error during testing:', error);
  }
}

testAuth();
