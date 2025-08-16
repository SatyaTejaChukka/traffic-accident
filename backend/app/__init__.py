from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router as api_router
from app.utils import get_logger

logger = get_logger(__name__)

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Traffic Accident Severity Prediction API",
        description="An API to predict the severity of traffic accidents based on various features.",
        version="1.0.0"
    )

    # Configure CORS (Cross-Origin Resource Sharing)
    # This allows the frontend (running on a different domain/port) to communicate with the backend.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict this to the frontend's domain
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def startup_event():
        logger.info("Application startup...")
        # You can add any startup logic here, like loading resources
        pass

    @app.on_event("shutdown")
    def shutdown_event():
        logger.info("Application shutdown...")

    # Include the API router
    app.include_router(api_router, prefix="/api")

    # A root endpoint for basic connectivity check
    @app.get("/", tags=["Root"])
    def read_root():
        return {"message": "Welcome to the Traffic Accident Severity Prediction API"}

    return app

