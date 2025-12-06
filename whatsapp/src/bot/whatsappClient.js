const wppconnect = require('@wppconnect-team/wppconnect');
const config = require('../config');
const messageService = require('../services/messageService');
const backendClient = require('../services/backendClient');

class WhatsAppClient {
  constructor() {
    this.client = null;
    this.targetGroupIds = []; // Support multiple groups
    this.botLid = null; // Bot's Linked ID for mention detection
  }

  /**
   * Initialize and start the WhatsApp client
   */
  async start() {
    try {
      console.log('🚀 Starting WhatsApp Client...');
      console.log('📱 Please scan the QR code with your phone');
      console.log(`📞 Phone Number: ${config.whatsapp.phoneNumber}`);
      console.log(`🎯 Target Group: "${config.whatsapp.targetGroupName}"`);
      console.log('');

      this.client = await wppconnect.create({
        ...config.wppconnectOptions,
        catchQR: (base64Qr, asciiQR, attempts) => {
          console.log('═══════════════════════════════════════');
          console.log('         SCAN QR CODE WITH PHONE       ');
          console.log('═══════════════════════════════════════');
          console.log(asciiQR);
          console.log(`Attempt: ${attempts}`);
          console.log('═══════════════════════════════════════');
        },
        statusFind: (statusSession, session) => {
          console.log(`📊 Status: ${statusSession} | Session: ${session}`);
        },
        onLoadingScreen: (percent, message) => {
          console.log(`⏳ Loading: ${percent}% - ${message}`);
        }
      });

      await this.setupEventHandlers();
      
      // Check if we have direct group IDs in config
      if (config.whatsapp.targetGroupIds && config.whatsapp.targetGroupIds.length > 0) {
        this.targetGroupIds = config.whatsapp.targetGroupIds;
        console.log(`🎯 Using ${this.targetGroupIds.length} target group(s):`);
        this.targetGroupIds.forEach((id, index) => {
          console.log(`   ${index + 1}. ${id}`);
        });
      } else {
        await this.findTargetGroup();
      }
      
      await this.getBotInfo();

      console.log('');
      console.log('✅ WhatsApp Client is ready!');
      console.log('👂 Listening for messages...');
      console.log('🤖 AI Pipeline: ACTIVE - Bot will respond when mentioned with @');
      
      return this.client;
    } catch (error) {
      console.error('❌ Error starting WhatsApp client:', error.message);
      throw error;
    }
  }

  /**
   * Get bot's own info for mention detection
   */
  async getBotInfo() {
    try {
      const hostDevice = await this.client.getHostDevice();
      console.log('📱 Host Device Info:', JSON.stringify(hostDevice, null, 2));
      
      // Try different ways to get bot ID
      this.botLid = hostDevice.wid?._serialized || 
                    hostDevice.wid?.user || 
                    hostDevice.id?._serialized ||
                    hostDevice.id?.user ||
                    hostDevice.pushname;
      
      // Also try to get from the connection
      if (!this.botLid || this.botLid === 'undefined') {
        try {
          const me = await this.client.getWid();
          this.botLid = me._serialized || me.user || me;
          console.log(`🤖 Bot ID from getWid: ${this.botLid}`);
        } catch (e) {
          console.log('⚠️ Could not get WID');
        }
      }
      
      console.log(`🤖 Bot ID: ${this.botLid}`);
      console.log(`📞 Bot Phone: ${config.whatsapp.phoneNumber}`);
    } catch (error) {
      console.error('❌ Error getting bot info:', error.message);
      // Fallback to phone number
      this.botLid = config.whatsapp.phoneNumber;
      console.log(`🤖 Bot ID (fallback): ${this.botLid}`);
    }
  }

  /**
   * Find the target group by name
   */
  async findTargetGroup() {
    try {
      // Wait a bit for sync to complete
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      // Try to get all chats including groups
      let chats = [];
      try {
        chats = await this.client.listChats();
      } catch (e) {
        // Fallback to getAllChats if listChats fails
        chats = await this.client.getAllChats();
      }
      
      console.log(`📋 Found ${chats.length} total chats`);
      
      // Filter groups and find target
      const groups = chats.filter(chat => chat.isGroup);
      console.log(`📋 Found ${groups.length} groups`);
      
      // List all groups for debugging
      if (groups.length > 0) {
        console.log('📋 Available groups:');
        groups.forEach(group => {
          console.log(`   - "${group.name}" (${group.id?._serialized || group.id})`);
        });
      }
      
      const targetGroup = groups.find(chat => 
        chat.name?.toLowerCase().includes(config.whatsapp.targetGroupName.toLowerCase())
      );

      if (targetGroup) {
        const groupId = targetGroup.id._serialized || targetGroup.id;
        this.targetGroupIds = [groupId];
        console.log(`✅ Found target group: "${targetGroup.name}" (${groupId})`);
      } else {
        console.log(`⚠️ Target group "${config.whatsapp.targetGroupName}" not found in ${groups.length} groups.`);
        console.log('💡 Make sure the group name contains "CSE BOT" (case insensitive)');
        console.log('💡 Or update TARGET_GROUP_ID in .env file with comma-separated group IDs');
      }
    } catch (error) {
      console.error('❌ Error finding target group:', error.message);
    }
  }

