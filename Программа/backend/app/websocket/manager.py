import json
from collections import defaultdict
from typing import Dict, List

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        # Личные чаты: ключ — frozenset из двух user_id
        self._personal: Dict[frozenset, List[WebSocket]] = defaultdict(list)
        # Групповые чаты: ключ — work_group_id
        self._groups: Dict[int, List[WebSocket]] = defaultdict(list)

    async def connect_personal(self, ws: WebSocket, user_a: int, user_b: int):
        await ws.accept()
        self._personal[frozenset({user_a, user_b})].append(ws)

    async def connect_group(self, ws: WebSocket, group_id: int):
        await ws.accept()
        self._groups[group_id].append(ws)

    def disconnect_personal(self, ws: WebSocket, user_a: int, user_b: int):
        key = frozenset({user_a, user_b})
        if ws in self._personal[key]:
            self._personal[key].remove(ws)

    def disconnect_group(self, ws: WebSocket, group_id: int):
        if ws in self._groups[group_id]:
            self._groups[group_id].remove(ws)

    async def broadcast_personal(self, user_a: int, user_b: int, data: dict):
        key = frozenset({user_a, user_b})
        text = json.dumps(data, ensure_ascii=False, default=str)
        for ws in list(self._personal[key]):
            try:
                await ws.send_text(text)
            except Exception:
                self._personal[key].remove(ws)

    async def broadcast_group(self, group_id: int, data: dict):
        text = json.dumps(data, ensure_ascii=False, default=str)
        for ws in list(self._groups[group_id]):
            try:
                await ws.send_text(text)
            except Exception:
                self._groups[group_id].remove(ws)


manager = ConnectionManager()
