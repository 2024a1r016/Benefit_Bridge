import logging
import threading
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1 import (
    admin_stats,
    applications,
    auth,
    chat,
    dashboard,
    profile,
    recommendations,
    saved,
    schemes,
    search,
)
from app.core.config import settings
from app.db.session import get_db
from app.api.v1 import guide
from app.api.v1 import documents

logger = logging.getLogger("uvicorn.error")


def _warm_up_model() -> None:
    """Load the embedding model once so the first real search is fast."""
    try:
        from app.ai.embeddings import embed_text

        embed_text("warm up")
        logger.info("Embedding model warmed up.")
    except Exception as exc:  # never block or crash startup
        logger.warning("Embedding warm-up skipped: %s", exc)


@asynccontextmanager
async def lifespan(_: FastAPI):
    threading.Thread(target=_warm_up_model, daemon=True).start()
    yield


app = FastAPI(
    title="Citizen Benefit and Opportunity Navigator API",
    version="0.11.1",
    description="Informational tool only. Not an official government eligibility decision.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(profile.router, prefix="/api/v1")
app.include_router(schemes.router, prefix="/api/v1")
app.include_router(recommendations.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(saved.router, prefix="/api/v1")
app.include_router(applications.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(admin_stats.router, prefix="/api/v1")
app.include_router(guide.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")


@app.get("/api/v1/health", tags=["system"])
def health(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected", "env": settings.app_env}