  /**
   * Setup event handlers for incoming messages
   */
  async setupEventHandlers() {
    // Handle incoming messages
    this.client.onMessage(async (message) => {
      try {
        await this.handleMessage(message);
      } catch (error) {
        console.error('❌ Error handling message:', error.message);
      }
    });

    // Handle connection state changes
    this.client.onStateChange((state) => {
      console.log(`🔄 Connection state changed: ${state}`);
      
      if (state === 'CONFLICT' || state === 'UNLAUNCHED') {
        this.client.useHere();
      }
    });

    // Handle disconnection
    this.client.onAnyMessage((message) => {
      // Log all messages for debugging (optional)
      // console.log(`📨 Any message: ${message.type} from ${message.from}`);
    });
  }

  /**
   * Handle incoming message
   * - All messages are saved for context (bot learns from all messages)
   * - Only responds when mentioned with @
   */
  async handleMessage(message) {
    // Skip messages from self
    if (message.isFromMe) return;
    
    // Only process group messages
    const isGroupMessage = message.isGroupMsg;
    
    if (isGroupMessage) {
      const messageGroupId = message.chatId || message.from;
      const groupName = message.chat?.name || (this.targetGroupId === messageGroupId ? config.whatsapp.targetGroupName : messageGroupId);
      const senderName = message.sender?.pushname || message.notifyName || 'Bilinmeyen';
      
      console.log('');
      console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
      console.log(`📩 New GROUP message`);
      console.log(`📍 Group: "${groupName}" (${messageGroupId})`);
      console.log(`👤 From: ${senderName}`);
      console.log(`💬 Message: ${message.body?.substring(0, 100) || '[Media]'}${message.body?.length > 100 ? '...' : ''}`);
      console.log(`🕐 Time: ${new Date().toLocaleString('tr-TR')}`);
      
      // Check if this is one of our target groups
      const isTargetGroup = this.targetGroupIds.includes(messageGroupId);
      
      if (isTargetGroup) {
        console.log(`✅ Message from active group (${this.targetGroupIds.indexOf(messageGroupId) + 1}/${this.targetGroupIds.length})`);
        // Save ALL messages to MongoDB for context/learning
        const groupInfo = {
          id: messageGroupId,
          name: groupName
        };

        try {
          const savedMessage = await messageService.saveMessage(message, groupInfo);
          console.log(`💾 Saved to MongoDB (context)`);
          
          // Check if bot is mentioned - only then respond
          const isMentioned = this.checkBotMention(message);
          
          if (isMentioned) {
            console.log('🎯 BOT MENTIONED! Generating AI response via Backend API...');
            
            // Extract the actual question (remove @mention text)
            let query = message.body || '';
            
            // Remove @mentions from the query
            query = query.replace(/@\d+/g, '').trim();
            query = query.replace(/@csebot/gi, '').trim();
            query = query.replace(/@cse bot/gi, '').trim();
            query = query.replace(/aideniz/gi, '').trim();  
            query = query.replace(/@bot/gi, '').trim();
            
            if (query && query.length > 0) {
              try {
                // Call backend API with group ID so backend can fetch conversation history
                const response = await backendClient.sendMessage(query, messageGroupId);
                
                // Reply to the original message (with quote)
                await this.replyToMessage(message.id, messageGroupId, response.reply);
                
                // Update the message in DB with response
                await messageService.updateWithResponse(savedMessage._id, response.reply);
                
                console.log(`✅ AI response sent! (Source: ${response.source || 'unknown'})`);
              } catch (apiError) {
                console.error(`❌ Backend API error: ${apiError.message}`);
                
                // Send error message to user (also as reply)
                const errorMsg = `Üzgünüm ${senderName}, şu anda yanıt veremiyorum. Backend API'ye ulaşılamıyor. 😔`;
                await this.replyToMessage(message.id, messageGroupId, errorMsg);
              }
            } else {
              // If only mentioned without question
              await this.replyToMessage(message.id, messageGroupId, `Merhaba ${senderName}! 👋 Nasıl yardımcı olabilirim?`);
            }
          } else {
            console.log(`📚 Message stored for context (no mention)`);
          }
        } catch (err) {
          console.error(`❌ Error: ${err.message}`);
        }
      } else {
        console.log(`⏭️ Skipped (not target group)`);
      }
      console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
    }
  }

