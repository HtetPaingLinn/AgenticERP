'use client';

import { useState, useRef, useEffect } from 'react';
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

interface GmailScanResponse {
  success: boolean;
  data?: AnalyzedEmail[];
  message?: string;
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
      // Parse for scan command
      const numMatch = userMessage.toLowerCase().match(/latest (\d+)/);
      const numEmails = numMatch ? parseInt(numMatch[1], 10) : 10;

      const response = await gmailAPI.scan(numEmails) as GmailScanResponse;

      if (response.success) {
        const assistantMsg: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `I scanned your latest ${numEmails} emails. Here's the analysis:`,
          analyzedEmails: response.data,
        };
        setMessages(prev => [...prev, assistantMsg]);
      } else {
        const errorMsg: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `Sorry, I couldn't scan your emails. Error: ${response.message || 'Unknown error'}`,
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

  return (
    <div className="flex h-screen bg-gray-50">
      <div className="flex flex-col w-full max-w-4xl mx-auto bg-white shadow-lg">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-blue-700 text-white p-4">
          <h1 className="text-2xl font-bold">Gmail Agent</h1>
          <p className="text-blue-100">Scan emails, detect phishing, generate professional replies</p>
        </div>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 py-8">
              <div className="text-6xl mb-4">📧</div>
              <h2 className="text-xl font-semibold mb-2">Welcome to Gmail Agent</h2>
              <p>Type &ldquo;scan my latest 10 gmails&rdquo; to analyze your inbox</p>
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
        <ChatInput
          onSendMessage={sendMessage}
          isLoading={isLoading}
          placeholder="Type 'scan my latest 10 gmails' to start..."
        />
      </div>
    </div>
  );
}