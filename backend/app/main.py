"""
RegSentry — FastAPI Main Application
Entry point with CORS, lifespan, and all routes mounted.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import init_db
from app.services.scheduler import start_scheduler, stop_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logging.info("🛡️  RegSentry starting up...")

    # Create tables
    await init_db()
    logging.info("✅ Database tables ready")

    # Start scheduler
    start_scheduler()
    logging.info("✅ Scheduler started")

    yield

    # Shutdown
    stop_scheduler()
    logging.info("🛑 RegSentry shutting down")


app = FastAPI(
    title="RegSentry API",
    description="Regulatory Change Intelligence — Automated Detection, Analysis & Alerting",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


# CORS — allow frontend origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        settings.FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Mount Routers ─────────────────────────────────────

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router
from app.api.sources import router as sources_router
from app.api.recipients import router as recipients_router
from app.api.changes import router as changes_router
from app.api.audit import router as audit_router
from app.api.subscription import router as subscription_router

app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(sources_router)
app.include_router(recipients_router)
app.include_router(changes_router)
app.include_router(audit_router)
app.include_router(subscription_router)


@app.get("/")
async def root():
    return {
        "name": "RegSentry API",
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
