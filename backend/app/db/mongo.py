from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

# Configure logging to track connection status
logger = logging.getLogger(__name__)

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

# --- SINGLETON INSTANCE ---
# 1. WHERE: This line creates the specific instance that the whole app will use.
# 2. HOW: Python modules are cached. When other files do `from app.db.mongo import db`,
#    they receive this exact object, not a copy.
db = MongoDB()

async def connect_to_mongo():
    """
    Initializes the MongoDB connection and stores it in the global db instance.
    
    --- WHY SINGLETON IS IMPORTANT HERE ---
    1. Connection Pooling: 
       Database clients (like Motor) manage a 'pool' of open connections. 
       Using a Singleton ensures the entire app shares ONE pool. 
       If we didn't use a Singleton, every API request might open a new connection pool, 
       quickly exhausting the database's limit and crashing the server.
       
    2. Performance: 
       Opening a connection involves a TCP handshake and authentication, which takes time. 
       Doing this once at startup (Singleton) is much faster than doing it for every user request.
    """
    try:
        # We are modifying the state of the Global Singleton 'db' defined above.
        db.client = AsyncIOMotorClient(settings.MONGO_CONNECTION_STRING)
        db.db = db.client[settings.MONGO_DB_NAME]
        
        # Ping the database to ensure connection is successful
        await db.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB.")
    except Exception as e:
        logger.error(f"Error connecting to MongoDB: {e}")
        raise e

async def close_mongo_connection():
    """
    Closes the MongoDB connection.
    """
    if db.client:
        db.client.close()
        logger.info("MongoDB connection closed.")