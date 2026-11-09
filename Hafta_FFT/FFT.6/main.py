"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.6
Eşik Altı Harmonikleri Silen Frekans Uzayı Filtresi

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur, gurultu_ekle, fft_1d, ifft_1d, snr_hesapla


def esik_alti_harmonik_filtrele(sinyal, genlik_esigi):
    """
    Sinyali kendi fft_1d ile frekans uzayına taşır, genliği genlik_esigi altındaki
    tüm harmonikleri sıfırlar ve ifft_1d ile zaman uzayına geri döndürür.
    """
    n = len(sinyal)
    X = fft_1d(sinyal)
    genlikler = np.abs(X) * (2.0 / n)
    maske = genlikler >= genlik_esigi
    X_filtreli = np.where(maske, X, 0.0 + 0.0j)
    temizlenmis = np.real(ifft_1d(X_filtreli))
    kalan_harmonik = int(np.sum(maske))
    return temizlenmis, X, X_filtreli, kalan_harmonik


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n, fs = 512, 512.0
    t, s1 = sinus_vektoru_olustur(n, fs, genlik=12.0, frekans=50.0)
    _, s2 = sinus_vektoru_olustur(n, fs, genlik=5.0, frekans=30.0)
    temiz = s1 + s2
    gurultulu = gurultu_ekle(temiz, genlik=12.0, gurultu_orani=0.45, tur="gauss", seed=42)

    esik = 2.0
    filtreli, X_ham, X_flt, kalan = esik_alti_harmonik_filtrele(gurultulu, genlik_esigi=esik)

    snr_ham = snr_hesapla(temiz, gurultulu)
    snr_flt = snr_hesapla(temiz, filtreli)
    mse_ham = float(np.mean((temiz - gurultulu) ** 2))
    mse_flt = float(np.mean((temiz - filtreli) ** 2))

    print("=" * 72)
    print("  Görev FFT.6: Eşik Altı Harmonikleri Silen Frekans Filtresi")
    print("=" * 72)
    print(f"  Eşik: {esik:.2f} | Kalan Harmonik: {kalan}/{n} (Pozitif+Negatif eşlenik 2 frekans = 4 bin)")
    print(f"  Gürültülü SNR: {snr_ham:6.2f} dB (MSE: {mse_ham:6.3f}) -> Filtreli SNR: {snr_flt:6.2f} dB (MSE: {mse_flt:6.4f})")
    print(f"  SNR İyileşmesi: +{snr_flt - snr_ham:.2f} dB!")

    frekanslar = np.arange(n // 2) * (fs / n)
    g_ham = np.abs(X_ham[: n // 2]) * (2.0 / n)
    g_flt = np.abs(X_flt[: n // 2]) * (2.0 / n)

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle("Hafta FFT - Görev 6: Eşik Altı Harmonikleri Silen Frekans Uzayı Filtresi", fontsize=13, fontweight="bold")

    axes[0, 0].plot(t[:128], gurultulu[:128], color="#dd6b20", alpha=0.85, label=f"Gürültülü ({snr_ham:.1f} dB)")
    axes[0, 0].plot(t[:128], temiz[:128], "--", color="black", linewidth=1.2, label="Orijinal")
    axes[0, 0].set_title("Gürültülü Toplam Sinyal (İlk 0.25 sn)", fontweight="bold")
    axes[0, 0].legend(); axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(frekanslar[:100], g_ham[:100], color="#c53030", label="Gürültülü Spektrum")
    axes[0, 1].axhline(esik, color="#2b6cb0", linestyle="--", linewidth=1.6, label=f"Eşik = {esik:.1f}")
    axes[0, 1].set_title("Frekans Spektrumu ve Eşik Çizgisi", fontweight="bold")
    axes[0, 1].set_xlabel("Frekans (Hz)"); axes[0, 1].legend(); axes[0, 1].grid(alpha=0.3)

    axes[1, 0].stem(frekanslar[:100], g_flt[:100], linefmt="#2f855a", markerfmt="go", basefmt=" ")
    axes[1, 0].set_title(f"Filtrelenmiş Spektrum (Yalnızca {kalan // 2} Baskın Frekans Kaldı)", fontweight="bold")
    axes[1, 0].set_xlabel("Frekans (Hz)"); axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(t[:128], filtreli[:128], color="#2f855a", linewidth=2.0, label=f"IFFT Filtreli ({snr_flt:.1f} dB)")
    axes[1, 1].plot(t[:128], temiz[:128], "--", color="black", linewidth=1.2, label="Orijinal")
    axes[1, 1].set_title(f"Ters FFT Sonucu (+{snr_flt - snr_ham:.1f} dB SNR Kazancı)", fontweight="bold")
    axes[1, 1].set_xlabel("Zaman (sn)"); axes[1, 1].legend(); axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "frekans_filtresi_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "frekans_filtresi_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.6 — Eşik Altı Harmonikleri Silen Frekans Filtresi Raporu\n")
        fp.write(f"Eşik: {esik:.2f}, Kalan harmonik: {kalan}/{n}\n")
        fp.write(f"Ham SNR: {snr_ham:.2f} dB (MSE={mse_ham:.4f}) -> Filtreli SNR: {snr_flt:.2f} dB (MSE={mse_flt:.4f})\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
