/**
 * CSE WhatsApp Bot - Main Entry Point
 * 
 * This bot connects to WhatsApp using WPPConnect and saves
 * messages from the "CSE BOT" group to MongoDB.
 * 
 * Future: Will process messages with AI and send responses.
 */

const mongo = require('./database/mongo');
const whatsappClient = require('./bot/whatsappClient');
const config = require('./config');

// ASCII Art Banner
const banner = `
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     ██████╗███████╗███████╗    ██████╗  ██████╗ ████████╗ ║
║    ██╔════╝██╔════╝██╔════╝    ██╔══██╗██╔═══██╗╚══██╔══╝ ║
║    ██║     ███████╗█████╗      ██████╔╝██║   ██║   ██║    ║
║    ██║     ╚════██║██╔══╝      ██╔══██╗██║   ██║   ██║    ║
║    ╚██████╗███████║███████╗    ██████╔╝╚██████╔╝   ██║    ║
║     ╚═════╝╚══════╝╚══════╝    ╚═════╝  ╚═════╝    ╚═╝    ║
║                                                           ║
║           WhatsApp Integration for CSE Chatbot            ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
`;

async function main() {
  console.log(banner);
  console.log('📱 Phone Number:', config.whatsapp.phoneNumber);
  console.log('🎯 Target Group:', config.whatsapp.targetGroupName);
  console.log('🗄️  Database:', config.mongo.dbName);
  console.log('');

  try {
    // Step 1: Connect to MongoDB
    console.log('🔌 Connecting to MongoDB...');
    await mongo.connect();

    // Step 2: Start WhatsApp Client
    console.log('');
    console.log('🔌 Starting WhatsApp Client...');
    await whatsappClient.start();

    // Keep the process running
    console.log('');
    console.log('🟢 Bot is running. Press Ctrl+C to stop.');

  } catch (error) {
    console.error('');
    console.error('❌ Fatal Error:', error.message);
    console.error(error.stack);
    process.exit(1);
  }
}

// Graceful shutdown
process.on('SIGINT', async () => {
  console.log('');
  console.log('🛑 Shutting down...');
  
  try {
    await whatsappClient.close();
    await mongo.close();
    console.log('👋 Goodbye!');
    process.exit(0);
  } catch (error) {
    console.error('Error during shutdown:', error.message);
    process.exit(1);
  }
});

process.on('unhandledRejection', (reason, promise) => {
  console.error('Unhandled Rejection at:', promise, 'reason:', reason);
});

// Start the bot
main();
