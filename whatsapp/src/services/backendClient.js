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

// --- SINGLETON IMPLEMENTATION ---
// By exporting 'new BackendClient()' instead of the class itself, we ensure:
// 1. Node.js executes the constructor only ONCE (when the file is first required).
// 2. Node.js caches this specific object instance.
// 3. Every other file in your app gets this exact same instance.
module.exports = new BackendClient();

/*
  Why is using a Singleton important here?
Memory Efficiency: Without a Singleton, every time you 
imported this file to send a message, you would create 
a new BackendClient object in memory. While small, doing 
this thousands of times adds unnecessary work for the Garbage 
Collector. A Singleton ensures only one object exists for the 
entire lifetime of the app.

Shared Configuration: It ensures consistency. Every part of 
your application (the bot listener, the cron jobs, the API routes) 
uses the exact same client with the exact same BACKEND_URL.

Connection Optimization (Critical for HTTP): If you later upgrade 
this code to use a custom Axios instance (e.g., to enable "Keep-Alive" 
or persistent TCP connections), a Singleton is mandatory. If you didn't use 
a Singleton, you would open a brand new TCP handshake for every single chat 
message, which would significantly slow down your bot.
*/