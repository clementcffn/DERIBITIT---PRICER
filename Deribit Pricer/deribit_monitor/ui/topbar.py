"""Barre supérieure — branding + badge connexion"""

from __future__ import annotations
from typing import Optional

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget

from ..config import Theme


class TopBar(QWidget):

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("topbar")
        self.setFixedHeight(56)
        self._badge: Optional[QLabel] = None
        self._build()

    def _build(self) -> None:
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 0, 20, 0)
        lay.setSpacing(0)

        dot = QLabel("●")
        dot.setStyleSheet(f"color:{Theme.ACCENT}; font-size:18px; margin-right:10px;")
        title = QLabel("DERIBIT  OPTIONS  MONITOR", objectName="title")
        div = QFrame(frameShape=QFrame.Shape.VLine)
        div.setStyleSheet(f"color:{Theme.BORDER}; margin:12px 16px;")
        sub = QLabel("Real-time Pricer", objectName="subtitle")

        for w in (dot, title, div, sub):
            lay.addWidget(w)
        lay.addStretch()

        marex = QLabel("MAREX")
        marex.setStyleSheet(
            f"color:{Theme.TEXT_DIM}; font-size:10px; font-weight:bold;"
            f"letter-spacing:3px; border:1px solid {Theme.BORDER};"
            f"border-radius:4px; padding:3px 9px;"
        )
        lay.addWidget(marex)
        lay.addSpacing(14)

        self._badge = QLabel("⏳ Connecting…")
        self._badge.setStyleSheet(self._css(False))
        lay.addWidget(self._badge)

    def set_connected(self, ok: bool) -> None:
        self._badge.setText("🟢 Live" if ok else "🔴 Reconnecting…")
        self._badge.setStyleSheet(self._css(ok))

    @staticmethod
    def _css(ok: bool) -> str:
        if ok:
            return (
                f"color:{Theme.GREEN}; background:#1a3a1f;"
                f"border:1px solid #2ea043; border-radius:10px;"
                f"font-size:11px; font-family:Consolas; padding:4px 12px;"
            )
        return (
            f"color:{Theme.RED}; background:#3a1a1a;"
            f"border:1px solid #da3633; border-radius:10px;"
            f"font-size:11px; font-family:Consolas; padding:4px 12px;"
        )