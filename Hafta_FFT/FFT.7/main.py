"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.7
2 Boyutlu DFT / Kendi 2B FFT ve Harmonik Matris (Genlik & Faz Spektrumu)

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import fft_2d, fftshift_2d


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dir = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    girdi_yol = os.path.join(mevcut, "..", "girdi", "kamera_256.png")
    img = cv2.imread(girdi_yol, cv2.IMREAD_GRAYSCALE)
    h, w = img.shape

    t0 = time.perf_counter()
    F = fft_2d(img)
    sure_ms = (time.perf_counter() - t0) * 1000.0

    F_np = np.fft.fft2(img)
    max_fark = float(np.max(np.abs(F - F_np)))

    F_merkez = fftshift_2d(F)
    log_genlik = np.log1p(np.abs(F_merkez))
    faz = np.angle(F_merkez)

    print("=" * 72)
    print("  Görev FFT.7: 2 Boyutlu DFT / Kendi 2B FFT ve Harmonik Matris")
    print("=" * 72)
    print(f"  Görüntü Boyutu: {w}x{h} | Süre: {sure_ms:.2f} ms | max|fft_2d - np.fft.fft2|: {max_fark:.2e}")
    print(f"  DC Bileşeni |F(0,0)|: {abs(F[0, 0]):,.1f} (Ortalama parlaklık × N² = {img.mean()*h*w:,.1f})")

    spektrum_u8 = cv2.normalize(log_genlik, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    cv2.imwrite(os.path.join(cikti_dir, "harmonik_matris_spektrum.png"), spektrum_u8)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    fig.suptitle("Hafta FFT - Görev 7: 2B Ayrılabilir FFT — Harmonik Matris (Genlik ve Faz)", fontsize=13, fontweight="bold")

    axes[0].imshow(img, cmap="gray")
    axes[0].set_title(f"Orijinal Görüntü ({w}×{h})", fontweight="bold"); axes[0].axis("off")

    axes[1].imshow(log_genlik, cmap="inferno")
    axes[1].set_title(f"Log Genlik Spektrumu log(1+|F(u,v)|)\nSüre: {sure_ms:.1f} ms | np fark: {max_fark:.1e}", fontweight="bold"); axes[1].axis("off")

    axes[2].imshow(faz, cmap="twilight")
    axes[2].set_title("Faz Spektrumu ∠F(u,v) [-π, +π]", fontweight="bold"); axes[2].axis("off")

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "2b_dft_harmonik_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "2b_dft_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.7 — 2 Boyutlu DFT / Harmonik Matris Raporu\n")
        fp.write(f"Boyut: {w}x{h}, Süre: {sure_ms:.2f} ms, max|fft_2d - np.fft.fft2| = {max_fark:.2e}\n")
        fp.write(f"DC bileşeni |F(0,0)| = {abs(F[0,0]):.2f}\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
