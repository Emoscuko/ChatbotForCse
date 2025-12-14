const wppconnect = require('@wppconnect-team/wppconnect');
const config = require('../config');
const backendClient = require('../services/backendClient');

/**
 * WhatsAppClient Class
 * * This class acts as the interface between the WhatsApp Web protocol (via Puppeteer)
 * and the application backend. It handles:
 * 1. Authentication (QR Code scanning).
 * 2. Listening for incoming messages.
 * 3. Forwarding message context to the backend for AI processing.
 * 4. Sending replies back to WhatsApp when instructed by the backend.
 */
class WhatsAppClient {
  constructor() {
    this.client = null;         // The WPPConnect instance
    this.targetGroupIds = [];   // Array of allowed Group IDs to listen to
    this.botLid = null;         // The Bot's own ID (used to detect if someone mentioned us)
  }

  /**
   * Initialize and start the WhatsApp client.
   * This launches the browser session and generates the QR code.
   */
  async start() {
    try {
      console.log('🚀 Starting WhatsApp Client...');
      console.log('📱 Please scan the QR code with your phone');
      console.log(`📞 Phone Number: ${config.whatsapp.phoneNumber}`);
      console.log(`🎯 Target Group: "${config.whatsapp.targetGroupName}"`);
      console.log('');

      // Create the client with options from config
      this.client = await wppconnect.create({
        ...config.wppconnectOptions,
        // Callback when QR code is generated (prints to console)
        catchQR: (base64Qr, asciiQR, attempts) => {
          console.log('═══════════════════════════════════════');
          console.log('         SCAN QR CODE WITH PHONE       ');
          console.log('═══════════════════════════════════════');
          console.log(asciiQR);
          console.log(`Attempt: ${attempts}`);
          console.log('═══════════════════════════════════════');
        },
        // Callback for session status updates
        statusFind: (statusSession, session) => {
          console.log(`📊 Status: ${statusSession} | Session: ${session}`);
        },
        // Callback for loading screen percentage (headless browser)
        onLoadingScreen: (percent, message) => {
          console.log(`⏳ Loading: ${percent}% - ${message}`);
        }
      });

      // Attach message listeners
      await this.setupEventHandlers();
      
      // Determine which groups to listen to:
      // Priority 1: Hardcoded IDs in config
      if (config.whatsapp.targetGroupIds && config.whatsapp.targetGroupIds.length > 0) {
        this.targetGroupIds = config.whatsapp.targetGroupIds;
        console.log(`🎯 Using ${this.targetGroupIds.length} target group(s):`);
        this.targetGroupIds.forEach((id, index) => {
          console.log(`   ${index + 1}. ${id}`);
        });
      } else {
        // Priority 2: Search for the group by name
        await this.findTargetGroup();
      }
      
      // identifying the bot itself (essential for mention detection)
      await this.getBotInfo();

      console.log('');
      console.log('✅ WhatsApp Client is ready!');
      console.log('👂 Listening for messages...');
      
      return this.client;
    } catch (error) {
      console.error('❌ Error starting WhatsApp client:', error.message);
      throw error;
    }
  }

  /**
   * Retrieves the Bot's own identification info.
   * WPPConnect object structure can vary, so we try multiple properties.
   */
  async getBotInfo() {
    try {
      const hostDevice = await this.client.getHostDevice();
      
      // Try different property paths to find the Serialized ID (e.g., 905551234567@c.us)
      this.botLid = hostDevice.wid?._serialized || 
                    hostDevice.wid?.user || 
                    hostDevice.id?._serialized ||
                    hostDevice.id?.user ||
                    hostDevice.pushname;
      
      // Fallback: If hostDevice failed, try getWid()
      if (!this.botLid || this.botLid === 'undefined') {
        try {
          const me = await this.client.getWid();
          this.botLid = me._serialized || me.user || me;
        } catch (e) {
          console.log('⚠️ Could not get WID');
        }
      }
      
      console.log(`🤖 Bot ID: ${this.botLid}`);
    } catch (error) {
      console.error('❌ Error getting bot info:', error.message);
      // Ultimate fallback: Use the phone number from config
      this.botLid = config.whatsapp.phoneNumber;
    }
  }

  /**
   * Search logic to find the group ID based on the string name in config.
   * Useful when you don't know the long ID (e.g., 12036304@g.us) beforehand.
   */
  async findTargetGroup() {
    try {
      // Wait 3 seconds to ensure chat list sync is complete after login
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      let chats = [];
      try {
        chats = await this.client.listChats();
      } catch (e) {
        // Fallback for older WPPConnect versions
        chats = await this.client.getAllChats();
      }
      
      // Filter strictly for groups
      const groups = chats.filter(chat => chat.isGroup);
      
      // Find the group where name matches config (case-insensitive)
      const targetGroup = groups.find(chat => 
        chat.name?.toLowerCase().includes(config.whatsapp.targetGroupName.toLowerCase())
      );

      if (targetGroup) {
        const groupId = targetGroup.id._serialized || targetGroup.id;
        this.targetGroupIds = [groupId];
        console.log(`✅ Found target group: "${targetGroup.name}" (${groupId})`);
      } else {
        console.log(`⚠️ Target group "${config.whatsapp.targetGroupName}" not found in ${groups.length} groups.`);
      }
    } catch (error) {
      console.error('❌ Error finding target group:', error.message);
    }
  }

