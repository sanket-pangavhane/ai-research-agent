import json

import redis.asyncio as aioredis
from fastapi import WebSocket

from app.config import settings


class WebSocketManager:
    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()

    async def send(self, websocket: WebSocket, data: dict) -> None:
        await websocket.send_text(json.dumps(data))

    async def listen_and_forward(
        self,
        websocket: WebSocket,
        report_id: str,
    ) -> None:
        r = aioredis.from_url(
            settings.REDIS_URL, decode_responses=True
        )
        pubsub = r.pubsub()
        await pubsub.subscribe(f"research:{report_id}")

        try:
            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue

                await websocket.send_text(message["data"])

                payload = json.loads(message["data"])
                if payload.get("event") in ("completed", "failed"):
                    break
        finally:
            await pubsub.unsubscribe(f"research:{report_id}")
            await r.aclose()


manager = WebSocketManager()
