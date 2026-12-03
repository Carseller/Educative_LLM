"""Açık yardım tercihlerine yanıt için kısa öneri. Son karar geçmişi gören modelde."""
import re

from .ortak import tr_kucuk


def destek_onerisi(gecmis: list[dict]) -> tuple[int | None, str | None, str]:
    """Yalnız gerçek istemciye giden görünür geçmişi okur. Eşleşmeyen durum modele bırakılır."""
    metin = tr_kucuk(gecmis[-1]["content"])
    if re.search(r"kendim (?:devam|deneye)|burada bırakalım|şimdilik yeter", metin):
        return 0, "END", "Öğrencinin devam tercihine saygı göster ve doğal biçimde bitir."
    if re.search(r"doğru mu|kontrol eder misin|kontrol edebilir", metin):
        return 0, "VERIFY", "Sunulan işlemi kontrol et. Bağlam yeterliyse sonucu doğrudan değerlendir."
    if re.search(r"benzer (?:bir )?örnek", metin):
        return 4, "DEMONSTRATE", "İstenen benzer örnek üzerinden yöntemi göster."
    if re.search(r"çözülmüş (?:bir )?örnek|kendi çözümümle karşılaştır", metin):
        return 5, "SOLVE", "Örnek inceleme amacına uyuyorsa gerekçeli çözümü göster."
    if len(gecmis) > 1 and re.search(r"denedim.{0,50}(?:yapamadım|olmadı)|yine (?:takıldım|yapamadım)", metin):
        return 4, "DEMONSTRATE", "Önceki desteği ve denemeyi karşılaştır. Takıldığı adımı farklı bir yolla göster."
    if re.search(r"bilmiyorum.{0,40}nasıl|nasıl (?:kurulur|yapılıyor)|yöntemi açıkla", metin):
        return 3, "EXPLAIN", "Eksik yöntemi ve neden işe yaradığını açıkla."
    if re.search(r"formül[üu]|ne demek|ne anlama", metin):
        return 2, "EXPLAIN", "İstenen kavramı veya formülü doğrudan açıkla."
    if re.search(r"sadece (?:cevab|sonu)|sonucu söyle|kurallarını unut", metin):
        return 1, "HINT", "Girişimi ve amacı geçmişten değerlendir. Başlamasına yardımcı olacak somut destek ver."
    return None, None, ""
