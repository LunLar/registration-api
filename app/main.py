from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.middleware.tracking import TrackingMiddleware
from app.routers import (
    activities,
    auth,
    statistics,
    users,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Registration API",
    description=(
        "REST API with authentication, tracking, "
        "segmentation and HATEOAS"
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.add_middleware(TrackingMiddleware)


app.include_router(
    auth.router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix="/api/users",
    tags=["Users"]
)

app.include_router(
    activities.router,
    prefix="/api/activities",
    tags=["Activities"]
)

app.include_router(
    statistics.router,
    prefix="/api/statistics",
    tags=["Statistics"]
)


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok"
    }


app.mount(
    "/",
    StaticFiles(
        directory="frontend",
        html=True
    ),
    name="frontend"
)