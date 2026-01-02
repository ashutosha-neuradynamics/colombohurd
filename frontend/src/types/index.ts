export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: Date;
}

export interface WebSocketMessage {
  type: 'message' | 'session' | 'error' | 'init';
  role?: 'user' | 'assistant';
  content?: string;
  session_id?: string;
  case_id?: number;
  status?: string;
  message?: string;
}

export interface ChatState {
  messages: ChatMessage[];
  isConnected: boolean;
  isConnecting: boolean;
  sessionId: string | null;
  caseId: number | null;
  error: string | null;
}


