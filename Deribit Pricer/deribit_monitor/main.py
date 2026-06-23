"""Fenêtre principale et composition des widgets"""

from __future__ import annotations

import sys

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget

from .stylesheet import STYLESHEET
from .websocket_manager import WebSocketManager
from .ui import BottomBar, OptionsTable, StrategyPanel, TopBar


class MainWindow(QMainWindow):
    """Shell applicatif — assemble et connecte tous les composants."""

    _STRATEGY_REFRESH_MS = 1000

    def __init__(self, ws: WebSocketManager) -> None:
        super().__init__()
        self._ws = ws
        self._strategy_open = False

        self.setWindowTitle("Deribit Options Monitor — Marex")
        self.resize(1200, 620)
        self.setStyleSheet(STYLESHEET)

        self._build()
        self._connect()
        self._table.add_row()

    def _build(self) -> None:
        root = QWidget(objectName="central")
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self._topbar = TopBar()
        self._table = OptionsTable(self._ws)
        self._bottombar = BottomBar()
        self._strat = StrategyPanel()
        self._strat_timer = QTimer(self)

        lay.addWidget(self._topbar)
        lay.addWidget(self._table, stretch=1)
        lay.addWidget(self._bottombar)
        lay.addWidget(self._strat)

    def _connect(self) -> None:
        self._ws.tick.connect(self._on_tick)
        self._ws.connected.connect(self._topbar.set_connected)

        self._bottombar.btn_add.clicked.connect(self._table.add_row)
        self._bottombar.btn_start.clicked.connect(self._table.start_all)
        self._bottombar.btn_stop.clicked.connect(self._table.stop_all)
        self._bottombar.btn_strategy.clicked.connect(self._toggle_strat)

        self._strat_timer.setInterval(self._STRATEGY_REFRESH_MS)
        self._strat_timer.timeout.connect(self._refresh_strat)

    def _on_tick(self, instrument: str, data: dict) -> None:
        self._table.process_tick(instrument, data)
        self._bottombar.update_tick_count(self._table.tick_count)

    def _toggle_strat(self) -> None:
        if self._strategy_open:
            self._strat.hide()
            self._strat_timer.stop()
        else:
            self._strat.show()
            self._refresh_strat()
            self._strat_timer.start()
        self._strategy_open = not self._strategy_open

    def _refresh_strat(self) -> None:
        self._strat.render(self._table.collect_strategy_data())

    def closeEvent(self, event) -> None:
        self._ws.stop()
        super().closeEvent(event)


def main() -> None:
    """Point d'entrée."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    ws = WebSocketManager()
    win = MainWindow(ws)
    win.show()
    QTimer.singleShot(500, ws.start)

    sys.exit(app.exec())