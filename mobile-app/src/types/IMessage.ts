export interface IMessage {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  status?: 'sending' | 'sent' | 'error';
}

export interface IChatResponse {
  message: string;
  sources?: string[];
  confidence?: number;
}