  /**
   * Check if the message mentions the bot
   * Checks both phone number and LID (Linked ID) formats
   * @param {object} message - WhatsApp message
   * @returns {boolean} True if bot is mentioned
   */
  checkBotMention(message) {
    const body = message.body || '';
    
    // Bot identifiers to check
    const phoneNumber = config.whatsapp.phoneNumber;  // e.g., 905441188507
    const botLid = config.whatsapp.botLid;            // e.g., 257823179018255
    
    console.log(`🔍 Checking mentions - Phone: ${phoneNumber}, LID: ${botLid}`);
    console.log(`   mentionedJidList: ${JSON.stringify(message.mentionedJidList || [])}`);
    
    // Check mentionedJidList (WhatsApp's native mention list)
    if (message.mentionedJidList && message.mentionedJidList.length > 0) {
      for (const jid of message.mentionedJidList) {
        console.log(`   Checking JID: ${jid}`);
        
        // Check if phone number is in the mention
        if (phoneNumber && jid.includes(phoneNumber)) {
          console.log(`   ✅ Match found with phone: ${phoneNumber}`);
          return true;
        }
        
        // Check if LID is in the mention
        if (botLid && jid.includes(botLid)) {
          console.log(`   ✅ Match found with LID: ${botLid}`);
          return true;
        }
      }
    }
    
    // Check for text-based mentions in message body
    // Pattern: @905441188507 or @257823179018255 (LID format)
    const mentionPattern = /@(\d+)/g;
    const mentions = body.match(mentionPattern);
    
    if (mentions) {
      for (const mention of mentions) {
        const mentionNumber = mention.replace('@', '');
        console.log(`   Checking text mention: ${mentionNumber}`);
        
        // Check against phone number
        if (phoneNumber && mentionNumber === phoneNumber) {
          console.log(`   ✅ Text match with phone number`);
          return true;
        }
        
        // Check against bot LID
        if (botLid && mentionNumber === botLid) {
          console.log(`   ✅ Text match with LID`);
          return true;
        }
      }
    }
    
    // Also check for keyword-based mentions
    const lowerBody = body.toLowerCase();
    if (lowerBody.includes('@csebot') || 
        lowerBody.includes('@cse bot') ||
         lowerBody.includes('aideniz') ||
        lowerBody.includes('@bot')) {
      console.log(`   ✅ Keyword mention found`);
      return true;
    }
    
    console.log(`   ❌ No bot mention detected`);
    return false;
  }

  /**
   * Check if message is from the target group
   */
  isFromTargetGroup(message) {
    if (!message.isGroupMsg) return false;
    
    // If we found the target group, check by ID
    if (this.targetGroupId) {
      const messageGroupId = message.chatId || message.from;
      return messageGroupId === this.targetGroupId;
    }
    
    // Otherwise, check by group name (fallback)
    const groupName = message.chat?.name || '';
    return groupName.toLowerCase().includes(config.whatsapp.targetGroupName.toLowerCase());
  }

  /**
   * Send a text message (for future AI responses)
   */
  async sendMessage(to, text) {
    try {
      const result = await this.client.sendText(to, text);
      console.log(`📤 Message sent to ${to}`);
      return result;
    } catch (error) {
      console.error('❌ Error sending message:', error.message);
      throw error;
    }
  }

  /**
   * Reply to a message (for future AI responses)
   */
  async replyToMessage(messageId, chatId, text) {
    try {
      const result = await this.client.reply(chatId, text, messageId);
      console.log(`↩️ Replied to message ${messageId}`);
      return result;
    } catch (error) {
      console.error('❌ Error replying to message:', error.message);
      throw error;
    }
  }

  /**
   * Get connection status
   */
  async getStatus() {
    if (!this.client) return 'NOT_INITIALIZED';
    return await this.client.getConnectionState();
  }

  /**
   * Close the client
   */
  async close() {
    if (this.client) {
      await this.client.close();
      console.log('👋 WhatsApp client closed');
    }
  }
}

module.exports = new WhatsAppClient();
