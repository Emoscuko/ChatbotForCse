const axios = require('axios');
const logger = require('../utils/logger');
const config = require('../config');

const BACKEND_URL = config.backend.url;
const MAX_RETRIES = 3;
const RETRY_DELAY = 1000;

class BackendClient {
  constructor() {
    this.baseURL = BACKEND_URL;
  }

  /**
   * Send full message context to backend.
   * Backend will save history and decide if a reply is needed.
   */
  async sendMessage(context) {
    let lastError;

    // Map JS camelCase to Python snake_case
    const payload = {
        message: context.message,
        user_id: context.userId,
        sender_name: context.senderName,
        group_id: context.groupId,
        group_name: context.groupName,
        timestamp: context.timestamp,
        is_mention: context.isMention
    };

    for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
      try {
        const response = await axios.post(
          `${this.baseURL}/api/chat/`,
          payload,
          {
            timeout: 30000,
            headers: { 'Content-Type': 'application/json' }
          }
        );

        return response.data; // { reply: "...", should_reply: true/false }

      } catch (error) {
        lastError = error;
        
        if (error.code === 'ECONNREFUSED') {
            logger.error(`[BackendClient] Backend unreachable`);
        } else {
            logger.error(`[BackendClient] Error: ${error.message}`);
        }

        // Don't retry on 4xx errors
        if (error.response && error.response.status >= 400 && error.response.status < 500) {
          break;
        }
        
        if (attempt < MAX_RETRIES) {
          await this._sleep(RETRY_DELAY * attempt);
        }
      }
    }
    throw new Error(`Backend API call failed: ${lastError.message}`);
  }

  _sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

module.exports = new BackendClient();