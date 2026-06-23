"""Configuration — constantes, thème, colonnes"""

from __future__ import annotations
from dataclasses import dataclass

WS_URL = "wss://www.deribit.com/ws/api/v2"


class Theme:
    """Palette centralisée (GitHub Dark)"""

    BG         = "#0d1117"
    BG_PANEL   = "#161b22"
    BG_ROW     = "#1c2128"
    BG_ROW_ALT = "#161b22"
    BG_INPUT   = "#21262d"
    ACCENT     = "#58a6ff"
    ACCENT2    = "#bc8cff"
    GREEN      = "#3fb950"
    RED        = "#f85149"
    YELLOW     = "#e3b341"
    CYAN       = "#39d0d8"
    ORANGE     = "#f0883e"
    MUTED      = "#484f58"
    TEXT       = "#c9d1d9"
    TEXT_DIM   = "#8b949e"
    BORDER     = "#30363d"


@dataclass(frozen=True)
class ColumnDef:
    """Métadonnées d'une colonne"""
    label: str
    key: str
    width: int


COLUMNS: list[ColumnDef] = [
    ColumnDef("Produit", "currency", 95),
    ColumnDef("Expiry",  "expiry",  105),
    ColumnDef("C / P",   "cp",       65),
    ColumnDef("Strike",  "strike",   95),
    ColumnDef("Bid",     "bid",      90),
    ColumnDef("Offer",   "offer",    90),
    ColumnDef("Mid",     "mid",      90),
    ColumnDef("Delta",   "delta",    80),
    ColumnDef("IV %",    "iv",       75),
    ColumnDef("Gamma",   "gamma",    90),
    ColumnDef("Vega",    "vega",     80),
    ColumnDef("Theta",   "theta",    80),
    ColumnDef("",        "status",   60),
    ColumnDef("",        "delete",   60),
]

COL_IDX: dict[str, int] = {col.key: i for i, col in enumerate(COLUMNS)}

INPUT_KEYS:  list[str] = ["currency", "expiry", "cp", "strike"]
OUTPUT_KEYS: list[str] = ["bid", "offer", "mid", "delta", "iv", "gamma", "vega", "theta"]
INPUT_ORDER: list[str] = INPUT_KEYS

PLACEHOLDERS: dict[str, str] = {
    "currency": "BTC",
    "expiry":   "25DEC26",
    "cp":       "P",
    "strike":   "35000",
}

OUTPUT_COLORS: dict[str, str] = {
    "bid":   Theme.GREEN,
    "offer": Theme.RED,
    "mid":   Theme.CYAN,
    "delta": Theme.ACCENT,
    "iv":    Theme.YELLOW,
    "gamma": Theme.ACCENT2,
    "vega":  Theme.ORANGE,
    "theta": Theme.RED,
}

STRATEGY_KEYS: list[str] = OUTPUT_KEYS
NET_GREEK_KEYS: set[str] = {"delta", "vega", "theta"}