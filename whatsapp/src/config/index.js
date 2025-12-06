// Load environment variables from root .env file
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '../../../.env') });

module.exports = {
  // MongoDB Configuration
  mongo: {
    connectionString: process.env.MONGO_CONNECTION_STRING,
    dbName: process.env.MONGO_DB_NAME || 'ChatBotCse',
    messagesCollection: 'messages'
  },

  // WhatsApp Configuration
  whatsapp: {
    sessionName: process.env.SESSION_NAME || 'cse-bot-session',
    targetGroupName: process.env.TARGET_GROUP_NAME || 'CSE-3 Sohbet',
    // Support multiple groups - comma separated IDs
    targetGroupIds: process.env.TARGET_GROUP_ID 
      ? process.env.TARGET_GROUP_ID.split(',').map(id => id.trim())
      : [],
    phoneNumber: process.env.PHONE_NUMBER || '905441188507',
    botLid: process.env.BOT_LID || ''  // Bot's Linked ID for Business accounts
  },

  // Gemini AI Configuration
  gemini: {
    apiKey: process.env.GEMINI_API_KEY
  },

  // Backend API Configuration
  backend: {
    url: process.env.BACKEND_URL || 'http://127.0.0.1:8000'
  },

  // WPPConnect Options
  wppconnectOptions: {
    session: process.env.SESSION_NAME || 'cse-bot-session',
    headless: true,
    devtools: false,
    useChrome: true,
    debug: false,
    logQR: true, // Show QR in terminal
    browserArgs: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--disable-accelerated-2d-canvas',
      '--no-first-run',
      '--no-zygote',
      '--disable-gpu'
    ],
    autoClose: 0, // Never auto close
    puppeteerOptions: {
      userDataDir: './tokens/' + (process.env.SESSION_NAME || 'cse-bot-session')
    }
  }
};
