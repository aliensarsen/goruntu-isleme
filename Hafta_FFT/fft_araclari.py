"""
Görüntü İşleme Dersi - Hafta FFT: Sıfırdan Fourier Dönüşümü (DFT / Cooley-Tukey FFT) Çekirdek Modülü
NumPy yalnızca dizi depolama/temel cebir ve doğrulama karşılaştırması için kullanılır;
tüm DFT, Cooley-Tukey radix-2 FFT, IFFT, 2B FFT/IFFT ve fftshift işlemleri sıfırdan yazılmıştır.

Yazar: aliensarsen
Tarih: 9 Kasım 2026
"""

import numpy as np


def sinus_vektoru_olustur(n, fs, genlik=1.0, frekans=None, periyot=None, faz_rad=0.0):
    """
    Faz, genlik ve frekans (veya periyot) parametrelerine göre 1B sinüs vektörü üretir:
        x[k] = A * sin(2 * pi * f * (k / fs) + faz_rad)
    """
    if frekans is None and periyot is None:
        raise ValueError("frekans veya periyot parametrelerinden biri verilmelidir.")
    if frekans is None:
        frekans = 1.0 / float(periyot)
    t = np.arange(n, dtype=np.float64) / float(fs)
    x = float(genlik) * np.sin(2.0 * np.pi * float(frekans) * t + float(faz_rad))
    return t, x


def gurultu_ekle(sinyal, genlik, gurultu_orani, tur="gauss", seed=42):
    """
    Sinyalin genliği ve verilen gürültü oranına (ör. 0.3) göre kontrollü gürültü ekler.
    tur: 'gauss', 'uniform' veya 'impulse' (tuz-biber benzeri ani sıçrama)
    """
    rng = np.random.default_rng(seed)
    s = np.asarray(sinyal, dtype=np.float64)
    olcek = float(genlik) * float(gurultu_orani)

    if tur == "gauss":
        gurultu = rng.normal(0.0, olcek, size=s.shape)
        return s + gurultu
    elif tur == "uniform":
        gurultu = rng.uniform(-olcek, olcek, size=s.shape)
        return s + gurultu
    elif tur == "impulse":
        cikti = s.copy()
        n = len(s)
        bozulacak = max(1, int(n * min(float(gurultu_orani) * 0.25, 0.35)))
        indeksler = rng.choice(n, size=bozulacak, replace=False)
        isaret = rng.choice([-1.0, 1.0], size=bozulacak)
        cikti[indeksler] += isaret * (float(genlik) * 2.5)
        return cikti
    else:
        raise ValueError(f"Bilinmeyen gürültü türü: {tur}")


def dft_1d(x):
    """
    Tanımın birebir haliyle O(N^2) 1B Ayrık Fourier Dönüşümü (DFT):
        X[k] = sum_{n=0}^{N-1} x[n] * exp(-j * 2*pi * k * n / N)
    """
    x = np.asarray(x, dtype=np.complex128)
    n = x.shape[0]
    indis_n = np.arange(n, dtype=np.float64)
    indis_k = indis_n.reshape((n, 1))
    W = np.exp(-2j * np.pi * indis_k * indis_n / n)
    return W @ x


def fft_1d(x):
    """
    Sıfırdan İteratif Cooley-Tukey Radix-2 FFT — O(N log N).
    Uzunluk N, 2'nin kuvveti olmalıdır.
    """
    x = np.asarray(x, dtype=np.complex128)
    n = x.shape[0]
    if n == 0 or (n & (n - 1)) != 0:
        raise ValueError(f"Radix-2 FFT için uzunluk 2'nin kuvveti olmalıdır (verilen: {n}).")

    # Bit-tersleme (bit-reversal) permütasyonu
    bit_sayisi = n.bit_length() - 1
    ters_indis = np.zeros(n, dtype=np.int64)
    for i in range(n):
        r = 0
        v = i
        for _ in range(bit_sayisi):
            r = (r << 1) | (v & 1)
            v >>= 1
        ters_indis[i] = r

    X = x[ters_indis].copy()

    # Kelebek (butterfly) aşamaları
    boyut = 2
    while boyut <= n:
        yarim = boyut // 2
        w_adim = np.exp(-2j * np.pi * np.arange(yarim) / boyut)
        X_blok = X.reshape((-1, boyut))
        cift = X_blok[:, :yarim].copy()
        tek = X_blok[:, yarim:] * w_adim
        X_blok[:, :yarim] = cift + tek
        X_blok[:, yarim:] = cift - tek
        boyut <<= 1

    return X


