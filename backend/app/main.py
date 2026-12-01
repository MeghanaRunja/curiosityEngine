import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401  (registers every table on Base.metadata)
from app.api.errors import register_exception_handlers
from app.api.routes import (
    connection,
    discovery,
    exploration,
    explore,
    health,
    saved_item,
)
from app.core.config import settings
from app.core.logging import configure_logging
from app.database.base import Base
from app.database.database import engine

configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ready")
    yield
    logger.info("Application shutting down")


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_headers=["*"],
    allow_methods=["*"],
)

register_exception_handlers(app)

app.include_router(health.router)
app.include_router(discovery.router)
app.include_router(exploration.router)
app.include_router(explore.router)
app.include_router(saved_item.router)
app.include_router(connection.router)
