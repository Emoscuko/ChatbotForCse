export interface IAnnouncement {
  id: string;
  title: string;
  content: string;
  date: string;
  isImportant: boolean;
  category?: 'academic' | 'event' | 'general';
  author?: string;
  link?: string;
}

export interface IFeedItem {
  id: string;
  title: string;
  summary: string;
  date: string;
  type: 'news' | 'event' | 'menu' | 'announcement';
  imageUrl?: string;
  link?: string;
}

export interface IMenuItem {
  id: string;
  date: string;
  meals: {
    breakfast?: string[];
    lunch?: string[];
    dinner?: string[];
  };
}
