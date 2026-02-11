from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
import asyncio
import time

from .db import Base, engine, SessionLocal
from .crud import upsert_leagues
from .websocket import Hub
from .api.routes import router
from .jobs.ingest import run_ingestor, ingest_once

app = FastAPI(title="Sports Live + Predictions (Hobby MVP)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
hub = Hub()

async def wait_for_db(max_attempts=30):
    """Wait for database to be ready with exponential backoff"""
    for attempt in range(max_attempts):
        try:
            with SessionLocal() as db:
                db.execute(text("SELECT 1"))
                print(f"✓ Database connection successful on attempt {attempt + 1}")
                return True
        except Exception as e:
            wait_time = min(2 ** attempt, 10)
            print(f"✗ Database connection failed (attempt {attempt + 1}/{max_attempts}): {e}. Retrying in {wait_time}s...")
            await asyncio.sleep(wait_time)
    raise RuntimeError("Failed to connect to database after maximum attempts")

@app.on_event("startup")
async def startup():
    await wait_for_db()
    
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        upsert_leagues(db)

    # ✅ Try to populate initial data, but don't fail if network is unavailable
    try:
        await ingest_once(hub)
    except Exception as e:
        print(f"⚠ Initial data ingestion failed (app will continue): {e}")

    # ✅ Then continue live loop
    asyncio.create_task(run_ingestor(hub))

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            msg = await ws.receive_json()
            if msg.get("action") == "subscribe":
                key = msg.get("key")
                if key:
                    await hub.subscribe(key, ws)
                    await ws.send_json({"type": "subscribed", "key": key})
    except Exception:
        pass
    finally:
        await hub.unsubscribe_all(ws)
