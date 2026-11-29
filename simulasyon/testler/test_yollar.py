"""Taşınma sonrası bütün gerekli dosyaların çalışma dizininden bağımsız bulunmasını sınar."""
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from src import yollar  # noqa: E402

GEREKLILER = (
    yollar.CONFIG,
    yollar.ISTEMLER / "ogretmen_sistem_v1.md",
    yollar.ISTEMLER / "ogrenci_tur_v1.md",
    yollar.ISTEMLER / "ogrenci_acilis_v1.md",
    yollar.ISTEMLER / "yasakli_ifadeler.yaml",
    yollar.KAYNAK_VERI / "eslesme_train.jsonl",
    yollar.KAYNAK_VERI / "eslesme_test.jsonl",
)


@pytest.mark.parametrize("yol", GEREKLILER, ids=lambda p: str(p.relative_to(yollar.KOK)))
def test_gerekli_dosya_var(yol):
    assert yol.is_file(), f"Eksik dosya: {yol}"
