"""WebSocket 连接管理器"""
from __future__ import annotations
import asyncio
import json
from typing import Any

from fastapi import WebSocket


class WebSocketManager:
    """管理所有 WebSocket 连接，支持广播"""

    def __init__(self):
        self._connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self._connections:
            self._connections.remove(ws)

    async def broadcast(self, message: dict[str, Any]):
        """向所有连接的客户端广播消息"""
        dead = []
        for ws in self._connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    @property
    def active_count(self) -> int:
        return len(self._connections)


ws_manager = WebSocketManager()