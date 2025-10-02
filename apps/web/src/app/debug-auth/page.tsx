'use client';

import { useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';

export default function DebugAuthPage() {
  const [testResults, setTestResults] = useState<string[]>([]);
  const { login, isAuthenticated, error, user } = useAuth();

  const addResult = (message: string) => {
    setTestResults(prev => [...prev, `${new Date().toLocaleTimeString()}: ${message}`]);
  };

  const testDirectAPI = async () => {
    addResult('Testing direct API calls...');
    
    try {
      // Test FastAPI directly
      const fastapiResponse = await fetch('http://localhost:8000/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin123' })
      });
      
      addResult(`FastAPI direct: ${fastapiResponse.status} - ${fastapiResponse.ok ? 'SUCCESS' : 'FAILED'}`);
      
      // Test Next.js API
      const nextjsResponse = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin123' })
      });
      
      addResult(`Next.js API: ${nextjsResponse.status} - ${nextjsResponse.ok ? 'SUCCESS' : 'FAILED'}`);
      
      if (!nextjsResponse.ok) {
        const errorText = await nextjsResponse.text();
        addResult(`Next.js Error: ${errorText}`);
      }
      
    } catch (error) {
      addResult(`Error: ${error}`);
    }
  };

  const testAuthContext = async () => {
    addResult('Testing AuthContext login...');
    
    try {
      await login({ username: 'admin', password: 'admin123' });
      addResult('AuthContext login: SUCCESS');
    } catch (error) {
      addResult(`AuthContext login error: ${error}`);
    }
  };

  const testWrongCredentials = async () => {
    addResult('Testing wrong credentials...');
    
    try {
      await login({ username: 'admin', password: 'wrongpassword' });
      addResult('Wrong credentials: Unexpected success');
    } catch (error) {
      addResult(`Wrong credentials error (expected): ${error}`);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">🔍 Authentication Debug Page</h1>
        
        {/* Current Auth State */}
        <div className="bg-white p-6 rounded-lg shadow mb-6">
          <h2 className="text-xl font-semibold mb-4">Current Auth State</h2>
          <div className="space-y-2">
            <p><strong>Authenticated:</strong> {isAuthenticated ? '✅ Yes' : '❌ No'}</p>
            <p><strong>User:</strong> {user ? JSON.stringify(user, null, 2) : 'None'}</p>
            <p><strong>Error:</strong> {error || 'None'}</p>
          </div>
        </div>

        {/* Test Buttons */}
        <div className="bg-white p-6 rounded-lg shadow mb-6">
          <h2 className="text-xl font-semibold mb-4">Tests</h2>
          <div className="space-x-4">
            <button
              onClick={testDirectAPI}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Test Direct API
            </button>
            <button
              onClick={testAuthContext}
              className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            >
              Test AuthContext Login
            </button>
            <button
              onClick={testWrongCredentials}
              className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Test Wrong Credentials
            </button>
            <button
              onClick={() => setTestResults([])}
              className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
            >
              Clear Results
            </button>
          </div>
        </div>

        {/* Test Results */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Test Results</h2>
          <div className="bg-gray-100 p-4 rounded max-h-96 overflow-y-auto">
            {testResults.length === 0 ? (
              <p className="text-gray-500">No test results yet. Click a test button above.</p>
            ) : (
              <pre className="text-sm">
                {testResults.join('\n')}
              </pre>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
