from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db.base import Base
from app.db.database import engine
from app.core.config import settings
from app.routes import auth, learner, admin, manager, internal

app = FastAPI(
    title="LMS API",
    description="Learning Management System API with AI-driven learning tools",
    version="1.0.0",
)

# Parse allowed origins from settings (comma-separated string)
allowed_origins = [origin.strip() for origin in settings.ALLOWED_ORIGINS.split(",")]

# Add CORS middleware with production-safe configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
    max_age=3600,
)


# Include routers
app.include_router(auth.router)
app.include_router(learner.router)
app.include_router(admin.router)
app.include_router(manager.router)
app.include_router(internal.router)


@app.get("/", tags=["Health Check"])
async def root():
    """API health check endpoint."""
    return {
        "status": "healthy",
        "message": "LMS API is up and running",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health Check"])
async def health_check():
    """Detailed health check endpoint."""
    return {
        "status": "ok",
        "service": "lms-api",
        "version": "1.0.0"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if app.debug else "Internal server error"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
