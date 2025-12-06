import api from './api';
import { IMessage, IChatResponse } from '../types';

/**
 * Chat Service - Handles all chat-related API calls
 */
class ChatService {
  /**
   * Send a message to the chatbot
   */
  async sendMessage(message: string): Promise<IChatResponse | null> {
    const response = await api.post<IChatResponse>('/chat', { message });

    if (response.success && response.data) {
      return response.data;
    }

    return null;
  }

  /**
   * Get chat history
   */
  async getChatHistory(): Promise<IMessage[]> {
    const response = await api.get<IMessage[]>('/chat/history');

    if (response.success && response.data) {
      return response.data;
    }

    return [];
  }

  /**
   * Clear chat history
   */
  async clearHistory(): Promise<boolean> {
    const response = await api.delete('/chat/history');
    return response.success;
  }

  /**
   * Get suggested questions
   */
  async getSuggestions(): Promise<string[]> {
    const response = await api.get<string[]>('/chat/suggestions');

    if (response.success && response.data) {
      return response.data;
    }

    // Return default suggestions if API fails
    return [
      'Bugün yemekte ne var?',
      'Final sınavları ne zaman?',
      'Kütüphane kaçta kapanıyor?',
      'Ders programım nasıl?',
    ];
  }

  /**
   * Rate a bot response
   */
  async rateResponse(messageId: string, rating: 'up' | 'down'): Promise<boolean> {
    const response = await api.post('/chat/rate', { messageId, rating });
    return response.success;
  }

  /**
   * Create a new message object
   */
  createMessage(text: string, sender: 'user' | 'bot'): IMessage {
    return {
      id: Date.now().toString(),
      text,
      sender,
      timestamp: new Date(),
      status: sender === 'user' ? 'sending' : 'sent',
    };
  }
}

// Export singleton instance
export const chatService = new ChatService();
export default chatService;
