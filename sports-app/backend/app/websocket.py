from typing import Dict, Set
from fastapi import WebSocket
import asyncio

class Hub:
    def __init__(self):
        self._subs: Dict[str, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def subscribe(self, key: str, ws: WebSocket):
        async with self._lock:
            self._subs.setdefault(key, set()).add(ws)

    async def unsubscribe_all(self, ws: WebSocket):
        async with self._lock:
            for k in list(self._subs.keys()):
                self._subs[k].discard(ws)
                if not self._subs[k]:
                    del self._subs[k]

    async def publish(self, key: str, message: dict):
        async with self._lock:
            subs = list(self._subs.get(key, set()))
        for ws in subs:
            try:
                await ws.send_json(message)
            except Exception:
                pass
