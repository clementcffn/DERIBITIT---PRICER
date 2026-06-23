"""Gestionnaire WebSocket Deribit (thread dédié)"""

from __future__ import annotations

import asyncio
import json
from typing import Optional

import websockets
from PyQt6.QtCore import QObject, QThread, pyqtSignal

from .config import WS_URL


class WebSocketManager(QThread):
    """Connexion WS avec reconnexion auto et re-souscription"""

    tick = pyqtSignal(str, dict)
    connected = pyqtSignal(bool)

    _RECONNECT_DELAY = 3

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._running = True
        self._channels: set[str] = set()
        self._req_id = 0

    def run(self) -> None:
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.run_until_complete(self._connection_loop())

    # -- API publique ---------------------------------------------------------

    def subscribe(self, instrument: str) -> None:
        channel = f"ticker.{instrument}.100ms"
        if channel in self._channels:
            return
        self._channels.add(channel)
        self._schedule(self._send_sub([channel]))

    def unsubscribe(self, instrument: str) -> None:
        channel = f"ticker.{instrument}.100ms"
        self._channels.discard(channel)
        self._schedule(self._send_unsub([channel]))

    def stop(self) -> None:
        self._running = False
        if self._loop:
            self._loop.call_soon_threadsafe(self._loop.stop)

    # -- Interne --------------------------------------------------------------

    def _schedule(self, coro) -> None:
        if self._ws and self._loop:
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    async def _connection_loop(self) -> None:
        while self._running:
            self._ws = None
            try:
                async with websockets.connect(
                    WS_URL, ping_interval=20, ping_timeout=10, open_timeout=10
                ) as ws:
                    self._ws = ws
                    self.connected.emit(True)
                    if self._channels:
                        await self._send_sub(list(self._channels))
                    await self._listen(ws)
                    self.connected.emit(False)
            except asyncio.CancelledError:
                break
            except Exception as exc:
                print(f"[WS] {type(exc).__name__}: {exc}")
                self.connected.emit(False)
            finally:
                self._ws = None
            if self._running:
                await asyncio.sleep(self._RECONNECT_DELAY)

    async def _listen(self, ws) -> None:
        async for raw in ws:
            try:
                msg = json.loads(raw)
                if msg.get("method") == "subscription":
                    p = msg["params"]
                    ch = p["channel"]
                    inst = ch[len("ticker."):-len(".100ms")]
                    self.tick.emit(inst, p["data"])
            except Exception as exc:
                print(f"[WS] Parse: {exc}")

    async def _send_sub(self, channels: list[str]) -> None:
        await self._ws.send(json.dumps({
            "jsonrpc": "2.0", "id": self._next_id(),
            "method": "public/subscribe", "params": {"channels": channels},
        }))

    async def _send_unsub(self, channels: list[str]) -> None:
        await self._ws.send(json.dumps({
            "jsonrpc": "2.0", "id": self._next_id(),
            "method": "public/unsubscribe", "params": {"channels": channels},
        }))
