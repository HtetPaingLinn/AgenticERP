import { useState, useEffect } from 'react';
import type { ChatMessage as ChatMessageType } from '@/types/api';

interface ChatMessageProps {
  message: ChatMessageType;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';
  const [timeString, setTimeString] = useState<string>('');

  // Set timestamp on client side only to avoid hydration mismatch
  useEffect(() => {
    setTimeString(message.timestamp.toLocaleTimeString());
  }, [message.timestamp]);

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-3xl px-4 py-3 rounded-lg ${
          isUser
            ? 'bg-blue-600 text-white'
            : 'bg-white border border-gray-200 text-gray-900'
        }`}
      >
        <div className="flex items-start space-x-3">
          {isAssistant && (
            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white text-sm font-medium flex-shrink-0">
              AI
            </div>
          )}
          
          <div className="flex-1 min-w-0">
            <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">
              {message.content}
            </p>
            
            {/* Message metadata for assistant messages */}
            {message.metadata && isAssistant && (
              <div className="mt-3 pt-3 border-t border-gray-100">
                <div className="flex flex-wrap items-center gap-4 text-xs text-gray-500">
                  {message.metadata.agent && (
                    <span className="flex items-center">
                      <span className="w-2 h-2 bg-green-500 rounded-full mr-1"></span>
                      {message.metadata.agent}
                    </span>
                  )}
                  
                  {message.metadata.confidence !== undefined && (
                    <span className={`px-2 py-0.5 rounded ${
                      message.metadata.confidence > 0.8 
                        ? 'bg-green-100 text-green-700' 
                        : message.metadata.confidence > 0.6
                        ? 'bg-yellow-100 text-yellow-700'
                        : 'bg-red-100 text-red-700'
                    }`}>
                      {(message.metadata.confidence * 100).toFixed(1)}% confidence
                    </span>
                  )}
                  
                  {message.metadata.processing_time_ms && (
                    <span className="text-gray-400">
                      ⚡ {message.metadata.processing_time_ms}ms
                    </span>
                  )}
                  
                  {message.metadata.tools_used && message.metadata.tools_used.length > 0 && (
                    <span className="text-gray-400">
                      🔧 {message.metadata.tools_used.join(', ')}
                    </span>
                  )}
                </div>
              </div>
            )}
            
            {/* Timestamp */}
            {timeString && (
              <div className="mt-2 text-xs text-gray-400">
                {timeString}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
