"""
HookSpy — Main Application Entry Point.

This file:
1. Creates the FastAPI application
2. Configures CORS (Cross-Origin Resource Sharing)
3. Registers all routers (groups of endpoints)
4. Sets up startup/shutdown events

TO RUN:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, endpoints, captures, webhook, replay, sse

# Create the FastAPI app
app = FastAPI(
    title="HookSpy",
    description="Real-time Webhook Relay & Inspector",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI at http://localhost:8000/docs
    redoc_url="/redoc",     # ReDoc at http://localhost:8000/redoc
)

# ---------- CORS Configuration ----------
# CORS = Cross-Origin Resource Sharing
#
# WHY WE NEED THIS:
# The frontend runs on http://localhost:3000
# The backend runs on http://localhost:8000
# Browsers BLOCK requests between different origins (different ports = different origin)
# CORS headers tell the browser "it's OK, allow requests from this origin"
#
# Without this, every API call from React would fail with a CORS error.

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,     # http://localhost:3000
        "http://localhost:3000",   # Hardcoded fallback
    ],
    allow_credentials=True,         # Allow cookies/auth headers
    allow_methods=["*"],            # Allow all HTTP methods
    allow_headers=["*"],            # Allow all headers
)

# ---------- Register Routers ----------
# Each router handles a group of related endpoints.
# The order doesn't matter for functionality, but it affects
# how they appear in the Swagger docs.

app.include_router(auth.router)        # /api/auth/*
app.include_router(endpoints.router)   # /api/endpoints/*
app.include_router(captures.router)    # /api/captures/*
app.include_router(replay.router)      # /api/replay/*
app.include_router(sse.router)         # /api/stream/*
app.include_router(webhook.router)     # /hook/* (no /api prefix — external facing)


# ---------- Health Check ----------

@app.get("/health", tags=["health"])
async def health_check():
    """Simple health check — useful for Docker and load balancers."""
    return {"status": "ok", "service": "hookspy"}


# ---------- Root ----------

@app.get("/", tags=["health"])
async def root():
    return {
        "message": "HookSpy API",
        "docs": "/docs",
        "health": "/health",
    }
