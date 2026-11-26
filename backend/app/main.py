"""Main FastAPI application entry point."""

from fastapi import FastAPI

from app.config import settings
from app.db.session import create_db_and_tables
from app.api.v1.patients import router as router_patients
from app.api.v1.vitals import router as router_vitals


# Initialize FastAPI app
app = FastAPI(
    title="Nursing Management API",
    description="API for nursing management application with patient monitoring",
    version="1.0.0",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# Create database tables on startup
create_db_and_tables()

# Include API routers
app.include_router(
    router_patients,
    prefix=settings.API_V1_STR,
    tags=["Patients"],
)

app.include_router(
    router_vitals,
    prefix=settings.API_V1_STR,
    tags=["Vital Signs"],
)


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint returning API info."""
    return {
        "message": "Nursing Management API",
        "version": "1.0.0",
        "documentation": f"{settings.API_V1_STR}/docs",
        "status": "running"
    }


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "nursing-management-api",
        "environment": settings.ENVIRONMENT
    }