import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User, Lightbulb, FileText, Briefcase, TrendingUp, MessageCircle, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

const AIAssistant = () => {
  const { token } = useAuth();
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      content: "Hi! I'm your AI Career Assistant. I can help you with resume improvement, interview preparation, career guidance, and skill development. What would you like to discuss today?",
      timestamp: new Date(),
      suggestions: [
        "Can you review my resume?",
        "How do I prepare for interviews?",
        "What skills should I develop?",
        "Help me with career planning"
      ]
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState('general');
  const messagesEndRef = useRef(null);

  const categories = [
    { id: 'general', name: 'General Chat', icon: MessageCircle, color: 'bg-blue-500' },
    { id: 'resume', name: 'Resume Help', icon: FileText, color: 'bg-green-500' },
    { id: 'interview', name: 'Interview Prep', icon: Briefcase, color: 'bg-purple-500' },
    { id: 'career', name: 'Career Guidance', icon: TrendingUp, color: 'bg-orange-500' },
    { id: 'skills', name: 'Skill Development', icon: Lightbulb, color: 'bg-pink-500' }
  ];

  const quickPrompts = {
    general: [
      "What career advice do you have for me?",
      "How can I improve my professional profile?",
      "What are current job market trends?",
      "Help me set career goals"
    ],
    resume: [
      "Review my resume for improvements",
      "How can I make my resume ATS-friendly?",
      "What sections should I include in my resume?",
      "Help me quantify my achievements"
    ],
    interview: [
      "Prepare me for a software engineer interview",
      "What questions should I ask the interviewer?",
      "How do I handle behavioral questions?",
      "Tips for virtual interviews"
    ],
    career: [
      "Should I change my career path?",
      "How do I transition to a new industry?",
      "What are good career advancement strategies?",
      "Help me find my ideal role"
    ],
    skills: [
      "What skills are in demand for my field?",
      "How do I learn new technical skills?",
      "Recommend certifications for my career",
      "Create a learning roadmap for me"
    ]
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = async (message = inputMessage) => {
    if (!message.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: message,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await fetch('/api/assistant/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          message: message,
          context: {
            category: selectedCategory,
            conversation_context: messages.slice(-4) // Last 2 exchanges for context
          }
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: data.answer,
        timestamp: new Date(),
        confidence: data.confidence,
        sources: data.sources || [],
        suggestions: data.suggestions || []
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: "I'm sorry, I encountered an error processing your message. Please try again or rephrase your question.",
        timestamp: new Date(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleQuickPrompt = (prompt) => {
    sendMessage(prompt);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white p-6">
            <div className="flex items-center gap-3">
              <div className="bg-white/20 rounded-full p-3">
                <Bot className="h-8 w-8" />
              </div>
              <div>
                <h1 className="text-2xl font-bold">AI Career Assistant</h1>
                <p className="text-blue-100">Your personal career guidance companion</p>
              </div>
            </div>
          </div>

          <div className="flex h-[600px]">
            {/* Sidebar */}
            <div className="w-80 bg-gray-50 border-r border-gray-200 p-4">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Categories</h3>
              
              <div className="space-y-2 mb-6">
                {categories.map((category) => {
                  const Icon = category.icon;
                  return (
                    <button
                      key={category.id}
                      onClick={() => setSelectedCategory(category.id)}
                      className={`w-full flex items-center gap-3 p-3 rounded-lg text-left transition-colors ${
                        selectedCategory === category.id
                          ? 'bg-blue-100 text-blue-700 border border-blue-200'
                          : 'hover:bg-gray-100 text-gray-600'
                      }`}
                    >
                      <div className={`p-1.5 rounded-md ${category.color} text-white`}>
                        <Icon className="h-4 w-4" />
                      </div>
                      <span className="text-sm font-medium">{category.name}</span>
                    </button>
                  );
                })}
              </div>

              <h3 className="text-sm font-semibold text-gray-700 mb-3">Quick Prompts</h3>
              <div className="space-y-2">
                {quickPrompts[selectedCategory]?.map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => handleQuickPrompt(prompt)}
                    className="w-full text-left p-2 text-xs text-gray-600 hover:bg-gray-100 rounded-lg border border-gray-200 transition-colors"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>

            {/* Chat Area */}
            <div className="flex-1 flex flex-col">
              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-6 space-y-4">
                <AnimatePresence>
                  {messages.map((message) => (
                    <motion.div
                      key={message.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className={`flex gap-4 ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                      {message.type === 'assistant' && (
                        <div className="flex-shrink-0">
                          <div className="bg-blue-600 rounded-full p-2">
                            <Bot className="h-5 w-5 text-white" />
                          </div>
                        </div>
                      )}
                      
                      <div className={`max-w-2xl ${message.type === 'user' ? 'order-1' : ''}`}>
                        <div className={`rounded-2xl px-4 py-3 ${
                          message.type === 'user'
                            ? 'bg-blue-600 text-white'
                            : message.isError
                            ? 'bg-red-50 text-red-700 border border-red-200'
                            : 'bg-gray-100 text-gray-800'
                        }`}>
                          <p className="whitespace-pre-wrap">{message.content}</p>
                          
                          {message.confidence && (
                            <div className="mt-2 text-xs opacity-70">
                              Confidence: {Math.round(message.confidence * 100)}%
                            </div>
                          )}
                        </div>

                        {message.suggestions && message.suggestions.length > 0 && (
                          <div className="mt-3 flex flex-wrap gap-2">
                            {message.suggestions.map((suggestion, index) => (
                              <button
                                key={index}
                                onClick={() => handleQuickPrompt(suggestion)}
                                className="px-3 py-1 text-xs bg-blue-50 text-blue-700 rounded-full hover:bg-blue-100 transition-colors"
                              >
                                {suggestion}
                              </button>
                            ))}
                          </div>
                        )}

                        {message.sources && message.sources.length > 0 && (
                          <div className="mt-3">
                            <details className="text-xs text-gray-500">
                              <summary className="cursor-pointer hover:text-gray-700">
                                View sources ({message.sources.length})
                              </summary>
                              <div className="mt-2 space-y-1">
                                {message.sources.map((source, index) => (
                                  <div key={index} className="p-2 bg-gray-50 rounded border-l-2 border-blue-200">
                                    <div className="font-medium">{source.category}</div>
                                    <div className="text-gray-600">{source.content}</div>
                                  </div>
                                ))}
                              </div>
                            </details>
                          </div>
                        )}

                        <div className="mt-1 text-xs text-gray-500">
                          {message.timestamp.toLocaleTimeString()}
                        </div>
                      </div>

                      {message.type === 'user' && (
                        <div className="flex-shrink-0">
                          <div className="bg-gray-600 rounded-full p-2">
                            <User className="h-5 w-5 text-white" />
                          </div>
                        </div>
                      )}
                    </motion.div>
                  ))}
                </AnimatePresence>

                {isLoading && (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex gap-4 justify-start"
                  >
                    <div className="flex-shrink-0">
                      <div className="bg-blue-600 rounded-full p-2">
                        <Bot className="h-5 w-5 text-white" />
                      </div>
                    </div>
                    <div className="bg-gray-100 rounded-2xl px-4 py-3">
                      <div className="flex items-center gap-2 text-gray-600">
                        <Loader2 className="h-4 w-4 animate-spin" />
                        <span>Thinking...</span>
                      </div>
                    </div>
                  </motion.div>
                )}

                <div ref={messagesEndRef} />
              </div>

              {/* Input Area */}
              <div className="border-t border-gray-200 p-4">
                <div className="flex gap-3">
                  <div className="flex-1">
                    <textarea
                      value={inputMessage}
                      onChange={(e) => setInputMessage(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder="Ask me anything about your career, resume, or job search..."
                      className="w-full px-4 py-3 border border-gray-300 rounded-xl resize-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      rows={1}
                      disabled={isLoading}
                    />
                  </div>
                  <button
                    onClick={() => sendMessage()}
                    disabled={!inputMessage.trim() || isLoading}
                    className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
                  >
                    <Send className="h-4 w-4" />
                    Send
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIAssistant;
