#!/usr/bin/env node
/**
 * Test script for Next.js to FastAPI integration
 */

const BASE_URL = 'http://localhost:3000';

async function testApiIntegration() {
  console.log('🧪 Testing Next.js ↔ FastAPI Integration');
  console.log('=' .repeat(50));

  // Test 1: Health check
  console.log('\n🔍 Test 1: Health Check');
  try {
    const response = await fetch(`${BASE_URL}/api/ai/chat`, {
      method: 'GET'
    });
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Health check passed');
      console.log(`   Next.js API: ${data.nextjs_api}`);
      console.log(`   FastAPI: ${data.fastapi_connection}`);
    } else {
      console.log(`❌ Health check failed: ${response.status}`);
    }
  } catch (error) {
    console.log(`❌ Health check error: ${error.message}`);
  }

  // Test 2: AI Status
  console.log('\n🔍 Test 2: AI Status');
  try {
    const response = await fetch(`${BASE_URL}/api/ai/status`);
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ AI Status check passed');
      console.log(`   Status: ${data.status}`);
      console.log(`   Agents: ${data.agents_available?.join(', ') || 'none'}`);
      console.log(`   Integration: ${data.integration_status}`);
    } else {
      console.log(`❌ AI Status failed: ${response.status}`);
    }
  } catch (error) {
    console.log(`❌ AI Status error: ${error.message}`);
  }

  // Test 3: Chat API
  console.log('\n🔍 Test 3: Chat API');
  try {
    const chatRequest = {
      message: "What is our revenue this quarter?",
      user_id: 1
    };

    const response = await fetch(`${BASE_URL}/api/ai/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(chatRequest)
    });
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ Chat API test passed');
      console.log(`   Agent: ${data.agent}`);
      console.log(`   Response: ${data.response.substring(0, 60)}...`);
      console.log(`   Confidence: ${(data.confidence * 100).toFixed(1)}%`);
      console.log(`   Tools: ${data.tools_used?.join(', ') || 'none'}`);
      console.log(`   Processing: ${data.processing_time_ms}ms`);
    } else {
      const errorData = await response.json().catch(() => ({}));
      console.log(`❌ Chat API failed: ${response.status}`);
      console.log(`   Error: ${errorData.error || 'Unknown error'}`);
    }
  } catch (error) {
    console.log(`❌ Chat API error: ${error.message}`);
  }

  console.log('\n' + '=' .repeat(50));
  console.log('🎉 Integration test completed!');
  console.log('\n📋 Next steps:');
  console.log('1. Visit http://localhost:3000/test-api for interactive testing');
  console.log('2. Build the Command Cockpit UI');
  console.log('3. Add streaming responses');
}

// Check if we're running in Node.js
if (typeof window === 'undefined') {
  // Add fetch polyfill for Node.js
  if (!global.fetch) {
    try {
      global.fetch = require('node-fetch');
    } catch (e) {
      console.log('❌ node-fetch not available. Install with: npm install node-fetch');
      process.exit(1);
    }
  }
  
  testApiIntegration().catch(console.error);
}
