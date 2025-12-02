from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import sys

from app.api.routes import router
from app.config import settings
from app.core.model_manager import model_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown"""
    # Startup
    logger.info("=" * 50)
    logger.info("Model Deploy API Starting...")
    logger.info(f"GPU Enabled: {settings.use_gpu}")
    logger.info(f"CPU Threads: {settings.n_threads}")
    logger.info(f"Context Size: {settings.n_ctx}")
    logger.info(f"Models Directory: {settings.models_dir}")
    logger.info("=" * 50)
    
    # List available models
    models = model_manager.list_available_models()
    logger.info(f"Available models: {len(models)}")
    for m in models:
        status = "✓ Downloaded" if m["downloaded"] else "✗ Not downloaded"
        logger.info(f"  - {m['id']}: {m['name']} [{status}]")
    
    yield
    
    # Shutdown
    logger.info("Shutting down, unloading models...")
    model_manager.unload_all_models()
    logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Model Deploy API",
    description="A lightweight API for serving LLM inference with GGUF models",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure as needed for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "name": "Model Deploy API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "models": "/v1/models"
    }


def main():
    """Run the server"""
    import uvicorn
    
    logger.info(f"Starting server on {settings.host}:{settings.port}")
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=False
    )


if __name__ == "__main__":
    main()

