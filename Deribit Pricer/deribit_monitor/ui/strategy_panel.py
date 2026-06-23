"""Panneau stratégie — résumé greeks + net"""

from __future__ import annotations
from typing import Optional

from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel,
    QTableWidget, QVBoxLayout, QWidget,
)

from ..config import NET_GREEK_KEYS, OUTPUT_COLORS, STRATEGY_KEYS, Theme
from ..utils import make_table_item


class StrategyPanel(QWidget):

    _HEADERS = ["Instrument", "Bid", "Offer", "Mid",
                "Delta", "IV %", "Gamma", "Vega", "Theta"]

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("strat_panel")
        self.setFixedHeight(200)
        self.table: Optional[QTableWidget] = None
        self._build()
        self.hide()

    def _build(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        hdr = QLabel("◆  STRATEGY SUMMARY")
        hdr.setStyleSheet(
            f"color:{Theme.ACCENT2}; font-size:11px; font-weight:bold;"
            f"letter-spacing:2px; padding:7px 14px 4px 14px;"
        )
        lay.addWidget(hdr)

        self.table = QTableWidget(0, len(self._HEADERS), objectName="strat_table")
        self.table.setHorizontalHeaderLabels(self._HEADERS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        for i in range(1, len(self._HEADERS)):
            self.table.setColumnWidth(i, 90)
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)

        lay.addWidget(self.table)

    def render(self, rows: list[tuple[str, dict[str, str]]]) -> None:
        """Remplit la table : legs + ligne NET GREEKS."""
        n = len(rows)
        self.table.setRowCount(n + 1)
        net: dict[str, float] = {k: 0.0 for k in NET_GREEK_KEYS}
        colors = [OUTPUT_COLORS.get(k, Theme.TEXT) for k in STRATEGY_KEYS]

        for ri, (inst, vals) in enumerate(rows):
            self.table.setItem(ri, 0, make_table_item(inst, Theme.TEXT_DIM))
            for ci, key in enumerate(STRATEGY_KEYS):
                text = vals.get(key, "—")
                self.table.setItem(ri, ci + 1, make_table_item(text, colors[ci]))
                if key in net:
                    try:
                        net[key] += float(text.replace("%", ""))
                    except (ValueError, AttributeError):
                        pass

        self.table.setItem(n, 0, make_table_item("NET GREEKS", Theme.ACCENT2, bold=True))
        for ci, key in enumerate(STRATEGY_KEYS):
            val = net.get(key)
            text = f"{val:.4f}" if val else "—"
            self.table.setItem(n, ci + 1, make_table_item(text, colors[ci], bold=True))