  /**
   * Register event listeners for the WPPConnect client.
   */
  async setupEventHandlers() {
    // Listener: Incoming Messages
    this.client.onMessage(async (message) => {
      try {
        await this.handleMessage(message);
      } catch (error) {
        console.error('❌ Error handling message:', error.message);
      }
    });

    // Listener: Connection State (handling disconnections)
    this.client.onStateChange((state) => {
      console.log(`🔄 Connection state changed: ${state}`);
      // 'CONFLICT' usually means WhatsApp Web is open in another tab/window
      if (state === 'CONFLICT' || state === 'UNLAUNCHED') {
        this.client.useHere(); // Force connection to this instance
      }
    });
  }

  /**
   * Main logic for processing incoming messages.
   * 1. Filters for target group.
   * 2. Packages message data.
   * 3. Sends to Backend.
   * 4. Replies only if Backend instructs to do so.
   */
  async handleMessage(message) {
    // Ignore messages sent by the bot itself
    if (message.isFromMe) return;
    
    // Only process group messages (ignore DMs)
    if (message.isGroupMsg) {
      const messageGroupId = message.chatId || message.from;
      
      // Security Check: Ensure message is from an allowed group
      const isTargetGroup = this.targetGroupIds.includes(messageGroupId);
      
      if (isTargetGroup) {
        // Extract metadata
        const groupName = message.chat?.name || (this.targetGroupId === messageGroupId ? config.whatsapp.targetGroupName : messageGroupId);
        const senderName = message.sender?.pushname || message.notifyName || 'Bilinmeyen';
        const senderId = message.sender?.id?._serialized || message.from;
        
        console.log(`📩 Group Msg [${groupName}]: ${senderName} says: ${message.body?.substring(0, 50)}...`);

        // Check if the bot was mentioned (for logs or special flagging)
        const isMentioned = this.checkBotMention(message);
        
        // Prepare context payload for the central backend
        const context = {
            message: message.body || '',
            userId: senderId,
            senderName: senderName,
            groupId: messageGroupId,
            groupName: groupName,
            timestamp: message.timestamp, 
            isMention: isMentioned
        };

        try {
          // Send to backend (LLM/Database layer)
          const response = await backendClient.sendMessage(context);
          
          // DECISION POINT: The backend decides if a reply is needed.
          if (response.should_reply && response.reply) {
            console.log(`🤖 AI Decided to Reply: ${response.reply.substring(0, 50)}...`);
            await this.replyToMessage(message.id, messageGroupId, response.reply);
          }
        } catch (apiError) {
          console.error(`❌ Backend API error: ${apiError.message}`);
          // Fallback: If the user specifically asked for help (mentioned us) and the server is down, apologize.
          if (isMentioned) {
             await this.replyToMessage(message.id, messageGroupId, "⚠️ Sistem hatası: Backend'e ulaşılamıyor.");
          }
        }
      }
    }
  }

  /**
   * Detects if the bot is mentioned in the message.
   * Checks:
   * 1. Native WhatsApp mentions (blue text).
   * 2. Text patterns like "@90555..."
   * 3. Keywords like "@csebot"
   */
  checkBotMention(message) {
    const body = message.body || '';
    const phoneNumber = config.whatsapp.phoneNumber; 
    const botLid = config.whatsapp.botLid;           
    
    // 1. Check Native Mentions (JID list provided by WhatsApp)
    if (message.mentionedJidList && message.mentionedJidList.length > 0) {
      for (const jid of message.mentionedJidList) {
        if (phoneNumber && jid.includes(phoneNumber)) return true;
        if (botLid && jid.includes(botLid)) return true;
      }
    }
    
    // 2. Check Text Pattern Mentions (@12345...) - Manual parsing
    const mentionPattern = /@(\d+)/g;
    const mentions = body.match(mentionPattern);
    if (mentions) {
      for (const mention of mentions) {
        const num = mention.replace('@', '');
        if (phoneNumber && num === phoneNumber) return true;
        if (botLid && num === botLid) return true;
      }
    }
    
    // 3. Check specific keywords or nicknames
    const lowerBody = body.toLowerCase();
    if (lowerBody.includes('@csebot') || 
        lowerBody.includes('@cse bot') ||
        lowerBody.includes('aideniz') ||
        lowerBody.includes('@bot')) {
      return true;
    }
    
    return false;
  }

  // --- Wrapper Functions for WPPConnect API ---

  async sendMessage(to, text) {
    try {
      return await this.client.sendText(to, text);
    } catch (error) {
      console.error('❌ Error sending message:', error.message);
      throw error;
    }
  }

  async replyToMessage(messageId, chatId, text) {
    try {
      // 'reply' function quotes the original message
      return await this.client.reply(chatId, text, messageId);
    } catch (error) {
      console.error('❌ Error replying to message:', error.message);
      throw error;
    }
  }

  async close() {
    if (this.client) {
      await this.client.close();
      console.log('👋 WhatsApp client closed');
    }
  }
}

module.exports = new WhatsAppClient();