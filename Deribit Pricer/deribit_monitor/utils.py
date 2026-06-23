"""Fonctions utilitaires"""

from __future__ import annotations
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QHBoxLayout, QTableWidgetItem, QWidget

from .config import Theme


def build_instrument(currency: str, expiry: str, cp: str, strike: str) -> str:
    """Construit le nom Deribit (ex: BTC-25DEC26-35000-P)"""
    cp = cp.strip().upper()
    cp = "C" if cp in ("C", "CALL") else "P" if cp in ("P", "PUT") else cp
    return f"{currency.strip().upper()}-{expiry.strip().upper()}-{strike.strip()}-{cp}"


def format_number(value, decimals: int = 4) -> str:
    """Formate un nombre ou retourne '—'"""
    try:
        return f"{float(value):.{decimals}f}"
    except (TypeError, ValueError):
        return "—"


def make_table_item(
    text: str = "—",
    color: Optional[str] = None,
    bold: bool = False,
) -> QTableWidgetItem:
    """Item non-éditable, centré"""
    item = QTableWidgetItem(text)
    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
    item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
    if color:
        item.setForeground(QColor(color))
    if bold:
        font = item.font()
        font.setBold(True)
        item.setFont(font)
    return item


def wrap_in_cell_widget(widget: QWidget, bg: str = Theme.BG) -> QWidget:
    """Enveloppe un widget centré pour setCellWidget"""
    container = QWidget()
    container.setStyleSheet(f"background:{bg};")
    layout = QHBoxLayout(container)
    layout.setContentsMargins(4, 0, 4, 0)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(widget)
    return container