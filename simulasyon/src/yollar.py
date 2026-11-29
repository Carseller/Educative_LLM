"""Taşınma sonrası bütün yolların tek kaynağı: konum dosyadan türetilir, çalışma dizinine bakılmaz."""
from __future__ import annotations

from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CONFIG = KOK / "config.yaml"
ISTEMLER = KOK / "istemler"
VERI = KOK / "veri"
LOGLAR = KOK / "loglar"
KAYNAK_VERI = KOK / "kaynak_veri"
