# backend/app/db/mongo.py

from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

# Configure logging to track connection status
logger = logging.getLogger(__name__)


class MongoDB:
    """
    Thread-safe MongoDB singleton with proper encapsulation.
    
    This class protects its internal state using private attributes and
    property accessors that validate the connection state before access.
    
    WHY THIS DESIGN IS BETTER:
    1. Encapsulation: Private attributes prevent accidental modification
    2. State Validation: Properties check if connected before returning client/db
    3. Fail-Fast: Clear error messages when accessing before connection
    4. Single Responsibility: All connection logic in one place
    """
    
    def __init__(self):
        """Initialize with no connection (lazy initialization)."""
        self._client: AsyncIOMotorClient | None = None
        self._db = None
        self._initialized = False
    
    @property
    def client(self) -> AsyncIOMotorClient:
        """
        Get the MongoDB client.
        
        Raises:
            RuntimeError: If not connected to MongoDB
        """
        if self._client is None:
            raise RuntimeError(
                "MongoDB not connected. Call connect_to_mongo() first. "
                "This usually means the app startup event hasn't run yet."
            )
        return self._client
    
    @property
    def db(self):
        """
        Get the database instance.
        
        Raises:
            RuntimeError: If not connected to MongoDB
        """
        if self._db is None:
            raise RuntimeError(
                "MongoDB database not available. Call connect_to_mongo() first."
            )
        return self._db
    
    def is_connected(self) -> bool:
        """
        Check if MongoDB connection is established.
        
        Returns:
            True if connected and initialized, False otherwise
        """
        return self._initialized and self._client is not None


# --- SINGLETON INSTANCE ---
# 1. WHERE: This line creates the specific instance that the whole app will use.
# 2. HOW: Python modules are cached. When other files do `from app.db.mongo import db`,
#    they receive this exact object, not a copy.
# 3. SAFETY: The instance is created but NOT connected yet. Connection happens
#    during app startup in the lifespan event.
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
       
    3. State Management:
       Using private attributes (_client, _db) with a _initialized flag ensures
       we can detect and handle partial initialization failures.
    """
    try:
        # We are modifying the private state of the Global Singleton 'db' defined above.
        db._client = AsyncIOMotorClient(settings.MONGO_CONNECTION_STRING)
        db._db = db._client[settings.MONGO_DB_NAME]
        
        # Ping the database to ensure connection is successful
        await db._client.admin.command('ping')
        
        # Mark as fully initialized only after successful ping
        db._initialized = True
        logger.info("Successfully connected to MongoDB.")
        
    except Exception as e:
        # Reset state on failure to avoid "zombie" state
        db._client = None
        db._db = None
        db._initialized = False
        logger.error(f"Error connecting to MongoDB: {e}")
        raise e


async def close_mongo_connection():
    """
    Closes the MongoDB connection.
    """
    if db._client:
        db._client.close()
        db._initialized = False
        logger.info("MongoDB connection closed.")