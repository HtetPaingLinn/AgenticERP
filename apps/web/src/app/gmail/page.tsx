'use client';

import { useState, useRef, useEffect } from 'react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import ChatInput from '@/components/chat/ChatInput';
import ChatLoading from '@/components/chat/ChatLoading';
import { gmailAPI, handleAPIError } from '@/services/api';

interface AnalyzedEmail {
  email: {
    id: string;
    subject: string;
    sender: string;
    body: string;
  };
  analysis: {
    risk_level: string;
    summary: string;
    is_phishing: boolean;
  };
  draft_reply: string;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  analyzedEmails?: AnalyzedEmail[];
}

export default function GmailAgentPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string>('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (userMessage: string) => {
    const userMsgId = Date.now().toString();
    const userMessageObj: Message = {
      id: userMsgId,
      role: 'user',
      content: userMessage,
    };

    setMessages(prev => [...prev, userMessageObj]);
    setIsLoading(true);

    try {
      // Use the new chat endpoint for all messages
      const response = await gmailAPI.chat(userMessage, sessionId);

      if (response.success) {
        // Update session ID if provided
        if (response.session_id) {
          setSessionId(response.session_id);
        }

        // Create assistant message with conversational response
        const assistantMsg: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: response.response || response.message || 'Processed your request.',
          analyzedEmails: response.data as AnalyzedEmail[] | undefined,
        };
        setMessages(prev => [...prev, assistantMsg]);
      } else {
        const errorMsg: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `Sorry, I couldn't process your request. Error: ${response.message || 'Unknown error'}`,
        };
        setMessages(prev => [...prev, errorMsg]);
      }
    } catch (error) {
      const errorMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Error: ${handleAPIError(error)}`,
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const renderAnalyzedEmails = (emails: AnalyzedEmail[]) => (
    <div className="space-y-4 mt-4">
      {emails.map((email, index) => (
        <div key={index} className="bg-gray-50 p-4 rounded-lg border">
          <div className="font-semibold text-gray-900 mb-2">{email.email.subject}</div>
          <div className="text-sm text-gray-600 mb-1">From: {email.email.sender}</div>
          <div className="text-sm text-gray-600 mb-3">Preview: {email.email.body.substring(0, 100)}...</div>
          <div className={`inline-flex px-2 py-1 rounded-full text-xs font-medium ${
            email.analysis.is_phishing ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
          }`}>
            {email.analysis.risk_level.toUpperCase()} Risk
          </div>
          <div className="mt-2 text-sm text-gray-700">{email.analysis.summary}</div>
          <div className="mt-3">
            <h4 className="font-medium text-gray-900 mb-2">Draft Reply:</h4>
            <div className="bg-white p-3 border rounded text-sm">{email.draft_reply}</div>
          </div>
        </div>
      ))}
    </div>
  );

  const handleQuickScan = async (count: number) => {
    await sendMessage(`scan my latest ${count} gmail${count > 1 ? 's' : ''}`);
  };

  return (
    <DashboardLayout
      title="Gmail Agent"
      subtitle="Scan emails, detect phishing, and generate professional replies"
    >
      <div className="flex gap-6 h-full">
        {/* Left: Chat Interface */}
        <div className="flex-1 flex flex-col bg-white rounded-lg shadow-lg overflow-hidden">
          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && (
              <div className="text-center text-gray-500 py-8">
                <div className="text-6xl mb-4">📧</div>
                <h2 className="text-xl font-semibold mb-2">Welcome to Gmail Agent</h2>
                <p>Use the quick action buttons or type a command to analyze your inbox</p>
              </div>
            )}
            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div
                  className={`max-w-3xl px-4 py-3 rounded-lg ${
                    message.role === 'user'
                      ? 'bg-blue-600 text-white'
                      : 'bg-white border border-gray-200 text-gray-900'
                  }`}
                >
                  <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">
                    {message.content}
                  </p>
                  {message.analyzedEmails && renderAnalyzedEmails(message.analyzedEmails)}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <ChatLoading />
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="border-t">
            <ChatInput
              onSendMessage={sendMessage}
              isLoading={isLoading}
              placeholder="Type 'scan my latest 10 gmails' or use quick actions..."
            />
          </div>
        </div>

        {/* Right: Gmail Quick Actions Panel */}
        <div className="w-80 bg-white rounded-lg shadow-lg p-6">
          <div className="mb-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Quick Actions</h3>
            <p className="text-sm text-gray-600">Fetch and analyze your emails</p>
          </div>

          <div className="space-y-3">
            <button
              onClick={() => handleQuickScan(1)}
              disabled={isLoading}
              className="w-full px-4 py-3 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-lg hover:from-blue-600 hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-sm hover:shadow-md flex items-center justify-center gap-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
              Fetch Latest Email
            </button>

            <button
              onClick={() => handleQuickScan(5)}
              disabled={isLoading}
              className="w-full px-4 py-3 bg-gradient-to-r from-indigo-500 to-indigo-600 text-white rounded-lg hover:from-indigo-600 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-sm hover:shadow-md flex items-center justify-center gap-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
              </svg>
              Fetch Latest 5 Emails
            </button>

            <button
              onClick={() => handleQuickScan(10)}
              disabled={isLoading}
              className="w-full px-4 py-3 bg-gradient-to-r from-purple-500 to-purple-600 text-white rounded-lg hover:from-purple-600 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-sm hover:shadow-md flex items-center justify-center gap-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Fetch Latest 10 Emails
            </button>
          </div>

          <div className="mt-8 p-4 bg-blue-50 rounded-lg border border-blue-200">
            <h4 className="font-medium text-blue-900 mb-2 flex items-center gap-2">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Features
            </h4>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>• Phishing detection</li>
              <li>• Risk level analysis</li>
              <li>• Auto-generate replies</li>
              <li>• Email summarization</li>
            </ul>
          </div>

          {isLoading && (
            <div className="mt-6 text-center">
              <div className="inline-flex items-center gap-2 text-blue-600">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                <span className="text-sm font-medium">Analyzing emails...</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}