"""Barre d'actions inférieure"""

from __future__ import annotations
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from ..config import Theme


class BottomBar(QWidget):

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("bottombar")
        self.setFixedHeight(52)

        self.btn_add = QPushButton("+  Add Leg", objectName="btn_add")
        self.btn_start = QPushButton("▶  Start All", objectName="btn_start")
        self.btn_stop = QPushButton("■  Stop All", objectName="btn_stop")
        self.btn_strategy = QPushButton("◆  Strategy", objectName="btn_strategy")
        self._tick_label = QLabel("Ticks: 0")
        self._build()

    def _build(self) -> None:
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(10)

        for btn in (self.btn_add, self.btn_start, self.btn_stop, self.btn_strategy):
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            lay.addWidget(btn)

        lay.addStretch()
        self._tick_label.setStyleSheet(
            f"color:{Theme.MUTED}; font-family:Consolas; font-size:11px;"
        )
        lay.addWidget(self._tick_label)

    def update_tick_count(self, n: int) -> None:
        self._tick_label.setText(f"Ticks: {n:,}")