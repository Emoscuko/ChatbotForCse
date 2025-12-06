// API Configuration
const DEV_API_URL = 'http://192.168.1.100:8000'; // Bilgisayarınızın yerel IP'si
const PROD_API_URL = 'https://api.csechatbot.com';

export const Config = {
  // API Settings
  API_URL: __DEV__ ? DEV_API_URL : PROD_API_URL,
  API_VERSION: 'v1',
  API_TIMEOUT: 30000, // 30 seconds

  // WebSocket Settings
  WS_URL: __DEV__ ? 'ws://192.168.1.100:8000/ws' : 'wss://api.csechatbot.com/ws',
  WS_RECONNECT_INTERVAL: 5000,
  WS_MAX_RECONNECT_ATTEMPTS: 5,

  // App Settings
  APP_NAME: 'CSE Chatbot',
  APP_VERSION: '1.0.0',

  // Storage Keys
  STORAGE_KEYS: {
    AUTH_TOKEN: '@cse_auth_token',
    USER_DATA: '@cse_user_data',
    SETTINGS: '@cse_settings',
    CHAT_HISTORY: '@cse_chat_history',
  },

  // Pagination
  DEFAULT_PAGE_SIZE: 20,

  // Feature Flags
  FEATURES: {
    ENABLE_NOTIFICATIONS: true,
    ENABLE_DARK_MODE: true,
    ENABLE_OFFLINE_MODE: false,
  },
};

export const getApiUrl = (endpoint: string): string => {
  return `${Config.API_URL}/api/${Config.API_VERSION}${endpoint}`;
};

export default Config;
