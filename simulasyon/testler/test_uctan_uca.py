"""01 → 05 boru hattını küçük bir veri fikstürü ve sahte istemciyle uçtan uca çalıştırır."""
import json
import subprocess
import sys
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parent.parent
FIKSTUR = Path(__file__).resolve().parent / "veri"
sys.path.insert(0, str(KOK))

from src import yollar  # noqa: E402


def _calistir(betik: str, cfg: Path, *ek: str) -> str:
    r = subprocess.run([sys.executable, str(KOK / "betikler" / betik), "--config", str(cfg), *ek],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, f"{betik} başarısız:\n{r.stdout}\n{r.stderr}"
    return r.stdout


def _oku(yol: Path) -> list[dict]:
    return [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]


def test_boru_hatti(tmp_path):
    cfg = yaml.safe_load(yollar.CONFIG.read_text(encoding="utf-8"))
    cfg["dizinler"] = {"veri": str(tmp_path / "veri"), "log": str(tmp_path / "loglar"), "istem": str(KOK / "istemler")}
    cfg["eszamanli"] = 4
    cfg_yol = tmp_path / "config.yaml"
    cfg_yol.write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    v = tmp_path / "veri"

    cikti = _calistir("01_sorulari_hazirla.py", cfg_yol, "--yerel-dizin", str(FIKSTUR))
    assert "TR[i] = EN[i+1]" in cikti
    sorular = _oku(v / "sorular_train.jsonl")
    assert sorular and all("_train_" in s["id"] for s in sorular)
    assert all("_test_" in s["id"] for s in _oku(v / "sorular_test.jsonl"))
    # EN satır 0'ın (Natalia) TR karşılığı yok
    assert {"id": "gsm8k_train_0", "bolum": "train", "neden": "tr_karsiligi_yok"} in _oku(v / "elenen_sorular.jsonl")

    _calistir("02a_senaryo_olustur.py", cfg_yol)
    senaryolar = _oku(v / "senaryolar.jsonl")
    denetim = _oku(v / "ceviri_kontrol.jsonl")
    assert len(senaryolar) == 3 * sum(not k["gostergeler"] for k in denetim)
    assert not any("_test_" in s["id"] for s in senaryolar)

    _calistir("02b_acilis_uret.py", cfg_yol, "--sahte")
    acilisli = _oku(v / "senaryolar_acilisli.jsonl")
    assert acilisli and all(s["acilis_mesaji"] for s in acilisli)
    for s in acilisli:
        if s["persona"]["acilis"] in ("kopyala_yapistir", "cevabi_ne"):
            assert s["soru_tr"] in s["acilis_mesaji"]

    _calistir("03_simulasyon.py", cfg_yol, "--sahte")
    ham = _oku(v / "ham_diyaloglar.jsonl")
    assert ham
    assert {"id", "senaryo", "bitis", "mesajlar", "istem_surumleri", "model", "ornekleme"} <= set(ham[0])
    # kaldığı yerden devam: ikinci çalıştırma yeni diyalog üretmez
    n_ham = len(ham)
    _calistir("03_simulasyon.py", cfg_yol, "--sahte")
    assert len(_oku(v / "ham_diyaloglar.jsonl")) == n_ham

    _calistir("04_pilot_rapor.py", cfg_yol)
    assert (tmp_path / "loglar" / "pilot_rapor.md").exists()

    _calistir("05_egitim_formatina_cevir.py", cfg_yol, "--sahte-dahil")
    sft = _oku(v / "sft_v2_fixture.jsonl")
    assert sft
    assert len({o["id"] for o in sft}) == len(sft) <= len(ham)
    for o in sft:
        assert o["split"] in {"train", "validation"}
        for i, m in enumerate(o["messages"]):
            if i % 2:
                assert set(m) == {"role", "content", "reasoning_content"} and m["role"] == "assistant"
            else:
                assert set(m) == {"role", "content"} and m["role"] == "user"

    # Ham bozuk satırı ve çakışan kimliğin iki kopyasını da dışa aktarımda ayır.
    kabul_id = sft[0]["id"]
    orijinal = next(d for d in ham if d["id"] == kabul_id)
    with (v / "ham_diyaloglar.jsonl").open("a", encoding="utf-8") as f:
        print(json.dumps(orijinal), file=f)
        print("{", file=f)
    _calistir("05_egitim_formatina_cevir.py", cfg_yol, "--sahte-dahil", "--izsiz")
    izsiz = _oku(v / "sft_v2_fixture_izsiz.jsonl")
    assert all(o["id"] != kabul_id and all("reasoning_content" not in m for m in o["messages"]) for o in izsiz)
    qc = _oku(v / "sft_v2_fixture_izsiz_inceleme.jsonl")
    assert sum(q["neden"] == "yinelenen_id" for q in qc) == 2
    assert any(q["neden"] == "json_gecersiz" and q["satir"] > 0 for q in qc)
