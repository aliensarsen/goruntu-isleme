"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.2
Genliğe ve Orana Göre 1B Vektöre Gürültü Ekleme

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur, gurultu_ekle, snr_hesapla


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n, fs, A, f = 512, 512.0, 2.0, 5.0
    t, temiz = sinus_vektoru_olustur(n, fs, genlik=A, frekans=f)

    oranlar = [0.1, 0.3, 0.6]
    sinyaller = [(o, gurultu_ekle(temiz, A, o, tur="gauss", seed=42 + i)) for i, o in enumerate(oranlar)]
    s_impulse = gurultu_ekle(temiz, A, 0.3, tur="impulse", seed=99)

    print("=" * 72)
    print("  Görev FFT.2: Genliğe ve Orana Göre Gürültü Ekleme")
    print("=" * 72)
    for o, s in sinyaller:
        rmse = float(np.sqrt(np.mean((temiz - s) ** 2)))
        print(f"  Gauss Oran={o:.1f} (sigma={A*o:.2f}) | SNR: {snr_hesapla(temiz, s):6.2f} dB | RMSE: {rmse:.4f}")
    print(f"  İmpuls (Tuz-Biber) Oran=0.3       | SNR: {snr_hesapla(temiz, s_impulse):6.2f} dB")

    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5))
    fig.suptitle("Hafta FFT - Görev 2: Genliğe (A=2.0) ve Orana Göre Gürültü Ekleme", fontsize=13, fontweight="bold")

    for ax, (o, s) in zip([axes[0, 0], axes[0, 1], axes[1, 0]], sinyaller):
        ax.plot(t, s, color="#dd6b20", alpha=0.85, linewidth=1.1, label=f"Gürültülü (oran={o})")
        ax.plot(t, temiz, color="#2b6cb0", linewidth=1.6, label="Temiz Sinüs")
        ax.set_title(f"Gauss Gürültüsü — Oran = {o:.1f} | SNR = {snr_hesapla(temiz, s):.2f} dB", fontweight="bold")
        ax.legend(fontsize=8.5)
        ax.grid(alpha=0.3)

    axes[1, 1].plot(t, s_impulse, color="#c53030", alpha=0.85, linewidth=1.1, label="İmpuls Gürültülü")
    axes[1, 1].plot(t, temiz, color="#2b6cb0", linewidth=1.6, label="Temiz Sinüs")
    axes[1, 1].set_title(f"İmpuls (Ani Sıçrama) Gürültüsü | SNR = {snr_hesapla(temiz, s_impulse):.2f} dB", fontweight="bold")
    axes[1, 1].legend(fontsize=8.5)
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "gurultu_ekleme_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "gurultu_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.2 — Genlik ve Orana Göre Gürültü Ekleme Raporu\n")
        for o, s in sinyaller:
            fp.write(f"Gauss oran={o:.1f} (sigma={A*o:.2f}): SNR={snr_hesapla(temiz, s):.2f} dB\n")
        fp.write(f"Impulse oran=0.3: SNR={snr_hesapla(temiz, s_impulse):.2f} dB\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
