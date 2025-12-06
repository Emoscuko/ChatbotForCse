const axios = require('axios');
const logger = require('../utils/logger');
const config = require('../config');

const BACKEND_URL = config.backend.url;
const MAX_RETRIES = 3;
const RETRY_DELAY = 1000; // 1 second

class BackendClient {
  constructor() {
    this.baseURL = BACKEND_URL;
  }

  /**
   * Send message to backend chat API
   * @param {string} message - User message
   * @param {string} userId - Optional user identifier
   * @returns {Promise<{reply: string, source?: string}>}
   */
  async sendMessage(message, userId = null) {
    let lastError;

    for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
      try {
        logger.info(`[BackendClient] Sending message to backend (attempt ${attempt}/${MAX_RETRIES})`);
        
        const response = await axios.post(
          `${this.baseURL}/api/chat/`,
          {
            message: message,
            user_id: userId
          },
          {
            timeout: 30000, // 30 second timeout
            headers: {
              'Content-Type': 'application/json'
            }
          }
        );

        logger.info(`[BackendClient] Response received: ${JSON.stringify(response.data)}`);
        return response.data; // { reply: string, source?: string }

      } catch (error) {
        lastError = error;
        
        if (error.code === 'ECONNREFUSED') {
          logger.error(`[BackendClient] Backend not reachable (attempt ${attempt}/${MAX_RETRIES})`);
        } else if (error.response) {
          logger.error(`[BackendClient] Backend error ${error.response.status}: ${JSON.stringify(error.response.data)}`);
        } else if (error.request) {
          logger.error(`[BackendClient] No response from backend (attempt ${attempt}/${MAX_RETRIES})`);
        } else {
          logger.error(`[BackendClient] Request error: ${error.message}`);
        }

        // Don't retry on 4xx errors (client errors)
        if (error.response && error.response.status >= 400 && error.response.status < 500) {
          break;
        }

        // Wait before retrying (except on last attempt)
        if (attempt < MAX_RETRIES) {
          await this._sleep(RETRY_DELAY * attempt); // Exponential backoff
        }
      }
    }

    // All retries failed
    logger.error(`[BackendClient] All ${MAX_RETRIES} attempts failed`);
    throw new Error(`Backend API call failed after ${MAX_RETRIES} attempts: ${lastError.message}`);
  }

  /**
   * Get dining menu from backend
   * @returns {Promise<Object>}
   */
  async getDiningMenu() {
    try {
      const response = await axios.get(`${this.baseURL}/api/dining`, {
        timeout: 10000
      });
      return response.data;
    } catch (error) {
      logger.error(`[BackendClient] Failed to fetch dining menu: ${error.message}`);
      throw error;
    }
  }

  /**
   * Get announcements from backend
   * @returns {Promise<Array>}
   */
  async getAnnouncements() {
    try {
      const response = await axios.get(`${this.baseURL}/api/announcements`, {
        timeout: 10000
      });
      return response.data;
    } catch (error) {
      logger.error(`[BackendClient] Failed to fetch announcements: ${error.message}`);
      throw error;
    }
  }

  /**
   * Sleep for specified milliseconds
   * @param {number} ms 
   * @returns {Promise}
   */
  _sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

module.exports = new BackendClient();
