"""
Görüntü İşleme Dersi - Hafta FFT / Görev FFT.4
1B DFT ve Sıfırdan Cooley-Tukey Radix-2 FFT ile Harmonik Vektörü Çıkarma

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import os
import sys
import time
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fft_araclari import sinus_vektoru_olustur, gurultu_ekle, dft_1d, fft_1d, ifft_1d


def harmonik_vektoru(x):
    """2'nin kuvveti uzunluktaki sinyalin kendi Cooley-Tukey FFT harmonik vektörünü döndürür."""
    return fft_1d(x)


def main():
    cikti_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti")
    os.makedirs(cikti_dir, exist_ok=True)

    n, fs, A, f = 512, 512.0, 1.0, 5.0
    t, temiz = sinus_vektoru_olustur(n, fs, genlik=A, frekans=f)
    gurultulu = gurultu_ekle(temiz, A, 0.3, tur="gauss", seed=42)

    # Doğrulama ve süre kıyaslaması: dft_1d vs fft_1d vs np.fft.fft
    t0 = time.perf_counter(); X_dft = dft_1d(temiz); t_dft = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter(); X_fft = harmonik_vektoru(temiz); t_fft = (time.perf_counter() - t0) * 1000.0
    X_np = np.fft.fft(temiz)
    x_geri = np.real(ifft_1d(X_fft))

    fark_dft_fft = float(np.max(np.abs(X_dft - X_fft)))
    fark_fft_np = float(np.max(np.abs(X_fft - X_np)))
    fark_ifft = float(np.max(np.abs(x_geri - temiz)))

    X_gurultulu = harmonik_vektoru(gurultulu)
    frekanslar = np.arange(n // 2) * (fs / n)
    genlik_temiz = np.abs(X_fft[: n // 2]) * (2.0 / n)
    genlik_gurultulu = np.abs(X_gurultulu[: n // 2]) * (2.0 / n)

    tepe_t = int(np.argmax(genlik_temiz))
    tepe_g = int(np.argmax(genlik_gurultulu))
    taban_g = np.delete(genlik_gurultulu, tepe_g)

    print("=" * 72)
    print("  Görev FFT.4: 1B DFT ve Sıfırdan Cooley-Tukey Radix-2 FFT")
    print("=" * 72)
    print(f"  Süre Kıyaslaması (N={n}) | dft_1d: {t_dft:.2f} ms | fft_1d: {t_fft:.2f} ms ({t_dft/max(t_fft,1e-4):.1f}x hızlı)")
    print(f"  Doğrulama Farkları       | |DFT-FFT|={fark_dft_fft:.2e} | |FFT-np|={fark_fft_np:.2e} | |IFFT-x|={fark_ifft:.2e}")
    print(f"  Temiz Tepe               | f={frekanslar[tepe_t]:.0f} Hz, A={genlik_temiz[tepe_t]:.4f}")
    print(f"  Gürültülü Tepe           | f={frekanslar[tepe_g]:.0f} Hz, A={genlik_gurultulu[tepe_g]:.4f} (Taban ort={taban_g.mean():.4f}, maks={taban_g.max():.4f})")

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle("Hafta FFT - Görev 4: 1B DFT / Kendi Cooley-Tukey FFT ve Harmonik Vektörü", fontsize=13, fontweight="bold")

    axes[0, 0].plot(t, temiz, color="#2b6cb0")
    axes[0, 0].set_title("Temiz Sinüs Sinyali (f=5 Hz, A=1.0)", fontweight="bold")
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].stem(frekanslar[:40], genlik_temiz[:40], basefmt=" ")
    axes[0, 1].set_title(f"Temiz Harmonik Spektrumu (Tepe: {frekanslar[tepe_t]:.0f} Hz, A={genlik_temiz[tepe_t]:.4f})", fontweight="bold")
    axes[0, 1].set_xlabel("Frekans (Hz)"); axes[0, 1].set_ylabel("Genlik"); axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(t, gurultulu, color="#dd6b20")
    axes[1, 0].set_title("Gürültülü Sinüs (Gauss Oran = 0.3)", fontweight="bold")
    axes[1, 0].set_xlabel("Zaman (sn)"); axes[1, 0].grid(alpha=0.3)

    axes[1, 1].stem(frekanslar[:40], genlik_gurultulu[:40], linefmt="#c53030", markerfmt="ro", basefmt=" ")
    axes[1, 1].set_title(f"Gürültülü Harmonik Spektrumu (Tepe={genlik_gurultulu[tepe_g]:.3f}, Taban Maks={taban_g.max():.3f})", fontweight="bold")
    axes[1, 1].set_xlabel("Frekans (Hz)"); axes[1, 1].set_ylabel("Genlik"); axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    yol = os.path.join(cikti_dir, "harmonik_vektor_paneli.png")
    plt.savefig(yol, dpi=115)
    plt.close()

    with open(os.path.join(cikti_dir, "dft_fft_raporu.txt"), "w", encoding="utf-8") as fp:
        fp.write("FFT.4 — DFT ve Sıfırdan Cooley-Tukey Radix-2 FFT Raporu\n")
        fp.write(f"N={n}, fs={fs} Hz | dft_1d={t_dft:.2f} ms, fft_1d={t_fft:.2f} ms\n")
        fp.write(f"max|dft - fft| = {fark_dft_fft:.2e}\n")
        fp.write(f"max|fft - np.fft.fft| = {fark_fft_np:.2e}\n")
        fp.write(f"max|ifft(fft(x)) - x| = {fark_ifft:.2e}\n")
        fp.write(f"Temiz tepe: {frekanslar[tepe_t]:.0f} Hz (A={genlik_temiz[tepe_t]:.4f})\n")
        fp.write(f"Gürültülü tepe: {frekanslar[tepe_g]:.0f} Hz (A={genlik_gurultulu[tepe_g]:.4f}), taban ort={taban_g.mean():.4f}, maks={taban_g.max():.4f}\n")
    print(f"[BAŞARILI] Kaydedildi: {yol}")


if __name__ == "__main__":
    main()