def ifft_1d(X):
    """
    Sıfırdan 1B Ters FFT (IFFT):
        ifft(X) = conj(fft(conj(X))) / N
    """
    X = np.asarray(X, dtype=np.complex128)
    n = X.shape[0]
    return np.conjugate(fft_1d(np.conjugate(X))) / float(n)


def fft_2d(img):
    """
    Ayrılabilirlik (separability) özelliğini kullanan sıfırdan 2B FFT:
    Önce her satıra, ardından her sütuna kendi fft_1d fonksiyonumuz uygulanır.
    Boyutlar (H, W) 2'nin kuvveti olmalıdır.
    """
    mat = np.asarray(img, dtype=np.complex128)
    h, w = mat.shape
    satir_fft = np.empty((h, w), dtype=np.complex128)
    for r in range(h):
        satir_fft[r, :] = fft_1d(mat[r, :])
    tam_fft = np.empty((h, w), dtype=np.complex128)
    for c in range(w):
        tam_fft[:, c] = fft_1d(satir_fft[:, c])
    return tam_fft


def ifft_2d(F):
    """Sıfırdan 2B Ters FFT (IFFT): conj(fft_2d(conj(F))) / (H * W)."""
    F = np.asarray(F, dtype=np.complex128)
    h, w = F.shape
    return np.conjugate(fft_2d(np.conjugate(F))) / float(h * w)


def fftshift_2d(F):
    """DC bileşenini (0, 0) köşeden matrisin merkezine (H//2, W//2) kaydırır."""
    h, w = F.shape
    return np.roll(np.roll(F, h // 2, axis=0), w // 2, axis=1)


def ifftshift_2d(F):
    """Merkezdeki DC bileşenini tekrar (0, 0) köşesine alır."""
    h, w = F.shape
    return np.roll(np.roll(F, -(h // 2), axis=0), -(w // 2), axis=1)


def snr_hesapla(temiz, test):
    """Sinyal-Gürültü Oranı (SNR, dB)."""
    t = np.asarray(temiz, dtype=np.float64)
    g = np.asarray(test, dtype=np.float64)
    sinyal_gucu = float(np.sum(t ** 2))
    hata_gucu = float(np.sum((t - g) ** 2))
    if hata_gucu < 1e-18:
        return float("inf")
    return 10.0 * np.log10(sinyal_gucu / hata_gucu)


def zncc_hesapla(img1, img2):
    """Sıfır-Ortalamalı Normalize Çapraz Korelasyon (ZNCC) in [-1, +1]."""
    a = np.asarray(img1, dtype=np.float64)
    b = np.asarray(img2, dtype=np.float64)
    a_zm = a - np.mean(a)
    b_zm = b - np.mean(b)
    pay = float(np.sum(a_zm * b_zm))
    payda = float(np.sqrt(np.sum(a_zm ** 2) * np.sum(b_zm ** 2)))
    if payda < 1e-15:
        return 0.0
    return pay / payda


def psnr_hesapla(img1, img2, maks_deger=255.0):
    mse = float(np.mean((np.asarray(img1, dtype=np.float64) - np.asarray(img2, dtype=np.float64)) ** 2))
    if mse < 1e-18:
        return float("inf")
    return 10.0 * np.log10((maks_deger ** 2) / mse)
