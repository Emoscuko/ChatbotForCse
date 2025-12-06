export * from './IMessage';
export * from './IAnnouncement';

export interface IUser {
  id: string;
  email: string;
  name: string;
  avatar?: string;
}

export interface IApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface IPaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}
