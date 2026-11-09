"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.1
Faz, Genlik ve Frekans/Periyot Parametreleri ile 1B Sinüs Vektörü Oluşturma

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n = 512
    fs = 512.0

    t, s_temel = sinus_vektoru_olustur(n, fs, genlik=1.0, frekans=5.0, faz_rad=0.0)
    _, s_genlik = sinus_vektoru_olustur(n, fs, genlik=2.5, frekans=5.0, faz_rad=0.0)
    _, s_periyot = sinus_vektoru_olustur(n, fs, genlik=1.0, periyot=0.1, faz_rad=0.0)  # f = 10 Hz
    _, s_faz = sinus_vektoru_olustur(n, fs, genlik=1.0, frekans=5.0, faz_rad=np.pi / 2.0)

    print("=" * 72)
    print("  Görev FFT.1: Faz, Genlik, Frekans/Periyot ile Sinüs Vektörü")
    print("=" * 72)
    print(f"  Temel (A=1.0, f=5 Hz, phi=0)     | min={s_temel.min():.3f}, maks={s_temel.max():.3f}, x[0]={s_temel[0]:.3f}")
    print(f"  Genlik (A=2.5, f=5 Hz, phi=0)    | min={s_genlik.min():.3f}, maks={s_genlik.max():.3f}")
    print(f"  Periyot (T=0.1s -> f=10 Hz)      | min={s_periyot.min():.3f}, maks={s_periyot.max():.3f}")
    print(f"  Faz (A=1.0, f=5 Hz, phi=pi/2)    | x[0]={s_faz[0]:.3f} (kosinüs başlangıcı)")

    fig, axes = plt.subplots(2, 2, figsize=(13, 7.5))
    fig.suptitle("Hafta FFT - Görev 1: Sinüs Vektörü (Genlik, Frekans/Periyot ve Faz Etkisi)", fontsize=13, fontweight="bold")

    axes[0, 0].plot(t, s_temel, color="#2b6cb0", linewidth=1.8)
    axes[0, 0].set_title("Temel Sinüs: A = 1.0, f = 5 Hz, φ = 0", fontweight="bold")
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(t, s_temel, "--", color="gray", alpha=0.7, label="A = 1.0")
    axes[0, 1].plot(t, s_genlik, color="#c53030", linewidth=1.8, label="A = 2.5")
    axes[0, 1].set_title("Genlik Değişimi: A = 2.5", fontweight="bold")
    axes[0, 1].legend()
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(t, s_temel, "--", color="gray", alpha=0.7, label="f = 5 Hz (T=0.2s)")
    axes[1, 0].plot(t, s_periyot, color="#2f855a", linewidth=1.8, label="T = 0.1s (f=10 Hz)")
    axes[1, 0].set_title("Periyot / Frekans Değişimi: T = 0.1 s (f = 10 Hz)", fontweight="bold")
    axes[1, 0].set_xlabel("Zaman (sn)")
    axes[1, 0].legend()
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(t, s_temel, "--", color="gray", alpha=0.7, label="φ = 0")
    axes[1, 1].plot(t, s_faz, color="#805ad5", linewidth=1.8, label="φ = π/2")
    axes[1, 1].set_title("Faz Kayması: φ = π/2 rad (90°)", fontweight="bold")
    axes[1, 1].set_xlabel("Zaman (sn)")
    axes[1, 1].legend()
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "sinus_vektor_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "sinus_raporu.txt"), "w", encoding="utf-8") as f:
        f.write("FFT.1 — Sinüs Vektörü Parametre Doğrulama Raporu\n")
        f.write(f"N = {n}, fs = {fs} Hz\n")
        f.write(f"Temel (A=1.0, f=5Hz, phi=0): min={s_temel.min():.4f}, max={s_temel.max():.4f}, x[0]={s_temel[0]:.4f}\n")
        f.write(f"Genlik (A=2.5): min={s_genlik.min():.4f}, max={s_genlik.max():.4f}\n")
        f.write(f"Periyot (T=0.1s -> f=10Hz): min={s_periyot.min():.4f}, max={s_periyot.max():.4f}\n")
        f.write(f"Faz (phi=pi/2): x[0]={s_faz[0]:.4f}\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
