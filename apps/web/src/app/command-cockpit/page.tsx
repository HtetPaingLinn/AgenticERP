'use client';

import { useState, useRef, useEffect } from 'react';
import { nextApiClient } from '@/lib/api-client';
import type { ChatMessage } from '@/types/api';
import ChatMessageComponent from '@/components/chat/ChatMessage';
import ChatInput from '@/components/chat/ChatInput';
import ChatSuggestions from '@/components/chat/ChatSuggestions';
import ChatLoading from '@/components/chat/ChatLoading';
import ProtectedRoute from '@/components/auth/ProtectedRoute';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { useAuth } from '@/contexts/AuthContext';
import { PERMISSIONS } from '@/types/auth';

function CommandCockpitContent() {
  const { user, logout } = useAuth();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isInitialized, setIsInitialized] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [suggestions, setSuggestions] = useState<string[]>([
    'What is our revenue this quarter?',
    'Show me inventory levels',
    'How many outstanding invoices?',
    'Tell me about our customers'
  ]);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Initialize welcome message on client side only
  useEffect(() => {
    if (!isInitialized) {
      setMessages([{
        id: '1',
        role: 'assistant',
        content: 'Welcome to Agentic ERP Command Cockpit! I\'m your AI assistant. I can help you with revenue analysis, inventory management, invoice tracking, and customer insights. What would you like to know?',
        timestamp: new Date(),
        metadata: {
          agent: 'LeadAgent',
          confidence: 1.0,
        }
      }]);
      setIsInitialized(true);
    }
  }, [isInitialized]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (messageContent: string) => {
    if (!messageContent.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: messageContent.trim(),
      timestamp: new Date(),
    };

    // Add user message immediately
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await nextApiClient.chat({
        message: userMessage.content,
        user_id: 1,
      });

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
        metadata: {
          agent: response.agent,
          confidence: response.confidence,
          tools_used: response.tools_used,
          suggestions: response.suggestions,
          processing_time_ms: response.processing_time_ms,
        }
      };

      setMessages(prev => [...prev, assistantMessage]);
      setSuggestions(response.suggestions || []);

    } catch (error) {
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Sorry, I encountered an error: ${error instanceof Error ? error.message : 'Unknown error'}. Please try again.`,
        timestamp: new Date(),
        metadata: {
          agent: 'System',
          confidence: 0,
        }
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([{
      id: Date.now().toString(),
      role: 'assistant',
      content: 'Chat cleared! How can I help you today?',
      timestamp: new Date(),
      metadata: {
        agent: 'LeadAgent',
        confidence: 1.0,
      }
    }]);
    setSuggestions([
      'What is our revenue this quarter?',
      'Show me inventory levels',
      'How many outstanding invoices?',
      'Tell me about our customers'
    ]);
  };

  return (
    <DashboardLayout 
      title="AI Command Cockpit" 
      subtitle="Your intelligent ERP assistant - ask questions about your business data"
    >
      <div className="flex flex-col h-full">
        {/* Chat Container */}
        <div className="flex-1 bg-white rounded-lg shadow-sm border border-gray-200 flex flex-col">
          {/* AI Status Header */}
          <div className="border-b border-gray-200 px-6 py-4 flex-shrink-0">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span className="text-sm text-gray-600">AI Assistant Online</span>
                </div>
                {user && (
                  <div className="flex items-center space-x-2 text-sm text-gray-600">
                    <span>Connected as {user.full_name}</span>
                    <span className={`px-2 py-1 rounded text-xs ${
                      user.role === 'admin' ? 'bg-purple-100 text-purple-800' :
                      user.role === 'finance' ? 'bg-green-100 text-green-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {user.role}
                    </span>
                  </div>
                )}
              </div>
              <button
                onClick={clearChat}
                className="px-3 py-1 text-sm text-gray-600 hover:text-gray-900 border border-gray-300 rounded-md hover:bg-gray-50"
              >
                Clear Chat
              </button>
            </div>
          </div>

          {/* Chat Messages - Scrollable Area */}
          <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4 min-h-0">
            {messages.map((message) => (
              <ChatMessageComponent key={message.id} message={message} />
            ))}
            
            {/* Loading indicator */}
            {isLoading && <ChatLoading />}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Bottom Section - Suggestions and Input */}
          <div className="flex-shrink-0">
            {/* Suggestions */}
            <ChatSuggestions 
              suggestions={suggestions}
              onSuggestionClick={sendMessage}
              maxVisible={4}
            />

            {/* Input Area - Fixed at bottom */}
            <ChatInput 
              onSendMessage={sendMessage}
              isLoading={isLoading}
              placeholder="Ask about revenue, inventory, invoices, customers..."
            />
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export default function CommandCockpit() {
  return (
    <ProtectedRoute requiredPermission={PERMISSIONS.CHAT_BASIC}>
      <CommandCockpitContent />
    </ProtectedRoute>
  );
}
