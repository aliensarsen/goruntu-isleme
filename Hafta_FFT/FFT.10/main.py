"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.10
2B Frekans Düzlemi Filtreleri: Alçak Geçiren, Yüksek Geçiren, Bant Geçiren ve Bant Durduran

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import cv2
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import fft_2d, ifft_2d, fftshift_2d, ifftshift_2d, psnr_hesapla


def frekans_filtresi_uygula(img, maske):
    F_m = fftshift_2d(fft_2d(img))
    F_filtreli = F_m * maske
    geri = np.real(ifft_2d(ifftshift_2d(F_filtreli)))
    return geri, F_filtreli


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dir = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    img = cv2.imread(os.path.join(mevcut, "..", "girdi", "kamera_256.png"), cv2.IMREAD_GRAYSCALE).astype(np.float64)
    h, w = img.shape
    cy, cx = h // 2, w // 2
    Y, X = np.ogrid[:h, :w]
    D = np.hypot(X - cx, Y - cy)

    # 1. Gauss Alçak Geçiren Filtre (LPF, D0 = 28)
    D0_lp = 28.0
    H_lpf = np.exp(-(D ** 2) / (2.0 * D0_lp ** 2))

    # 2. Gauss Yüksek Geçiren Filtre (HPF, D0 = 22)
    D0_hp = 22.0
    H_hpf = 1.0 - np.exp(-(D ** 2) / (2.0 * D0_hp ** 2))

    # 3. Gauss Bant Geçiren Filtre (BPF, merkez D0 = 32, bant genişliği W = 22)
    D0_bp, W_bp = 32.0, 22.0
    H_bpf = np.exp(-(((D - D0_bp) ** 2) / (2.0 * (W_bp / 2.0) ** 2)))

    # 4. Bant Durduran Filtre (BRF): Periyodik sinüzoidal şerit gürültüsü (f=36 px) ekle ve sil!
    x_grid = np.arange(w)[None, :]
    periyodik_gurultu = 30.0 * np.sin(2.0 * np.pi * 36.0 * x_grid / w)
    img_seritli = np.clip(img + periyodik_gurultu, 0.0, 255.0)
    D0_br, W_br = 36.0, 10.0
    H_brf = 1.0 - np.exp(-(((D - D0_br) ** 2) / (2.0 * (W_br / 2.0) ** 2)))

    out_lpf, _ = frekans_filtresi_uygula(img, H_lpf)
    out_hpf, _ = frekans_filtresi_uygula(img, H_hpf)
    out_bpf, _ = frekans_filtresi_uygula(img, H_bpf)
    out_brf, _ = frekans_filtresi_uygula(img_seritli, H_brf)

    psnr_serit_ham = psnr_hesapla(img, img_seritli)
    psnr_serit_brf = psnr_hesapla(img, np.clip(out_brf, 0, 255))

    print("=" * 76)
    print("  Görev FFT.10: 2B Frekans Filtreleri (LPF, HPF, BPF, BRF)")
    print("=" * 76)
    print(f"  Alçak Geçiren (LPF, D0={D0_lp:.0f})   -> Yumuşatma | PSNR: {psnr_hesapla(img, np.clip(out_lpf,0,255)):.2f} dB")
    print(f"  Yüksek Geçiren (HPF, D0={D0_hp:.0f})  -> Kenar/Detay Vurgulama")
    print(f"  Bant Geçiren (BPF, D0={D0_bp:.0f})    -> Orta Frekans Doku İzolasyonu")
    print(f"  Bant Durduran (BRF, D0={D0_br:.0f})   -> Periyodik Şerit Temizleme: {psnr_serit_ham:.2f} dB -> {psnr_serit_brf:.2f} dB (+{psnr_serit_brf - psnr_serit_ham:.2f} dB)")

    fig, axes = plt.subplots(2, 4, figsize=(17, 8.2))
    fig.suptitle("Hafta FFT - Görev 10: 2B Frekans Düzlemi Filtreleri (LPF, HPF, BPF, BRF)", fontsize=14, fontweight="bold")

    paneller = [
        (H_lpf, np.clip(out_lpf, 0, 255), f"LPF Maskesi (D0={D0_lp:.0f})", "Alçak Geçiren (Yumuşatma)"),
        (H_hpf, np.abs(out_hpf), f"HPF Maskesi (D0={D0_hp:.0f})", "Yüksek Geçiren (Kenarlar)"),
        (H_bpf, np.abs(out_bpf), f"BPF Maskesi (D0={D0_bp:.0f}, W={W_bp:.0f})", "Bant Geçiren (Orta Doku)"),
        (H_brf, np.clip(out_brf, 0, 255), f"BRF Maskesi (D0={D0_br:.0f})", f"Bant Durduran (+{psnr_serit_brf-psnr_serit_ham:.1f} dB)"),
    ]

    for col, (mask, res, t_m, t_r) in enumerate(paneller):
        axes[0, col].imshow(mask, cmap="gray", vmin=0, vmax=1)
        axes[0, col].set_title(t_m, fontsize=10, fontweight="bold"); axes[0, col].axis("off")
        axes[1, col].imshow(res, cmap="gray")
        axes[1, col].set_title(t_r, fontsize=10, fontweight="bold"); axes[1, col].axis("off")

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "frekans_filtreleri_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "2b_filtreler_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.10 — 2B Frekans Düzlemi Filtreleri Raporu\n")
        fp.write(f"LPF (D0={D0_lp:.0f}): PSNR={psnr_hesapla(img, np.clip(out_lpf,0,255)):.2f} dB\n")
        fp.write(f"BRF Periyodik Gürültü Temizleme: {psnr_serit_ham:.2f} dB -> {psnr_serit_brf:.2f} dB (+{psnr_serit_brf-psnr_serit_ham:.2f} dB)\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
