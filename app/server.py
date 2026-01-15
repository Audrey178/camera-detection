from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
from app.controller.ws_camera import router as ws_router
from app.controller.stream import router as stream_router
from app.controller.logs import router as log_router
from app.configs.database import init_db
from app.configs.redis import init_redis, close_redis
from app.configs.fcm import firebase_app 
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    await init_redis()
    yield
    # Shutdown
    await close_redis()

app = FastAPI(
    title="YOLO Tracking API",
    description="Real-time object detection and tracking system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.mount("/snapshots", StaticFiles(directory="snapshots"), name="snapshots")

app.include_router(ws_router, prefix="/api/v1/ws", tags=["WebSocket"])
app.include_router(stream_router, prefix="/api/v1/stream", tags=["Stream"])
app.include_router(log_router, prefix="/api/v1/logs", tags=["Logs"])

@app.get("/")
async def root():
    return {"message": "YOLO Tracking API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
