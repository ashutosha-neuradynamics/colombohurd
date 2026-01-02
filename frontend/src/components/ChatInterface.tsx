import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';
import ChatMessage from './ChatMessage';
import './ChatInterface.css';

const ChatInterface: React.FC = () => {
  const { messages, isConnected, isConnecting, error, sendMessage } = useWebSocket();
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim()) {
      sendMessage(inputValue.trim());
      setInputValue('');
      if (inputRef.current) {
        inputRef.current.style.height = 'auto';
      }
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInputValue(e.target.value);
    e.target.style.height = 'auto';
    e.target.style.height = `${Math.min(e.target.scrollHeight, 120)}px`;
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <div className="header-content">
          <h1>Colombo & Hurd Law</h1>
          <p>Immigration Intake Assistant</p>
        </div>
        <div className="connection-status">
          <div className={`status-indicator ${isConnected ? 'connected' : isConnecting ? 'connecting' : 'disconnected'}`} />
          <span>{isConnected ? 'Connected' : isConnecting ? 'Connecting...' : 'Ready'}</span>
        </div>
      </div>

      <div className="chat-disclaimer">
        <strong>Disclaimer:</strong> I am an AI assistant helping with intake information collection. 
        I am NOT a lawyer and cannot provide legal advice. All information provided is for intake 
        purposes only. An attorney will review your case and provide legal guidance.
      </div>

      <div className="chat-messages">
        {messages.length === 0 && !isConnecting && !error && (
          <div className="welcome-message">
            <p>Welcome! I'm here to help you with the visa intake process.</p>
            <p>Type your message below to get started.</p>
          </div>
        )}
        {messages.map((message, index) => (
          <ChatMessage key={index} message={message} />
        ))}
        {error && (
          <div className="error-message">
            <p>{error}</p>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-form" onSubmit={handleSubmit}>
        <div className="input-container">
          <textarea
            ref={inputRef}
            value={inputValue}
            onChange={handleInputChange}
            onKeyPress={handleKeyPress}
            placeholder={isConnected ? "Type your message..." : isConnecting ? "Connecting..." : "Type your message to start..."}
            disabled={isConnecting}
            rows={1}
            className="chat-input"
          />
          <button
            type="submit"
            disabled={isConnecting || !inputValue.trim()}
            className="send-button"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>
      </form>
    </div>
  );
};

export default ChatInterface;

