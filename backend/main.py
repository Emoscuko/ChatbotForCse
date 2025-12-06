from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.db.mongo import connect_to_mongo, close_mongo_connection
from app.api.routes import chat, dining ,announcements  # <--- Make sure this import is correct

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI.
    Handles startup and shutdown events.
    """
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-powered assistant for Akdeniz University students",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",  # Explicitly enabling Swagger
    redoc_url="/redoc"
)

# Include Routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(dining.router, prefix="/api")
app.include_router(announcements.router, prefix="/api") # <--- Add this line

@app.get("/")
async def root():
    """
    Root endpoint - health check.
    """
    return JSONResponse(
        status_code=200,
        content={
            "message": "Welcome to the Akdeniz University AI Assistant API",
            "project": settings.PROJECT_NAME,
            "version": "1.0.0",
            "docs_url": "/docs", # Helpful hint in the JSON response
            "status": "running"
        }
    )

@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return JSONResponse(
        status_code=200,
        content={"status": "healthy"}
    )

if __name__ == "__main__":
    import uvicorn
    # Use 'backend.main:app' to ensure imports resolve correctly from root
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )