"""Table principale — lignes d'options, streaming, rendu des ticks"""

from __future__ import annotations
from typing import Optional

from PyQt6.QtCore import QEvent, QObject, Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QHeaderView,
    QLineEdit, QPushButton, QTableWidget, QWidget,
)

from ..config import (
    COL_IDX, COLUMNS, INPUT_KEYS, INPUT_ORDER,
    OUTPUT_COLORS, OUTPUT_KEYS, PLACEHOLDERS, STRATEGY_KEYS, Theme,
)
from ..models import RowState
from ..utils import build_instrument, format_number, make_table_item, wrap_in_cell_widget
from ..websocket_manager import WebSocketManager


class OptionsTable(QTableWidget):
    """Grille d'options avec édition inline et streaming live"""

    def __init__(self, ws: WebSocketManager, parent: Optional[QWidget] = None) -> None:
        super().__init__(0, len(COLUMNS), parent)
        self._ws = ws
        self._rows: list[RowState] = []
        self._tick_count = 0
        self._init_headers()
        self._init_settings()

    def _init_headers(self) -> None:
        self.setHorizontalHeaderLabels([c.label for c in COLUMNS])
        hdr = self.horizontalHeader()
        for i, col in enumerate(COLUMNS):
            self.setColumnWidth(i, col.width)
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)

    def _init_settings(self) -> None:
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setHighlightSections(False)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.verticalHeader().setDefaultSectionSize(44)

    # -- API publique ---------------------------------------------------------

    @property
    def tick_count(self) -> int:
        return self._tick_count

    def add_row(self) -> None:
        """Ajoute une ligne d'instrument"""
        idx = self.rowCount()
        self.insertRow(idx)
        self.setRowHeight(idx, 44)
        state = RowState()
        bg = self._row_bg(idx)
        self._build_inputs(idx, state, bg)
        self._build_outputs(idx, bg)
        self._build_live_btn(idx, state, bg)
        self._build_del_btn(idx, state, bg)
        self._rows.append(state)

    def process_tick(self, instrument: str, data: dict) -> None:
        for idx, s in enumerate(self._rows):
            if s.instrument == instrument:
                self._render_tick(idx, data)
                break
        self._tick_count += 1

    def start_all(self) -> None:
        for i, s in enumerate(self._rows):
            if not s.is_live:
                self._start(i)

    def stop_all(self) -> None:
        for i, s in enumerate(self._rows):
            if s.is_live:
                self._stop(i)

    def collect_strategy_data(self) -> list[tuple[str, dict[str, str]]]:
        result = []
        for idx, state in enumerate(self._rows):
            inst = state.instrument or self._inst_for(idx)
            vals = {}
            for key in STRATEGY_KEYS:
                col = COL_IDX.get(key)
                item = self.item(idx, col) if col is not None else None
                vals[key] = item.text() if item else "—"
            result.append((inst, vals))
        return result

    # -- Construction ---------------------------------------------------------

    def _build_inputs(self, idx: int, state: RowState, bg: str) -> None:
        for fi, key in enumerate(INPUT_KEYS):
            ed = QLineEdit()
            ed.setPlaceholderText(PLACEHOLDERS[key])
            ed.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ed.setProperty("row_idx", idx)
            ed.setProperty("field_idx", fi)
            ed.returnPressed.connect(lambda f=fi, r=idx: self._on_enter(r, f))
            ed.installEventFilter(self)
            state.inputs[key] = ed

            w = QWidget()
            w.setStyleSheet(f"background:{bg};")
            wl = QHBoxLayout(w)
            wl.setContentsMargins(4, 4, 4, 4)
            wl.addWidget(ed)
            self.setCellWidget(idx, COL_IDX[key], w)

    def _build_outputs(self, idx: int, bg: str) -> None:
        for key in OUTPUT_KEYS:
            item = make_table_item("—", OUTPUT_COLORS.get(key))
            item.setBackground(QColor(bg))
            self.setItem(idx, COL_IDX[key], item)

    def _build_live_btn(self, idx: int, state: RowState, bg: str) -> None:
        btn = QPushButton("⏺")
        btn.setFixedSize(36, 30)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(self._live_css(False))
        btn.clicked.connect(lambda _, r=idx: self._toggle(r))
        state.inputs["_btn_live"] = btn
        self.setCellWidget(idx, COL_IDX["status"], wrap_in_cell_widget(btn, bg))

    def _build_del_btn(self, idx: int, state: RowState, bg: str) -> None:
        btn = QPushButton("✕")
        btn.setFixedSize(32, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(
            f"background:transparent; color:{Theme.MUTED};"
            f"border:1px solid {Theme.BORDER}; border-radius:6px; font-size:12px;"
        )
        btn.clicked.connect(lambda _, r=idx: self._delete(r))
        state.inputs["_btn_del"] = btn
        self.setCellWidget(idx, COL_IDX["delete"], wrap_in_cell_widget(btn, bg))

    # -- Navigation clavier ---------------------------------------------------

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.KeyPress and isinstance(obj, QLineEdit):
            k = event.key()
            if k in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab):
                ri, fi = obj.property("row_idx"), obj.property("field_idx")
                if ri is not None and fi is not None:
                    (self._fwd if k == Qt.Key.Key_Tab else self._bwd)(ri, fi)
                    return True
        return super().eventFilter(obj, event)

    def _fwd(self, ri: int, fi: int) -> None:
        nxt = fi + 1
        if nxt < len(INPUT_ORDER):
            self._focus(ri, INPUT_ORDER[nxt])
        else:
            if not self._rows[ri].is_live:
                self._start(ri)
            if ri + 1 < len(self._rows):
                self._focus(ri + 1, INPUT_ORDER[0])

    def _bwd(self, ri: int, fi: int) -> None:
        prev = fi - 1
        if prev >= 0:
            self._focus(ri, INPUT_ORDER[prev])
        elif ri > 0:
            self._focus(ri - 1, INPUT_ORDER[-1])

    def _on_enter(self, ri: int, fi: int) -> None:
        nxt = fi + 1
        if nxt < len(INPUT_ORDER):
            self._focus(ri, INPUT_ORDER[nxt])
        else:
            self._resub(ri)
            if ri + 1 < len(self._rows):
                self._focus(ri + 1, INPUT_ORDER[0])

    def _focus(self, ri: int, key: str) -> None:
        try:
            self._rows[ri].inputs[key].setFocus()
        except (IndexError, KeyError):
            pass

    # -- Suppression ----------------------------------------------------------

    def _delete(self, ri: int) -> None:
        if self.rowCount() <= 1:
            return
        state = self._rows[ri]
        if state.instrument:
            self._ws.unsubscribe(state.instrument)
        self.removeRow(ri)
        self._rows.pop(ri)
        self._rebind()

    def _rebind(self) -> None:
        for ri, state in enumerate(self._rows):
            for bk, factory in (
                ("_btn_live", lambda r: lambda _, x=r: self._toggle(x)),
                ("_btn_del", lambda r: lambda _, x=r: self._delete(x)),
            ):
                btn: QPushButton = state.inputs[bk]
                try:
                    btn.clicked.disconnect()
                except RuntimeError:
                    pass
                btn.clicked.connect(factory(ri))

    # -- Streaming ------------------------------------------------------------

    def _toggle(self, ri: int) -> None:
        if self._rows[ri].is_live:
            self._stop(ri)
        else:
            self._start(ri)

    def _start(self, ri: int) -> None:
        s = self._rows[ri]
        s.instrument = self._inst_for(ri)
        s.is_live = True
        self._ws.subscribe(s.instrument)
        s.inputs["_btn_live"].setStyleSheet(self._live_css(True))

    def _stop(self, ri: int) -> None:
        s = self._rows[ri]
        if s.instrument:
            self._ws.unsubscribe(s.instrument)
        s.is_live = False
        s.inputs["_btn_live"].setStyleSheet(self._live_css(False))

    def _resub(self, ri: int) -> None:
        if self._rows[ri].is_live:
            self._stop(ri)
            self._start(ri)

    # -- Rendu ticks ----------------------------------------------------------

    def _render_tick(self, ri: int, data: dict) -> None:
        bid = data.get("best_bid_price")
        ask = data.get("best_ask_price")
        mid = round((bid + ask) / 2, 5) if bid is not None and ask is not None else None
        g = data.get("greeks", {})
        bg = self._row_bg(ri)

        updates = [
            ("bid", bid, 4), ("offer", ask, 4), ("mid", mid, 5),
            ("delta", g.get("delta"), 4), ("iv", data.get("mark_iv"), 2),
            ("gamma", g.get("gamma"), 6), ("vega", g.get("vega"), 2),
            ("theta", g.get("theta"), 2),
        ]

        for key, val, dec in updates:
            col = COL_IDX.get(key)
            if col is None:
                continue
            text = format_number(val, dec) if val is not None else "—"
            if key == "iv" and val is not None:
                text += "%"

            item = self.item(ri, col)
            if item is None:
                item = make_table_item()
                self.setItem(ri, col, item)

            prev = item.text()
            item.setText(text)
            item.setForeground(QColor(OUTPUT_COLORS.get(key, Theme.TEXT)))

            if key == "bid" and prev not in ("—", text):
                self._flash(item, text, prev, bg)
            else:
                item.setBackground(QColor(bg))

    def _flash(self, item, new: str, prev: str, bg: str) -> None:
        try:
            c = "#1a3a2a" if float(new) > float(prev) else "#3a1a1a"
            item.setBackground(QColor(c))
            QTimer.singleShot(350, lambda: item.setBackground(QColor(bg)))
        except ValueError:
            pass

    # -- Helpers --------------------------------------------------------------

    def _inst_for(self, ri: int) -> str:
        inp = self._rows[ri].inputs
        return build_instrument(
            inp["currency"].text() or PLACEHOLDERS["currency"],
            inp["expiry"].text() or PLACEHOLDERS["expiry"],
            inp["cp"].text() or PLACEHOLDERS["cp"],
            inp["strike"].text() or PLACEHOLDERS["strike"],
        )

    @staticmethod
    def _row_bg(ri: int) -> str:
        return Theme.BG_ROW if ri % 2 == 0 else Theme.BG_ROW_ALT

    @staticmethod
    def _live_css(active: bool) -> str:
        if active:
            return (
                "background:#1a3a1f; color:#3fb950;"
                "border:1px solid #2ea043; border-radius:6px; font-size:13px;"
            )
        return (
            f"background:#21262d; color:{Theme.MUTED};"
            f"border:1px solid {Theme.BORDER}; border-radius:6px; font-size:13px;"
        )