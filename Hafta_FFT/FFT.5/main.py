"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.5
50 Hz (A=12) ve 30 Hz (A=5) Sinyallerinin Toplamının DFT/FFT Analizi

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur, fft_1d


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n, fs = 512, 512.0
    t, s1 = sinus_vektoru_olustur(n, fs, genlik=12.0, frekans=50.0)
    _, s2 = sinus_vektoru_olustur(n, fs, genlik=5.0, frekans=30.0)
    toplam = s1 + s2

    X_toplam = fft_1d(toplam)
    X_s1 = fft_1d(s1)
    X_s2 = fft_1d(s2)
    dogrusallik_farki = float(np.max(np.abs(X_toplam - (X_s1 + X_s2))))

    frekanslar = np.arange(n // 2) * (fs / n)
    genlik = np.abs(X_toplam[: n // 2]) * (2.0 / n)

    print("=" * 72)
    print("  Görev FFT.5: 50 Hz (A=12) + 30 Hz (A=5) Toplam Sinyal DFT Analizi")
    print("=" * 72)
    print(f"  30 Hz Ölçülen Genlik     : {genlik[30]:.6f} (Beklenen: 5.000000)")
    print(f"  50 Hz Ölçülen Genlik     : {genlik[50]:.6f} (Beklenen: 12.000000)")
    print(f"  Doğrusallık Farkı |F(s1+s2) - (F(s1)+F(s2))|: {dogrusallik_farki:.2e}")

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle("Hafta FFT - Görev 5: 50 Hz (A=12) + 30 Hz (A=5) Toplam Sinyalin DFT Analizi", fontsize=13, fontweight="bold")

    axes[0, 0].plot(t[:128], s1[:128], color="#c53030", label="50 Hz, A=12")
    axes[0, 0].plot(t[:128], s2[:128], color="#2b6cb0", label="30 Hz, A=5")
    axes[0, 0].set_title("Bileşen Sinyaller (İlk 0.25 sn)", fontweight="bold")
    axes[0, 0].legend(); axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(t[:128], toplam[:128], color="#2f855a", linewidth=1.6)
    axes[0, 1].set_title("Toplam Sinyal: x(t) = 12·sin(2π·50t) + 5·sin(2π·30t)", fontweight="bold")
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].stem(frekanslar[:100], genlik[:100], basefmt=" ")
    axes[1, 0].annotate(f"30 Hz\nA={genlik[30]:.2f}", xy=(30, genlik[30]), xytext=(14, 7.5),
                        arrowprops=dict(arrowstyle="->", color="#2b6cb0"), fontweight="bold", color="#2b6cb0")
    axes[1, 0].annotate(f"50 Hz\nA={genlik[50]:.2f}", xy=(50, genlik[50]), xytext=(62, 10.5),
                        arrowprops=dict(arrowstyle="->", color="#c53030"), fontweight="bold", color="#c53030")
    axes[1, 0].set_title("Genlik Spektrumu (0–100 Hz)", fontweight="bold")
    axes[1, 0].set_xlabel("Frekans (Hz)"); axes[1, 0].set_ylabel("Genlik"); axes[1, 0].grid(alpha=0.3)

    axes[1, 1].bar(["30 Hz (Beklenen: 5)", "50 Hz (Beklenen: 12)"], [genlik[30], genlik[50]], color=["#2b6cb0", "#c53030"], width=0.45)
    axes[1, 1].set_title(f"Harmonik Genlik Doğrulaması (Doğrusallık Farkı: {dogrusallik_farki:.1e})", fontweight="bold")
    axes[1, 1].set_ylabel("Ölçülen Genlik"); axes[1, 1].grid(axis="y", alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "iki_sinyal_dft_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "iki_sinyal_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.5 — İki Sinyal Toplamının DFT Analizi Raporu\n")
        fp.write(f"30 Hz ölçülen genlik: {genlik[30]:.6f} (beklenen 5.0)\n")
        fp.write(f"50 Hz ölçülen genlik: {genlik[50]:.6f} (beklenen 12.0)\n")
        fp.write(f"Doğrusallık farkı: {dogrusallik_farki:.2e}\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
