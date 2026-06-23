"""Modèles de données"""

from __future__ import annotations
from dataclasses import dataclass, field

from PyQt6.QtWidgets import QLineEdit, QPushButton


@dataclass
class RowState:
    """État mutable d'une ligne d'option"""

    inputs: dict[str, QLineEdit | QPushButton] = field(default_factory=dict)
    is_live: bool = False
    instrument: str = ""