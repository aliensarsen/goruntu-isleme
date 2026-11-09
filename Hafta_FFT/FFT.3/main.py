"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.3
Gürültülü 1B Sinyali Sıfırdan Gauss ve Medyan Filtre ile Temizleme

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur, gurultu_ekle, snr_hesapla


def gauss_filtre_1d(sinyal, pencere=9, sigma=2.0):
    k = pencere // 2
    x = np.arange(-k, k + 1, dtype=np.float64)
    cekirdek = np.exp(-(x ** 2) / (2.0 * sigma ** 2))
    cekirdek /= np.sum(cekirdek)
    pad = np.pad(sinyal, k, mode="reflect")
    cikti = np.zeros_like(sinyal, dtype=np.float64)
    for i in range(len(sinyal)):
        cikti[i] = float(np.dot(pad[i : i + pencere], cekirdek))
    return cikti


def medyan_filtre_1d(sinyal, pencere=9):
    k = pencere // 2
    pad = np.pad(sinyal, k, mode="reflect")
    cikti = np.zeros_like(sinyal, dtype=np.float64)
    for i in range(len(sinyal)):
        cikti[i] = float(np.median(pad[i : i + pencere]))
    return cikti


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n, fs, A, f = 512, 512.0, 1.0, 5.0
    t, temiz = sinus_vektoru_olustur(n, fs, genlik=A, frekans=f)

    g_gauss = gurultu_ekle(temiz, A, 0.35, tur="gauss", seed=42)
    g_imp = gurultu_ekle(temiz, A, 0.30, tur="impulse", seed=42)

    g_gauss_gf = gauss_filtre_1d(g_gauss, pencere=11, sigma=2.5)
    g_gauss_mf = medyan_filtre_1d(g_gauss, pencere=11)

    g_imp_gf = gauss_filtre_1d(g_imp, pencere=11, sigma=2.5)
    g_imp_mf = medyan_filtre_1d(g_imp, pencere=11)

    print("=" * 72)
    print("  Görev FFT.3: 1B Gürültülü Sinyali Gauss ve Medyan Filtre ile Temizleme")
    print("=" * 72)
    print(f"  [Gauss Gürültü] Ham: {snr_hesapla(temiz, g_gauss):5.2f} dB -> Gauss: {snr_hesapla(temiz, g_gauss_gf):5.2f} dB | Medyan: {snr_hesapla(temiz, g_gauss_mf):5.2f} dB")
    print(f"  [İmpuls Gürültü] Ham: {snr_hesapla(temiz, g_imp):5.2f} dB -> Gauss: {snr_hesapla(temiz, g_imp_gf):5.2f} dB | Medyan: {snr_hesapla(temiz, g_imp_mf):5.2f} dB")

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle("Hafta FFT - Görev 3: Gauss ve Medyan Filtre Performans Karşılaştırması", fontsize=13, fontweight="bold")

    axes[0, 0].plot(t, g_gauss, color="#a0aec0", alpha=0.65, label=f"Ham ({snr_hesapla(temiz, g_gauss):.1f} dB)")
    axes[0, 0].plot(t, g_gauss_gf, color="#2f855a", linewidth=1.8, label=f"Gauss ({snr_hesapla(temiz, g_gauss_gf):.1f} dB)")
    axes[0, 0].plot(t, temiz, "--", color="black", linewidth=1.1, label="Temiz")
    axes[0, 0].set_title("Gauss Gürültüsü → Gauss Filtre (En İyi)", fontweight="bold")
    axes[0, 0].legend(fontsize=8.5); axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(t, g_gauss, color="#a0aec0", alpha=0.65, label=f"Ham ({snr_hesapla(temiz, g_gauss):.1f} dB)")
    axes[0, 1].plot(t, g_gauss_mf, color="#805ad5", linewidth=1.8, label=f"Medyan ({snr_hesapla(temiz, g_gauss_mf):.1f} dB)")
    axes[0, 1].plot(t, temiz, "--", color="black", linewidth=1.1, label="Temiz")
    axes[0, 1].set_title("Gauss Gürültüsü → Medyan Filtre", fontweight="bold")
    axes[0, 1].legend(fontsize=8.5); axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(t, g_imp, color="#a0aec0", alpha=0.65, label=f"Ham ({snr_hesapla(temiz, g_imp):.1f} dB)")
    axes[1, 0].plot(t, g_imp_gf, color="#dd6b20", linewidth=1.8, label=f"Gauss ({snr_hesapla(temiz, g_imp_gf):.1f} dB)")
    axes[1, 0].plot(t, temiz, "--", color="black", linewidth=1.1, label="Temiz")
    axes[1, 0].set_title("İmpuls Gürültü → Gauss Filtre (Sıçramayı Yayıyor)", fontweight="bold")
    axes[1, 0].legend(fontsize=8.5); axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(t, g_imp, color="#a0aec0", alpha=0.65, label=f"Ham ({snr_hesapla(temiz, g_imp):.1f} dB)")
    axes[1, 1].plot(t, g_imp_mf, color="#2b6cb0", linewidth=1.8, label=f"Medyan ({snr_hesapla(temiz, g_imp_mf):.1f} dB)")
    axes[1, 1].plot(t, temiz, "--", color="black", linewidth=1.1, label="Temiz")
    axes[1, 1].set_title("İmpuls Gürültü → Medyan Filtre (En İyi)", fontweight="bold")
    axes[1, 1].legend(fontsize=8.5); axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "gauss_medyan_karsilastirma.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "filtre_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.3 — Gauss ve Medyan 1B Filtre Karşılaştırma Raporu\n")
        fp.write(f"Gauss Gürültü | Ham={snr_hesapla(temiz, g_gauss):.2f} dB | Gauss={snr_hesapla(temiz, g_gauss_gf):.2f} dB | Medyan={snr_hesapla(temiz, g_gauss_mf):.2f} dB\n")
        fp.write(f"İmpuls Gürültü | Ham={snr_hesapla(temiz, g_imp):.2f} dB | Gauss={snr_hesapla(temiz, g_imp_gf):.2f} dB | Medyan={snr_hesapla(temiz, g_imp_mf):.2f} dB\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
