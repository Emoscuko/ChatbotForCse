const { MongoClient } = require('mongodb');
const config = require('../config');

class MongoDB {
  constructor() {
    this.client = null;
    this.db = null;
  }

  async connect() {
    try {
      this.client = new MongoClient(config.mongo.connectionString);
      await this.client.connect();
      this.db = this.client.db(config.mongo.dbName);
      
      // Ping to verify connection
      await this.client.db('admin').command({ ping: 1 });
      console.log('✅ Successfully connected to MongoDB');
      
      return this.db;
    } catch (error) {
      console.error('❌ Error connecting to MongoDB:', error.message);
      throw error;
    }
  }

  async close() {
    if (this.client) {
      await this.client.close();
      console.log('🔌 MongoDB connection closed');
    }
  }

  getCollection(collectionName) {
    if (!this.db) {
      throw new Error('Database not connected. Call connect() first.');
    }
    return this.db.collection(collectionName);
  }

  getMessagesCollection() {
    return this.getCollection(config.mongo.messagesCollection);
  }
}

// Singleton instance
const mongoInstance = new MongoDB();

module.exports = mongoInstance;
