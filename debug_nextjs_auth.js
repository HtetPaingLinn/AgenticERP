// Debug script to test Next.js API route
const NEXTJS_BASE_URL = 'http://localhost:3000';

async function testNextJSAuth() {
  console.log('Testing Next.js authentication API...');
  
  try {
    // Test login through Next.js API route
    console.log('\n1. Testing Next.js login API route...');
    const loginResponse = await fetch(`${NEXTJS_BASE_URL}/api/auth/login`, {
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
    console.log('Login headers:', Object.fromEntries(loginResponse.headers.entries()));
    
    const loginText = await loginResponse.text();
    console.log('Login response:', loginText);
    
    if (!loginResponse.ok) {
      console.error('Next.js login failed!');
      return;
    }
    
    // Test with wrong credentials
    console.log('\n2. Testing with wrong credentials...');
    const wrongResponse = await fetch(`${NEXTJS_BASE_URL}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username: 'admin',
        password: 'wrongpassword'
      }),
    });
    
    console.log('Wrong credentials status:', wrongResponse.status);
    const wrongText = await wrongResponse.text();
    console.log('Wrong credentials response:', wrongText);
    
    console.log('\n✅ Next.js API tests completed!');
    
  } catch (error) {
    console.error('Error during Next.js testing:', error);
  }
}

testNextJSAuth();
