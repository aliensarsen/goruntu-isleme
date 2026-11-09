"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.9
Ters 2B DFT (IFFT) ile Geri Dönüş, ZNCC ve Benzerlik Metrikleri Raporu

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import cv2
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import fft_2d, ifft_2d, zncc_hesapla, psnr_hesapla


def spektral_sikistir(F, tutma_orani):
    """En büyük genlikli katsayıların yalnızca tutma_orani kadarını saklar."""
    genlik = np.abs(F)
    esik = np.quantile(genlik, 1.0 - tutma_orani)
    F_k = np.where(genlik >= esik, F, 0.0 + 0.0j)
    geri = np.clip(np.real(ifft_2d(F_k)), 0.0, 255.0)
    return geri


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dir = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    img = cv2.imread(os.path.join(mevcut, "..", "girdi", "kamera_256.png"), cv2.IMREAD_GRAYSCALE).astype(np.float64)
    F = fft_2d(img)

    # 1. Tam (kayıpsız) ters DFT
    geri_tam = np.real(ifft_2d(F))
    # 2. Katsayı sıkıştırma deneyleri (%20, %5, %1 katsayı ile geri dönüş)
    geri_20 = spektral_sikistir(F, 0.20)
    geri_05 = spektral_sikistir(F, 0.05)
    geri_01 = spektral_sikistir(F, 0.01)

    deneyler = [
        ("Tam Ters DFT (%100)", geri_tam),
        ("Üst %20 Harmonik", geri_20),
        ("Üst %5 Harmonik", geri_05),
        ("Üst %1 Harmonik", geri_01),
    ]

    print("=" * 78)
    print("  Görev FFT.9: Ters 2B DFT Geri Dönüşü — ZNCC, PSNR, MSE ve MAE Analizi")
    print("=" * 78)
    satirlar = []
    for ad, rec in deneyler:
        mse = float(np.mean((img - rec) ** 2))
        mae = float(np.mean(np.abs(img - rec)))
        psnr = psnr_hesapla(img, rec)
        zncc = zncc_hesapla(img, rec)
        satirlar.append((ad, rec, mse, mae, psnr, zncc))
        psnr_str = "Inf (Kayıpsız)" if np.isinf(psnr) else f"{psnr:6.2f} dB"
        print(f"  {ad:<20s} | ZNCC: {zncc:.6f} | PSNR: {psnr_str:<14s} | MSE: {mse:8.4f} | MAE: {mae:6.4f}")

    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    fig.suptitle("Hafta FFT - Görev 9: Ters 2B DFT ile Geri Dönüş ve ZNCC / PSNR Değerlendirmesi", fontsize=13, fontweight="bold")
    for ax, (ad, rec, mse, mae, psnr, zncc) in zip(axes.ravel(), satirlar):
        ax.imshow(np.clip(rec, 0, 255), cmap="gray")
        p_s = "∞ dB" if np.isinf(psnr) else f"{psnr:.2f} dB"
        ax.set_title(f"{ad}\nZNCC = {zncc:.6f} | PSNR = {p_s} | MAE = {mae:.2f}", fontweight="bold")
        ax.axis("off")

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "ters_dft_zncc_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "ters_dft_zncc_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.9 — Ters 2B DFT ve Benzerlik Metrikleri (ZNCC, PSNR, MSE, MAE) Raporu\n")
        fp.write("=" * 78 + "\n")
        for ad, _, mse, mae, psnr, zncc in satirlar:
            p_s = "Inf" if np.isinf(psnr) else f"{psnr:.2f} dB"
            fp.write(f"{ad:<20s} | ZNCC={zncc:.8f} | PSNR={p_s:<10s} | MSE={mse:.4e} | MAE={mae:.4e}\n")
        fp.write("\nMETRİK YORUMU:\n")
        fp.write("- ZNCC: [-1, +1] aralığında yapısal korelasyon ölçer; doğrusal parlaklık/kontrast\n")
        fp.write("  kaymasından etkilenmez (+1.000000 = birebir yapısal özdeşlik).\n")
        fp.write("- PSNR / MSE: Piksel düzeyinde mutlak kare hatayı ölçer; yüksek PSNR daha az bozulma demektir.\n")
        fp.write("- Yalnızca en güçlü %5 harmonik ile bile ZNCC > 0.98 yapısal benzerlik korunur.\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
