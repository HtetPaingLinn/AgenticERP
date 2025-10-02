'use client';

import { useState } from 'react';
import { nextApiClient } from '@/lib/api-client';
import type { ChatResponse, AIStatus } from '@/types/api';

export default function TestApiPage() {
  const [chatResponse, setChatResponse] = useState<ChatResponse | null>(null);
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState('What is our revenue this quarter?');

  const testChat = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await nextApiClient.chat({
        message,
        user_id: 1,
      });
      setChatResponse(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Chat test failed');
    } finally {
      setLoading(false);
    }
  };

  const testStatus = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const status = await nextApiClient.getAIStatus();
      setAiStatus(status);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Status test failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-8">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          API Integration Test
        </h1>
        <p className="text-gray-600">
          Test Next.js ↔ FastAPI integration
        </p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex">
            <div className="text-red-800">
              <h3 className="font-medium">Error</h3>
              <p className="mt-1 text-sm">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Chat Test */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h2 className="text-xl font-semibold mb-4">🧠 AI Chat Test</h2>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Test Message
            </label>
            <input
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter your message..."
            />
          </div>
          
          <button
            onClick={testChat}
            disabled={loading}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Testing...' : 'Test Chat API'}
          </button>
        </div>

        {chatResponse && (
          <div className="mt-6 bg-gray-50 rounded-lg p-4">
            <h3 className="font-medium text-gray-900 mb-3">Response:</h3>
            <div className="space-y-2 text-sm">
              <p><strong>Agent:</strong> {chatResponse.agent}</p>
              <p><strong>Response:</strong> {chatResponse.response}</p>
              <p><strong>Confidence:</strong> {(chatResponse.confidence * 100).toFixed(1)}%</p>
              <p><strong>Category:</strong> {chatResponse.category}</p>
              <p><strong>Tools Used:</strong> {chatResponse.tools_used.join(', ')}</p>
              <p><strong>Processing Time:</strong> {chatResponse.processing_time_ms}ms</p>
              {chatResponse.suggestions.length > 0 && (
                <div>
                  <strong>Suggestions:</strong>
                  <ul className="list-disc list-inside mt-1">
                    {chatResponse.suggestions.map((suggestion, index) => (
                      <li key={index}>{suggestion}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Status Test */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h2 className="text-xl font-semibold mb-4">📊 AI Status Test</h2>
        
        <button
          onClick={testStatus}
          disabled={loading}
          className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 disabled:opacity-50"
        >
          {loading ? 'Testing...' : 'Test Status API'}
        </button>

        {aiStatus && (
          <div className="mt-6 bg-gray-50 rounded-lg p-4">
            <h3 className="font-medium text-gray-900 mb-3">AI System Status:</h3>
            <div className="space-y-2 text-sm">
              <p><strong>Status:</strong> 
                <span className={`ml-2 px-2 py-1 rounded text-xs ${
                  aiStatus.status === 'operational' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-red-100 text-red-800'
                }`}>
                  {aiStatus.status}
                </span>
              </p>
              <p><strong>Available Agents:</strong> {aiStatus.agents_available.join(', ')}</p>
              <p><strong>Available Tools:</strong> {aiStatus.tools_available.join(', ')}</p>
              <p><strong>Database Connected:</strong> 
                <span className={`ml-2 ${aiStatus.database_connected ? 'text-green-600' : 'text-red-600'}`}>
                  {aiStatus.database_connected ? '✅' : '❌'}
                </span>
              </p>
              <p><strong>Vector Search:</strong> 
                <span className={`ml-2 ${aiStatus.vector_search_enabled ? 'text-green-600' : 'text-red-600'}`}>
                  {aiStatus.vector_search_enabled ? '✅' : '❌'}
                </span>
              </p>
              {aiStatus.integration_status && (
                <p><strong>Integration:</strong> {aiStatus.integration_status}</p>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Instructions */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h2 className="text-lg font-semibold text-blue-900 mb-3">
          🧪 Testing Instructions
        </h2>
        <div className="text-blue-800 text-sm space-y-2">
          <p><strong>1.</strong> Make sure FastAPI server is running: <code className="bg-blue-100 px-1 rounded">python server.py</code></p>
          <p><strong>2.</strong> Test the AI Status first to verify connection</p>
          <p><strong>3.</strong> Try different chat messages:</p>
          <ul className="list-disc list-inside ml-4 space-y-1">
            <li>"What is our revenue this quarter?"</li>
            <li>"Show me inventory levels"</li>
            <li>"How many outstanding invoices?"</li>
            <li>"Tell me about our customers"</li>
          </ul>
          <p><strong>4.</strong> Check the browser console for detailed logs</p>
        </div>
      </div>
    </div>
  );
}
