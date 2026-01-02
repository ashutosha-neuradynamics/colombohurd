import { useState, useEffect, useRef, useCallback } from 'react';
import { ChatMessage, WebSocketMessage, ChatState } from '../types';

const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/api/ws/chat';

export const useWebSocket = () => {
  const [state, setState] = useState<ChatState>({
    messages: [],
    isConnected: false,
    isConnecting: false,
    sessionId: null,
    caseId: null,
    error: null,
  });

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const sessionIdRef = useRef<string | null>(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return true;
    }

    if (wsRef.current?.readyState === WebSocket.CONNECTING) {
      return false;
    }

    setState(prev => ({ ...prev, isConnecting: true, error: null }));

    try {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('WebSocket connected');
        setState(prev => ({
          ...prev,
          isConnected: true,
          isConnecting: false,
          error: null,
        }));
        reconnectAttempts.current = 0;

        ws.send(JSON.stringify({ type: 'init' }));
      };

      ws.onmessage = (event) => {
        try {
          const data: WebSocketMessage = JSON.parse(event.data);

          if (data.type === 'session') {
            const sessionId = data.session_id || null;
            sessionIdRef.current = sessionId;
            setState(prev => ({
              ...prev,
              sessionId: sessionId,
            }));
          } else if (data.type === 'message') {
            const newMessage: ChatMessage = {
              role: data.role || 'assistant',
              content: data.content || '',
              timestamp: new Date(),
            };

            setState(prev => ({
              ...prev,
              messages: [...prev.messages, newMessage],
              caseId: data.case_id || prev.caseId,
            }));
          } else if (data.type === 'error') {
            setState(prev => ({
              ...prev,
              error: data.message || 'An error occurred',
            }));
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setState(prev => ({
          ...prev,
          error: 'Connection error. Please try again.',
          isConnecting: false,
        }));
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setState(prev => ({
          ...prev,
          isConnected: false,
          isConnecting: false,
        }));

        if (reconnectAttempts.current < maxReconnectAttempts && sessionIdRef.current) {
          reconnectAttempts.current += 1;
          const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000);
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, delay);
        } else if (reconnectAttempts.current >= maxReconnectAttempts) {
          setState(prev => ({
            ...prev,
            error: 'Unable to connect. Please try again.',
          }));
        }
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      setState(prev => ({
        ...prev,
        error: 'Failed to connect. Please check your connection.',
        isConnecting: false,
      }));
    }
  }, []);

  const sendMessage = useCallback((message: string) => {
    const userMessage: ChatMessage = {
      role: 'user',
      content: message,
      timestamp: new Date(),
    };

    setState(prev => ({
      ...prev,
      messages: [...prev.messages, userMessage],
    }));

    const send = () => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'message',
          message: message,
        }));
      } else {
        setState(prev => ({
          ...prev,
          error: 'Failed to send message. Please try again.',
        }));
      }
    };

    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      if (wsRef.current?.readyState === WebSocket.CONNECTING) {
        wsRef.current.addEventListener('open', send, { once: true });
      } else {
        connect();
        const checkConnection = setInterval(() => {
          if (wsRef.current?.readyState === WebSocket.OPEN) {
            clearInterval(checkConnection);
            send();
          } else if (wsRef.current?.readyState === WebSocket.CLOSED) {
            clearInterval(checkConnection);
            setState(prev => ({
              ...prev,
              error: 'Connection failed. Please try again.',
            }));
          }
        }, 100);

        setTimeout(() => {
          clearInterval(checkConnection);
          if (wsRef.current?.readyState !== WebSocket.OPEN) {
            setState(prev => ({
              ...prev,
              error: 'Connection timeout. Please try again.',
            }));
          }
        }, 10000);
      }
    } else {
      send();
    }
  }, [connect]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  }, []);

  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    ...state,
    sendMessage,
    connect,
    disconnect,
  };
};

