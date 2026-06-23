"""Feuille de style QSS globale"""

from .config import Theme


def _build() -> str:
    T = Theme
    return f"""
QMainWindow, QWidget {{
    background-color: {T.BG}; color: {T.TEXT};
    font-family: 'Segoe UI', Arial, sans-serif;
}}
QWidget#topbar {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {T.BG_PANEL}, stop:1 {T.BG});
    border-bottom: 1px solid {T.BORDER};
}}
QLabel#title {{ color: {T.TEXT}; font-size: 15px; font-weight: bold; letter-spacing: 2px; }}
QLabel#subtitle {{ color: {T.TEXT_DIM}; font-size: 11px; letter-spacing: 1px; }}
QTableWidget {{
    background-color: {T.BG}; gridline-color: {T.BG_PANEL}; color: {T.TEXT};
    font-family: 'Consolas', monospace; font-size: 12px; border: none; outline: none;
}}
QTableWidget::item {{ padding: 0px 8px; border: none; }}
QTableWidget::item:selected {{ background: #1f2937; color: {T.TEXT}; }}
QHeaderView::section {{
    background-color: {T.BG_PANEL}; color: {T.TEXT_DIM};
    font-family: 'Segoe UI', Arial; font-size: 10px; font-weight: bold;
    letter-spacing: 1px; padding: 8px 4px; border: none;
    border-bottom: 2px solid {T.BORDER}; border-right: 1px solid {T.BG_INPUT};
}}
QScrollBar:vertical {{ background: {T.BG_PANEL}; width: 7px; border-radius: 4px; }}
QScrollBar::handle:vertical {{ background: {T.BORDER}; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {T.ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ height: 0; }}
QLineEdit {{
    background: transparent; color: {T.TEXT}; border: none;
    border-bottom: 1px solid transparent; border-radius: 0px; padding: 3px 6px;
    font-family: 'Consolas', monospace; font-size: 12px;
    selection-background-color: #1f6feb;
}}
QLineEdit:focus {{ border-bottom: 1px solid {T.ACCENT}; background: transparent; }}
QLineEdit:hover {{ border-bottom: 1px solid {T.MUTED}; }}
QWidget#bottombar {{ background: {T.BG_PANEL}; border-top: 1px solid {T.BORDER}; }}
QPushButton#btn_add {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #238636, stop:1 #1a6e2a);
    color: #fff; border: 1px solid #2ea043; border-radius: 7px;
    font-size: 12px; font-weight: bold; padding: 8px 18px;
}}
QPushButton#btn_add:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #2ea043, stop:1 #238636);
}}
QPushButton#btn_start {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #1f4a8a, stop:1 #163570);
    color: {T.ACCENT}; border: 1px solid #1f6feb; border-radius: 7px;
    font-size: 12px; font-weight: bold; padding: 8px 18px;
}}
QPushButton#btn_start:hover {{ background: #1f6feb; color: #fff; }}
QPushButton#btn_stop {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #5a1a1a, stop:1 #3a1010);
    color: {T.RED}; border: 1px solid #da3633; border-radius: 7px;
    font-size: 12px; font-weight: bold; padding: 8px 18px;
}}
QPushButton#btn_stop:hover {{ background: #da3633; color: #fff; }}
QPushButton#btn_strategy {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #3a2060, stop:1 #281545);
    color: {T.ACCENT2}; border: 1px solid #8957e5; border-radius: 7px;
    font-size: 12px; font-weight: bold; padding: 8px 18px;
}}
QPushButton#btn_strategy:hover {{ background: #8957e5; color: #fff; }}
QWidget#strat_panel {{ background: {T.BG_PANEL}; border-top: 1px solid {T.BORDER}; }}
QTableWidget#strat_table {{
    background: {T.BG_PANEL}; gridline-color: {T.BG}; font-family: 'Consolas', monospace;
    font-size: 11px; border: none; outline: none;
}}
QTableWidget#strat_table QHeaderView::section {{
    background-color: #1c2128; font-size: 10px; padding: 5px;
    border: none; border-bottom: 1px solid {T.BORDER};
}}
"""


STYLESHEET = _build()