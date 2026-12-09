
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import Base, engine
from .routes import router

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize application
app = FastAPI(
    title="JobShield AI API",
    description="AI-powered Fake Job and Internship Detection API",
    version="2.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register routes
app.include_router(router)


# Home endpoint
@app.get("/")
def root():
    return {
        "message": "JobShield AI API is running",
        "version": "2.0.0",
        "docs": "/docs"
    }


# Health check endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "JobShield AI",
        "message": "Backend is working properly"
    }


# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "Something went wrong. Please try again."
        }
    )
