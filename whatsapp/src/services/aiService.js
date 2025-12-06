/**
 * AI Service - Gemini Integration for WhatsApp Bot
 * Handles AI response generation with conversation context
 */

const { GoogleGenerativeAI } = require('@google/generative-ai');
const config = require('../config');
const mongo = require('../database/mongo');

// Initialize Gemini
const genAI = new GoogleGenerativeAI(config.gemini.apiKey);
const model = genAI.getGenerativeModel({ model: 'gemini-2.5-flash' });

// Conversation memory - stores recent messages for context
const MAX_CONTEXT_MESSAGES = 50;

/**
 * System instruction for the bot
 */
const SYSTEM_INSTRUCTION = `Sen Akdeniz Üniversitesi Bilgisayar Mühendisliği (CSE) bölümü için geliştirilmiş yardımcı bir botsun.

Görevlerin:
1. Öğrencilerin sorularını yanıtla (dersler, hocalar, sınavlar, etkinlikler vb.)
2. Grup sohbetindeki mesajları takip edip bağlamı anla
3. Samimi, yardımsever ve Türkçe yanıtlar ver
4. Bilmediğin konularda dürüst ol

Önemli kurallar:
- Kısa ve öz cevaplar ver (WhatsApp mesajı olduğunu unutma)
- Emoji kullanabilirsin ama abartma
- Öğrencilere "sen" diye hitap et
- Teknik konularda doğru bilgi ver
- Eğer bir konuyu bilmiyorsan "Bu konuda kesin bilgim yok" de

Akdeniz Üniversitesi CSE hakkında bilgiler:
- Kampüs: Antalya Merkez Kampüs
- Fakülte: Mühendislik Fakültesi
- Bölüm: Bilgisayar Mühendisliği
- Şehir: Antalya
- Dersler: Veri Yapıları, Algoritmalar, Yapay Zeka, Yazılım Mühendisliği, Veritabanı Sistemleri, vb.
`;

/**
 * Get recent messages from the group for context
 * @param {string} groupId - Group ID
 * @param {number} limit - Max messages to fetch
 * @returns {Promise<Array>} Recent messages
 */
async function getRecentMessages(groupId, limit = MAX_CONTEXT_MESSAGES) {
  try {
    const collection = mongo.getCollection('messages');
    const messages = await collection
      .find({ 'group.id': groupId })
      .sort({ timestamp: -1 })
      .limit(limit)
      .toArray();
    
    // Reverse to get chronological order
    return messages.reverse();
  } catch (error) {
    console.error('❌ Error fetching recent messages:', error.message);
    return [];
  }
}

/**
 * Build conversation context from recent messages
 * @param {Array} messages - Recent messages
 * @returns {string} Formatted context
 */
function buildConversationContext(messages) {
  if (!messages || messages.length === 0) {
    return 'Henüz grup sohbetinde mesaj yok.';
  }

  const formattedMessages = messages.map(msg => {
    const sender = msg.from?.name || 'Bilinmeyen';
    const text = msg.content?.text || '[Medya]';
    const time = new Date(msg.timestamp).toLocaleTimeString('tr-TR', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
    return `[${time}] ${sender}: ${text}`;
  });

  return `Son ${messages.length} mesaj:\n${formattedMessages.join('\n')}`;
}

/**
 * Generate AI response using Gemini
 * @param {string} userQuery - The user's question/message
 * @param {string} groupId - Group ID for context
 * @param {string} senderName - Name of the person asking
 * @returns {Promise<string>} AI generated response
 */
async function generateResponse(userQuery, groupId, senderName) {
  try {
    // Get recent messages for context
    const recentMessages = await getRecentMessages(groupId);
    const conversationContext = buildConversationContext(recentMessages);

    // Build the prompt
    const prompt = `${SYSTEM_INSTRUCTION}

--- GRUP SOHBET GEÇMİŞİ ---
${conversationContext}

--- SORU ---
${senderName} sana şunu soruyor: "${userQuery}"

Lütfen bu soruya yukarıdaki sohbet bağlamını da göz önünde bulundurarak yanıt ver.`;

    console.log('🤖 Generating AI response...');
    console.log(`📝 Query: "${userQuery.substring(0, 50)}..."`);
    
    const result = await model.generateContent(prompt);
    const response = result.response;
    const text = response.text();

    console.log('✅ AI response generated successfully');
    return text;
  } catch (error) {
    console.error('❌ Error generating AI response:', error.message);
    return 'Üzgünüm, şu anda yanıt üretemiyorum. Lütfen daha sonra tekrar dene. 🙏';
  }
}

/**
 * Check if the message mentions the bot
 * Looks for @ mentions with the bot's LID or phone number
 * @param {object} message - WhatsApp message object
 * @param {string} botLid - Bot's LID (Linked ID)
 * @returns {boolean} True if bot is mentioned
 */
function isBotMentioned(message, botLid) {
  // Check if there are any mentions in the message
  if (message.mentionedJidList && message.mentionedJidList.length > 0) {
    // Check if bot's LID is in the mentioned list
    for (const mentionedJid of message.mentionedJidList) {
      if (mentionedJid.includes(botLid) || mentionedJid.includes(config.whatsapp.phoneNumber)) {
        return true;
      }
    }
  }

  // Also check message body for @ followed by bot identifier
  const messageBody = message.body || '';
  
  // Check for common bot mention patterns
  if (messageBody.toLowerCase().includes('@cse') || 
      messageBody.toLowerCase().includes('@bot') ||
      messageBody.includes(`@${botLid}`)) {
    return true;
  }

  return false;
}

/**
 * Extract the actual question from a mention message
 * Removes the @mention part and returns the actual query
 * @param {string} messageBody - Full message body
 * @returns {string} Clean query without mention
 */
function extractQuery(messageBody) {
  // Remove @mentions (format: @1234567890)
  let query = messageBody.replace(/@\d+/g, '').trim();
  
  // Remove common mention patterns
  query = query.replace(/@cse\s*/gi, '').trim();
  query = query.replace(/@bot\s*/gi, '').trim();
  
  return query || messageBody;
}

module.exports = {
  generateResponse,
  isBotMentioned,
  extractQuery,
  getRecentMessages
};
