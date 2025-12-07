/**
 * Chat Component - Main interface for generation and refinement
 */
'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, Loader2 } from 'lucide-react';
import { apiService } from '@/services/api';
import { GenerationResult, GenerationStatus } from '@/types';
import ImageDisplay from './ImageDisplay';
import WorkflowViewer from './WorkflowViewer';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  image_url?: string;
  session_id?: string;
  workflow?: any;
  timestamp: Date;
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const addMessage = (message: Omit<Message, 'id' | 'timestamp'>) => {
    setMessages((prev) => [
      ...prev,
      {
        ...message,
        id: Date.now().toString(),
        timestamp: new Date(),
      },
    ]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setIsLoading(true);

    // Add user message
    addMessage({
      type: 'user',
      content: userMessage,
    });

    try {
      if (currentSessionId) {
        // Refinement
        await handleRefinement(userMessage);
      } else {
        // Initial generation
        await handleGeneration(userMessage);
      }
    } catch (error) {
      console.error('Error:', error);
      addMessage({
        type: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : 'Unknown error'}`,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleGeneration = async (prompt: string) => {
    // Submit generation request
    const result = await apiService.generate({ prompt });
    
    addMessage({
      type: 'assistant',
      content: 'Generating your image... This may take a moment.',
    });

    // Poll for completion
    const completedResult = await apiService.pollUntilComplete(result.session_id);

    if (completedResult.status === GenerationStatus.COMPLETED) {
      setCurrentSessionId(completedResult.session_id);
      
      addMessage({
        type: 'assistant',
        content: 'Here\'s your generated image! You can refine it by describing what you\'d like to change.',
        image_url: completedResult.image_url,
        session_id: completedResult.session_id,
        workflow: completedResult.workflow,
      });
    } else {
      addMessage({
        type: 'assistant',
        content: `Generation failed: ${completedResult.error_message || 'Unknown error'}`,
      });
    }
  };

  const handleRefinement = async (feedback: string) => {
    if (!currentSessionId) return;

    // Submit refinement request
    const result = await apiService.refine({
      session_id: currentSessionId,
      feedback,
    });

    addMessage({
      type: 'assistant',
      content: 'Refining your image based on your feedback...',
    });

    // Poll for completion
    const completedResult = await apiService.pollUntilComplete(result.session_id);

    if (completedResult.status === GenerationStatus.COMPLETED) {
      setCurrentSessionId(completedResult.session_id);
      
      addMessage({
        type: 'assistant',
        content: `Refined version (Iteration ${completedResult.iteration_number}). What else would you like to adjust?`,
        image_url: completedResult.image_url,
        session_id: completedResult.session_id,
        workflow: completedResult.workflow,
      });
    } else {
      addMessage({
        type: 'assistant',
        content: `Refinement failed: ${completedResult.error_message || 'Unknown error'}`,
      });
    }
  };

  const handleNewGeneration = () => {
    setCurrentSessionId(null);
    addMessage({
      type: 'assistant',
      content: 'Ready for a new generation! What would you like to create?',
    });
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">AI Design Agent</h1>
            <p className="text-sm text-gray-600">
              Natural language to image generation with agentic refinement
            </p>
          </div>
          {currentSessionId && (
            <button
              onClick={handleNewGeneration}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              New Generation
            </button>
          )}
        </div>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-4">
        <div className="max-w-4xl mx-auto space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-12">
              <h2 className="text-xl font-semibold text-gray-700 mb-2">
                Welcome to AI Design Agent
              </h2>
              <p className="text-gray-600 mb-6">
                Describe what you'd like to create and I'll generate it for you!
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-2xl mx-auto text-left">
                <div className="bg-white p-4 rounded-lg border border-gray-200">
                  <p className="text-sm text-gray-700">
                    "Create a product showcase with warm lighting and top-down view"
                  </p>
                </div>
                <div className="bg-white p-4 rounded-lg border border-gray-200">
                  <p className="text-sm text-gray-700">
                    "A close-up of a luxury watch with dramatic lighting"
                  </p>
                </div>
              </div>
            </div>
          )}

          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${
                message.type === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              <div
                className={`max-w-2xl rounded-lg px-4 py-3 ${
                  message.type === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-white text-gray-900 border border-gray-200'
                }`}
              >
                <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                
                {message.image_url && (
                  <div className="mt-3">
                    <ImageDisplay
                      imageUrl={message.image_url}
                      sessionId={message.session_id}
                    />
                  </div>
                )}
                
                {message.workflow && (
                  <div className="mt-3">
                    <WorkflowViewer workflow={message.workflow} />
                  </div>
                )}
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-white rounded-lg px-4 py-3 border border-gray-200">
                <div className="flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-sm text-gray-600">Processing...</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <form onSubmit={handleSubmit} className="max-w-4xl mx-auto">
          <div className="flex space-x-3">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                currentSessionId
                  ? "Describe what you'd like to change..."
                  : "Describe what you'd like to create..."
              }
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={isLoading}
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center space-x-2"
            >
              <Send className="w-4 h-4" />
              <span>{currentSessionId ? 'Refine' : 'Generate'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
