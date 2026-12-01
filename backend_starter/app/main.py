
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.database.base import Base
from app.database.database import engine

from app.api.routes import (
    health,
    discovery,
    exploration,
    explore,
    savedItem,
    connection
)

import app.models


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")

    yield

    print("Application shutting down...")


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan
)

app.include_router(health.router)
app.include_router(discovery.router)
app.include_router(exploration.router)
app.include_router(explore.router)
app.include_router(savedItem.router)
app.include_router(connection.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_headers=["*"],
    allow_methods=["*"]
)
