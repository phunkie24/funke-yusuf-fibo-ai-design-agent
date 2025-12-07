"""
Main FastAPI application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger

from app.core.config import settings
from app.core.logging import app_logger
from app.api.v1.endpoints import generate
from app.schemas.models import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Test Bria API connection
    from app.services.bria_client import get_bria_client
    bria_client = get_bria_client()
    connection_ok = await bria_client.test_connection()
    
    if connection_ok:
        logger.info("✓ Bria API connection successful")
    else:
        logger.warning("⚠ Bria API connection failed - check credentials")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    AI Design Agent - Autonomous design assistant with JSON-native workflows
    
    ## Features
    * Natural language to image generation
    * JSON workflow generation (Bria FIBO compatible)
    * Agentic refinement based on feedback
    * Controllability (camera, lighting, style)
    
    ## Workflow
    1. Submit natural language prompt via `/api/v1/generate/`
    2. Check status via `/api/v1/generate/{session_id}`
    3. Refine with feedback via `/api/v1/generate/refine`
    4. View workflow JSON via `/api/v1/generate/workflow/{session_id}`
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(
    generate.router,
    prefix=settings.api_v1_prefix
)


# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.app_version
    )


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "type": type(exc).__name__
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
