"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.8
Görüntüye Gauss ve Tuz-Biber Gürültüsü Ekleyip 2B Harmonik Matris Karşılaştırması

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import cv2
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import fft_2d, fftshift_2d


def yuksek_frekans_enerji_orani(F_merkez, yaricap_esik=32):
    h, w = F_merkez.shape
    cy, cx = h // 2, w // 2
    Y, X = np.ogrid[:h, :w]
    R = np.hypot(X - cx, Y - cy)
    enerji = np.abs(F_merkez) ** 2
    # DC hariç toplam enerji
    enerji_dc_haric = enerji.copy()
    enerji_dc_haric[cy, cx] = 0.0
    yf = float(np.sum(enerji_dc_haric[R > yaricap_esik]))
    toplam = float(np.sum(enerji_dc_haric)) + 1e-12
    return (yf / toplam) * 100.0


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dir = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    img = cv2.imread(os.path.join(mevcut, "..", "girdi", "kamera_256.png"), cv2.IMREAD_GRAYSCALE)
    rng = np.random.default_rng(42)

    # Gauss gürültüsü (sigma = 25)
    img_gauss = np.clip(img.astype(np.float64) + rng.normal(0.0, 25.0, img.shape), 0, 255).astype(np.uint8)

    # Tuz-Biber gürültüsü (%6 piksel)
    img_sp = img.copy()
    u = rng.random(img.shape)
    img_sp[u < 0.03] = 0
    img_sp[u > 0.97] = 255

    F_temiz = fftshift_2d(fft_2d(img))
    F_gauss = fftshift_2d(fft_2d(img_gauss))
    F_sp = fftshift_2d(fft_2d(img_sp))

    yf_temiz = yuksek_frekans_enerji_orani(F_temiz)
    yf_gauss = yuksek_frekans_enerji_orani(F_gauss)
    yf_sp = yuksek_frekans_enerji_orani(F_sp)

    print("=" * 72)
    print("  Görev FFT.8: Gauss ve Tuz-Biber Gürültülerinin 2B Harmonik Matris Etkisi")
    print("=" * 72)
    print(f"  Yüksek Frekans (R > 32) Enerji Oranı | Temiz: %{yf_temiz:5.2f} | Gauss: %{yf_gauss:5.2f} | Tuz-Biber: %{yf_sp:5.2f}")

    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    fig.suptitle("Hafta FFT - Görev 8: Gauss ve Tuz-Biber Gürültüsü — 2B Harmonik Matris Kıyaslaması", fontsize=13, fontweight="bold")

    veriler = [
        (img, F_temiz, f"Temiz Görüntü", f"Temiz Spektrum\nYüksek Frekans Enerjisi: %{yf_temiz:.2f}"),
        (img_gauss, F_gauss, "Gauss Gürültülü (σ=25)", f"Gauss Spektrumu\nYüksek Frekans Enerjisi: %{yf_gauss:.2f}"),
        (img_sp, F_sp, "Tuz-Biber Gürültülü (%6)", f"Tuz-Biber Spektrumu\nYüksek Frekans Enerjisi: %{yf_sp:.2f}"),
    ]

    for col, (g, F_m, t1, t2) in enumerate(veriler):
        axes[0, col].imshow(g, cmap="gray")
        axes[0, col].set_title(t1, fontweight="bold"); axes[0, col].axis("off")
        axes[1, col].imshow(np.log1p(np.abs(F_m)), cmap="inferno")
        axes[1, col].set_title(t2, fontweight="bold"); axes[1, col].axis("off")

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "gurultu_harmonik_karsilastirma.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "resim_gurultu_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.8 — Görüntü Gürültüleri ve 2B Harmonik Matris Raporu\n")
        fp.write(f"Yüksek Frekans (R > 32) Enerji Oranı:\n")
        fp.write(f"  Temiz     : %{yf_temiz:.2f}\n")
        fp.write(f"  Gauss     : %{yf_gauss:.2f}\n")
        fp.write(f"  Tuz-Biber : %{yf_sp:.2f}\n")
        fp.write("Yorum: Her iki gürültü türü de uzamsal alanda piksel-piksel ani değişimler yarattığı için\n")
        fp.write("frekans uzayında dış bölgedeki (yüksek frekans) enerji tabanını belirgin biçimde yükseltir.\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
