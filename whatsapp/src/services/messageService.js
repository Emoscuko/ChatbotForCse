const mongo = require('../database/mongo');

/**
 * Message Schema for MongoDB:
 * {
 *   _id: ObjectId (auto-generated),
 *   messageId: string (WhatsApp message ID),
 *   from: {
 *     number: string (phone number),
 *     name: string (contact name or pushname),
 *     isMe: boolean (if sent by the bot)
 *   },
 *   group: {
 *     id: string (group ID),
 *     name: string (group name)
 *   },
 *   content: {
 *     type: string (text, image, video, audio, document, sticker, location, etc.),
 *     text: string (message body),
 *     caption: string (for media messages),
 *     mimetype: string (for media),
 *     filename: string (for documents)
 *   },
 *   timestamp: Date,
 *   quotedMessage: {
 *     messageId: string,
 *     text: string
 *   } | null,
 *   processed: boolean (for AI pipeline - future use),
 *   response: {
 *     text: string,
 *     timestamp: Date,
 *     success: boolean
 *   } | null,
 *   metadata: {
 *     isForwarded: boolean,
 *     isFromMe: boolean,
 *     hasMedia: boolean
 *   },
 *   createdAt: Date,
 *   updatedAt: Date
 * }
 */

class MessageService {
  /**
   * Save a WhatsApp message to MongoDB
   * @param {Object} message - WPPConnect message object
   * @param {Object} groupInfo - Group information
   * @returns {Promise<Object>} - Saved message document
   */
  async saveMessage(message, groupInfo = null) {
    try {
      const collection = mongo.getMessagesCollection();
      
      const messageDoc = {
        messageId: message.id || message.id?._serialized,
        from: {
          number: message.sender?.id?.user || message.from?.split('@')[0] || 'unknown',
          name: message.sender?.pushname || message.notifyName || 'Unknown',
          isMe: message.fromMe || false
        },
        group: groupInfo ? {
          id: groupInfo.id || message.chatId,
          name: groupInfo.name || 'Unknown Group'
        } : null,
        content: {
          type: this.getMessageType(message),
          text: message.body || message.content || '',
          caption: message.caption || null,
          mimetype: message.mimetype || null,
          filename: message.filename || null
        },
        timestamp: new Date(message.timestamp * 1000 || Date.now()),
        quotedMessage: message.quotedMsg ? {
          messageId: message.quotedMsg.id?._serialized || message.quotedMsgId,
          text: message.quotedMsg.body || ''
        } : null,
        processed: false, // For future AI pipeline
        response: null,   // Will be filled when AI responds
        metadata: {
          isForwarded: message.isForwarded || false,
          isFromMe: message.fromMe || false,
          hasMedia: message.isMedia || message.hasMedia || false
        },
        createdAt: new Date(),
        updatedAt: new Date()
      };

      const result = await collection.insertOne(messageDoc);
      
      console.log(`💾 Message saved: ${messageDoc.content.text.substring(0, 50)}...`);
      
      return { ...messageDoc, _id: result.insertedId };
    } catch (error) {
      console.error('❌ Error saving message:', error.message);
      throw error;
    }
  }

  /**
   * Get message type from WPPConnect message
   */
  getMessageType(message) {
    if (message.isMedia || message.hasMedia) {
      if (message.type === 'image' || message.mimetype?.startsWith('image')) return 'image';
      if (message.type === 'video' || message.mimetype?.startsWith('video')) return 'video';
      if (message.type === 'audio' || message.type === 'ptt') return 'audio';
      if (message.type === 'document') return 'document';
      if (message.type === 'sticker') return 'sticker';
      return 'media';
    }
    if (message.type === 'location') return 'location';
    if (message.type === 'vcard') return 'contact';
    return 'text';
  }

  /**
   * Update message with AI response (for future use)
   */
  async updateWithResponse(messageId, response) {
    try {
      const collection = mongo.getMessagesCollection();
      
      const result = await collection.updateOne(
        { messageId: messageId },
        {
          $set: {
            processed: true,
            response: {
              text: response,
              timestamp: new Date(),
              success: true
            },
            updatedAt: new Date()
          }
        }
      );
      
      return result.modifiedCount > 0;
    } catch (error) {
      console.error('❌ Error updating message with response:', error.message);
      throw error;
    }
  }

  /**
   * Get unprocessed messages (for future AI pipeline)
   */
  async getUnprocessedMessages(limit = 10) {
    try {
      const collection = mongo.getMessagesCollection();
      
      return await collection
        .find({ processed: false })
        .sort({ timestamp: 1 })
        .limit(limit)
        .toArray();
    } catch (error) {
      console.error('❌ Error fetching unprocessed messages:', error.message);
      throw error;
    }
  }

  /**
   * Get messages by group
   */
  async getMessagesByGroup(groupId, limit = 50) {
    try {
      const collection = mongo.getMessagesCollection();
      
      return await collection
        .find({ 'group.id': groupId })
        .sort({ timestamp: -1 })
        .limit(limit)
        .toArray();
    } catch (error) {
      console.error('❌ Error fetching messages by group:', error.message);
      throw error;
    }
  }
}

module.exports = new MessageService();
