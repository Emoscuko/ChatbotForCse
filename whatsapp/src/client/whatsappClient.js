const wppconnect = require('@wppconnect-team/wppconnect');
const config = require('../config');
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
        } catch (e) {
          console.log('⚠️ Could not get WID');
        }
      }
      
      console.log(`🤖 Bot ID: ${this.botLid}`);
    } catch (error) {
      console.error('❌ Error getting bot info:', error.message);
      this.botLid = config.whatsapp.phoneNumber;
    }
  }

  /**
   * Find the target group by name
   */
  async findTargetGroup() {
    try {
      // Wait a bit for sync to complete
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      let chats = [];
      try {
        chats = await this.client.listChats();
      } catch (e) {
        chats = await this.client.getAllChats();
      }
      
      const groups = chats.filter(chat => chat.isGroup);
      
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
   * Setup event handlers for incoming messages
   */
  async setupEventHandlers() {
    this.client.onMessage(async (message) => {
      try {
        await this.handleMessage(message);
      } catch (error) {
        console.error('❌ Error handling message:', error.message);
      }
    });

    this.client.onStateChange((state) => {
      console.log(`🔄 Connection state changed: ${state}`);
      if (state === 'CONFLICT' || state === 'UNLAUNCHED') {
        this.client.useHere();
      }
    });
  }

  /**
   * Handle incoming message
   * - Sends ALL messages to backend for context saving
   * - Backend decides whether to reply or not
   */
  async handleMessage(message) {
    if (message.isFromMe) return;
    
    // Only process group messages
    if (message.isGroupMsg) {
      const messageGroupId = message.chatId || message.from;
      
      // Check if this is one of our target groups
      const isTargetGroup = this.targetGroupIds.includes(messageGroupId);
      
      if (isTargetGroup) {
        const groupName = message.chat?.name || (this.targetGroupId === messageGroupId ? config.whatsapp.targetGroupName : messageGroupId);
        const senderName = message.sender?.pushname || message.notifyName || 'Bilinmeyen';
        const senderId = message.sender?.id?._serialized || message.from;
        
        console.log(`📩 Group Msg [${groupName}]: ${senderName} says: ${message.body?.substring(0, 50)}...`);

        // Check mentions locally just for logging or specific client-side logic if needed
        const isMentioned = this.checkBotMention(message);
        
        // Prepare context payload for backend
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
          // Send to backend
          const response = await backendClient.sendMessage(context);
          
          // If backend says we should reply, we reply
          if (response.should_reply && response.reply) {
            console.log(`🤖 AI Decided to Reply: ${response.reply.substring(0, 50)}...`);
            await this.replyToMessage(message.id, messageGroupId, response.reply);
          }
        } catch (apiError) {
          console.error(`❌ Backend API error: ${apiError.message}`);
          if (isMentioned) {
             // Only alert the user if they specifically asked for something and it failed
             await this.replyToMessage(message.id, messageGroupId, "⚠️ Sistem hatası: Backend'e ulaşılamıyor.");
          }
        }
      }
    }
  }

  /**
   * Check if the message mentions the bot
   */
  checkBotMention(message) {
    const body = message.body || '';
    const phoneNumber = config.whatsapp.phoneNumber; 
    const botLid = config.whatsapp.botLid;           
    
    // 1. Check Native Mentions (JID)
    if (message.mentionedJidList && message.mentionedJidList.length > 0) {
      for (const jid of message.mentionedJidList) {
        if (phoneNumber && jid.includes(phoneNumber)) return true;
        if (botLid && jid.includes(botLid)) return true;
      }
    }
    
    // 2. Check Text Pattern Mentions (@12345...)
    const mentionPattern = /@(\d+)/g;
    const mentions = body.match(mentionPattern);
    if (mentions) {
      for (const mention of mentions) {
        const num = mention.replace('@', '');
        if (phoneNumber && num === phoneNumber) return true;
        if (botLid && num === botLid) return true;
      }
    }
    
    // 3. Check Keywords
    const lowerBody = body.toLowerCase();
    if (lowerBody.includes('@csebot') || 
        lowerBody.includes('@cse bot') ||
        lowerBody.includes('aideniz') ||
        lowerBody.includes('@bot')) {
      return true;
    }
    
    return false;
  }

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