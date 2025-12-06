import api from './api';
import { IAnnouncement, IFeedItem, IMenuItem, IPaginatedResponse } from '../types';

/**
 * Feed Service - Handles news, announcements, and menu data
 */
class FeedService {
  /**
   * Get feed items (news, events, etc.)
   */
  async getFeed(page: number = 1, pageSize: number = 20): Promise<IFeedItem[]> {
    const response = await api.get<IPaginatedResponse<IFeedItem>>(
      `/feed?page=${page}&pageSize=${pageSize}`
    );

    if (response.success && response.data) {
      return response.data.items;
    }

    // Return mock data if API fails
    return this.getMockFeed();
  }

  /**
   * Get announcements
   */
  async getAnnouncements(): Promise<IAnnouncement[]> {
    const response = await api.get<IAnnouncement[]>('/announcements');

    if (response.success && response.data) {
      return response.data;
    }

    // Return mock data if API fails
    return this.getMockAnnouncements();
  }

  /**
   * Get today's menu
   */
  async getTodayMenu(): Promise<IMenuItem | null> {
    const response = await api.get<IMenuItem>('/menu/today');

    if (response.success && response.data) {
      return response.data;
    }

    return null;
  }

  /**
   * Get weekly menu
   */
  async getWeeklyMenu(): Promise<IMenuItem[]> {
    const response = await api.get<IMenuItem[]>('/menu/weekly');

    if (response.success && response.data) {
      return response.data;
    }

    return [];
  }

  /**
   * Search feed items
   */
  async search(query: string): Promise<IFeedItem[]> {
    const response = await api.get<IFeedItem[]>(`/feed/search?q=${encodeURIComponent(query)}`);

    if (response.success && response.data) {
      return response.data;
    }

    return [];
  }

  /**
   * Mock feed data for offline/development
   */
  private getMockFeed(): IFeedItem[] {
    return [
      {
        id: '1',
        title: 'Yemekhane Menüsü Güncellendi',
        summary: 'Bu haftanın yemek menüsü yayınlandı.',
        date: new Date().toISOString(),
        type: 'menu',
      },
      {
        id: '2',
        title: 'Final Sınavları Yaklaşıyor',
        summary: 'Final sınav programı açıklandı.',
        date: new Date().toISOString(),
        type: 'event',
      },
      {
        id: '3',
        title: 'Bölüm Haberleri',
        summary: 'CSE bölümünden son gelişmeler.',
        date: new Date().toISOString(),
        type: 'news',
      },
    ];
  }

  /**
   * Mock announcements for offline/development
   */
  private getMockAnnouncements(): IAnnouncement[] {
    return [
      {
        id: '1',
        title: 'Kayıt Yenileme Tarihleri',
        content: 'Bahar dönemi kayıt yenileme işlemleri başlamıştır.',
        date: new Date().toISOString(),
        isImportant: true,
        category: 'academic',
      },
      {
        id: '2',
        title: 'Kütüphane Çalışma Saatleri',
        content: 'Final döneminde kütüphane 7/24 açık olacaktır.',
        date: new Date().toISOString(),
        isImportant: false,
        category: 'general',
      },
      {
        id: '3',
        title: 'Staj Başvuruları',
        content: 'Yaz stajı başvuruları için son tarih yaklaşıyor.',
        date: new Date().toISOString(),
        isImportant: true,
        category: 'academic',
      },
    ];
  }
}

// Export singleton instance
export const feedService = new FeedService();
export default feedService;
