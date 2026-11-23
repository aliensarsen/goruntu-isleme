"""
Görüntü İşleme Dersi - Hafta 8 / Ödev 8.3
Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) Karşılaştırmalı Analizi

Yazar: aliensarsen
Tarih: 23 Kasım 2026
"""

import os
import sys
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt

def dosya_yollarini_bul():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    olasi_yollar = [
        os.path.join(mevcut_dizin, "..", "girdi"),
        os.path.join(mevcut_dizin, "girdi"),
        os.path.join(os.getcwd(), "Hafta_8", "girdi"),
        os.path.join(os.getcwd(), "girdi")
    ]
    for p in olasi_yollar:
        f1 = os.path.join(p, "scene1.row3.col1.ppm")
        f3 = os.path.join(p, "scene1.row3.col3.ppm")
        if os.path.exists(f1) and os.path.exists(f3):
            return f1, f3
    return None, None

def stereo_eslestirme_sad(sol_gri, sag_gri, block_size=9, max_disp=32):
    """
    SAD (Sum of Absolute Differences) Benzerlik Metriği
    C_SAD(x, y, d) = sum |I_L(x+i, y+j) - I_R(x+i-d, y+j)|
    En küçük maliyet en iyi eşleşmeyi verir.
    """
    h, w = sol_gri.shape
    sol_f = sol_gri.astype(np.float32)
    sag_f = sag_gri.astype(np.float32)
    ksize = (block_size, block_size)

    cost_volume = np.zeros((h, w, max_disp), dtype=np.float32)

    t0 = time.perf_counter()
    for d in range(max_disp):
        sag_shift = np.zeros_like(sag_f)
        if d == 0:
            sag_shift = sag_f
        else:
            sag_shift[:, d:] = sag_f[:, :-d]

        diff = np.abs(sol_f - sag_shift)
        cost_volume[:, :, d] = cv2.boxFilter(diff, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)
        cost_volume[:, :d, d] = 1e9

    best_disp = np.argmin(cost_volume, axis=2).astype(np.float32)
    t1 = time.perf_counter()
    sure_ms = (t1 - t0) * 1000.0
    return best_disp, sure_ms

def stereo_eslestirme_ssd(sol_gri, sag_gri, block_size=9, max_disp=32):
    """
    SSD (Sum of Squared Differences) Benzerlik Metriği
    C_SSD(x, y, d) = sum (I_L(x+i, y+j) - I_R(x+i-d, y+j))^2
    Büyük farkları karesel cezalandırır. En küçük maliyet en iyi eşleşmeyi verir.
    """
    h, w = sol_gri.shape
    sol_f = sol_gri.astype(np.float32)
    sag_f = sag_gri.astype(np.float32)
    ksize = (block_size, block_size)

    cost_volume = np.zeros((h, w, max_disp), dtype=np.float32)

    t0 = time.perf_counter()
    for d in range(max_disp):
        sag_shift = np.zeros_like(sag_f)
        if d == 0:
            sag_shift = sag_f
        else:
            sag_shift[:, d:] = sag_f[:, :-d]

        diff_sq = (sol_f - sag_shift) ** 2
        cost_volume[:, :, d] = cv2.boxFilter(diff_sq, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)
        cost_volume[:, :d, d] = 1e9

    best_disp = np.argmin(cost_volume, axis=2).astype(np.float32)
    t1 = time.perf_counter()
    sure_ms = (t1 - t0) * 1000.0
    return best_disp, sure_ms

def stereo_eslestirme_zncc(sol_gri, sag_gri, block_size=9, max_disp=32):
    """
    ZNCC (Zero-mean Normalized Cross-Correlation) Benzerlik Metriği
    ZNCC(x, y, d) = sum ((I_L - mu_L) * (I_R - mu_R)) / (sigma_L * sigma_R)
    [-1.0, +1.0] aralığında değer alır. En yüksek korelasyon en iyi eşleşmeyi verir.
    Işık ve kazanç (gain/bias) değişimlerine karşı tam dayanıklıdır.
    """
    h, w = sol_gri.shape
    sol_f = sol_gri.astype(np.float32)
    sag_f = sag_gri.astype(np.float32)
    ksize = (block_size, block_size)

    # Sol görüntünün yerel ortalaması ve sıfır-ortalamalı farkı
    mean_L = cv2.boxFilter(sol_f, -1, ksize, normalize=True, borderType=cv2.BORDER_REFLECT)
    diff_L = sol_f - mean_L
    var_L = cv2.boxFilter(diff_L ** 2, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)

    corr_volume = np.full((h, w, max_disp), -2.0, dtype=np.float32)

    t0 = time.perf_counter()
    for d in range(max_disp):
        sag_shift = np.zeros_like(sag_f)
        if d == 0:
            sag_shift = sag_f
        else:
            sag_shift[:, d:] = sag_f[:, :-d]

        mean_R = cv2.boxFilter(sag_shift, -1, ksize, normalize=True, borderType=cv2.BORDER_REFLECT)
        diff_R = sag_shift - mean_R
        var_R = cv2.boxFilter(diff_R ** 2, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)

        num = cv2.boxFilter(diff_L * diff_R, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)
        den = np.sqrt(var_L * var_R + 1e-5)

        zncc_d = num / den
        zncc_d[:, :d] = -2.0 # Geçersiz pikseller
        corr_volume[:, :, d] = zncc_d

    best_disp = np.argmax(corr_volume, axis=2).astype(np.float32)
    t1 = time.perf_counter()
    sure_ms = (t1 - t0) * 1000.0
    return best_disp, sure_ms

def disparite_gorsellestir(disp, max_disp=32):
    kirpilmis = np.clip(disp, 0, max_disp)
    disp_norm = ((kirpilmis / max_disp) * 255.0).astype(np.uint8)
    renkli = cv2.applyColorMap(disp_norm, cv2.COLORMAP_JET)
    return disp_norm, renkli

def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    f_sol, f_sag = dosya_yollarini_bul()
    if f_sol is None or f_sag is None:
        print("[HATA] Tsukuba resimleri bulunamadı!")
        sys.exit(1)

    print("=" * 70)
    print("  Ödev 8.3: Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) Analizi")
    print("=" * 70)

    sol_bgr = cv2.imread(f_sol)
    sag_bgr = cv2.imread(f_sag)
    sol_gri = cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2GRAY)
    sag_gri = cv2.cvtColor(sag_bgr, cv2.COLOR_BGR2GRAY)
    h, w = sol_gri.shape

    block_size = 9
    max_disp = 32

    # 1. SAD Metriği ile Eşleştirme
    print(f"\n[1/3] SAD (Sum of Absolute Differences) hesaplanıyor...")
    disp_sad, sure_sad = stereo_eslestirme_sad(sol_gri, sag_gri, block_size, max_disp)
    _, renk_sad = disparite_gorsellestir(disp_sad, max_disp)
    print(f"      -> Tamamlandı: {sure_sad:.2f} ms")

    # 2. SSD Metriği ile Eşleştirme
    print(f"\n[2/3] SSD (Sum of Squared Differences) hesaplanıyor...")
    disp_ssd, sure_ssd = stereo_eslestirme_ssd(sol_gri, sag_gri, block_size, max_disp)
    _, renk_ssd = disparite_gorsellestir(disp_ssd, max_disp)
    print(f"      -> Tamamlandı: {sure_ssd:.2f} ms")

    # 3. ZNCC Metriği ile Eşleştirme
    print(f"\n[3/3] ZNCC (Zero-mean Normalized Cross-Correlation) hesaplanıyor...")
    disp_zncc, sure_zncc = stereo_eslestirme_zncc(sol_gri, sag_gri, block_size, max_disp)
    _, renk_zncc = disparite_gorsellestir(disp_zncc, max_disp)
    print(f"      -> Tamamlandı: {sure_zncc:.2f} ms")

    # Dosyaları kaydet
    cv2.imwrite(os.path.join(cikti_dizini, "disparite_sad.png"), renk_sad)
    cv2.imwrite(os.path.join(cikti_dizini, "disparite_ssd.png"), renk_ssd)
    cv2.imwrite(os.path.join(cikti_dizini, "disparite_zncc.png"), renk_zncc)

    # Karşılaştırma Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 8 - Ödev 8.3: Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) Karşılaştırması", fontsize=14, fontweight='bold')

    axes[0, 0].imshow(cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title("Sol Referans Görüntü (Tsukuba 1)", fontsize=11, fontweight='bold')
    axes[0, 0].axis('off')

    axes[0, 1].imshow(cv2.cvtColor(renk_sad, cv2.COLOR_BGR2RGB))
    axes[0, 1].set_title(f"SAD (Sum of Absolute Differences)\nSüre: {sure_sad:.2f} ms | Blok: {block_size}x{block_size}", fontsize=11, fontweight='bold')
    axes[0, 1].axis('off')

    axes[1, 0].imshow(cv2.cvtColor(renk_ssd, cv2.COLOR_BGR2RGB))
    axes[1, 0].set_title(f"SSD (Sum of Squared Differences)\nSüre: {sure_ssd:.2f} ms | Blok: {block_size}x{block_size}", fontsize=11, fontweight='bold')
    axes[1, 0].axis('off')

    axes[1, 1].imshow(cv2.cvtColor(renk_zncc, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(f"ZNCC (Zero-mean Normalized Cross-Corr)\nSüre: {sure_zncc:.2f} ms | Blok: {block_size}x{block_size}", fontsize=11, fontweight='bold')
    axes[1, 1].axis('off')

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "sad_ssd_zncc_karsilastirma.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()
    print(f"[KAYDEDİLDİ] Karşılaştırma Paneli: {panel_yol}")

    # Rapor ve Tablo
    rapor_yol = os.path.join(cikti_dizini, "metrikler_karsilastirma_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 8 - ÖDEV 8.3: BLOK BENZERLİK METRİKLERİ (SAD, SSD, ZNCC) KARŞILAŞTIRMA RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write("1. SÜRE VE PERFORMANS ÖLÇÜMLERİ:\n")
        f.write(f"- Görüntü Boyutu: {w} x {h} piksel | Blok Boyutu: {block_size} x {block_size}\n")
        f.write(f"- SAD Çalışma Süresi:  {sure_sad:.2f} ms\n")
        f.write(f"- SSD Çalışma Süresi:  {sure_ssd:.2f} ms\n")
        f.write(f"- ZNCC Çalışma Süresi: {sure_zncc:.2f} ms\n\n")

        f.write("2. AVANTAJ VE DEZAVANTAJ TABLOSU:\n")
        f.write("-" * 80 + "\n")
        f.write("| Metrik | Formül | Hız | Işık Değişimi Dayanımı | Aykırı Değer (Outlier) Hassasiyeti |\n")
        f.write("-" * 80 + "\n")
        f.write("| SAD   | sum |I_L - I_R|       | Çok Yüksek | Zayıf (Farktan etkilenir) | Doğrusal (Düşük hassasiyet)       |\n")
        f.write("| SSD   | sum (I_L - I_R)^2     | Yüksek     | Zayıf (Fark karesel artar)| Karesel (Çok yüksek hassasiyet)   |\n")
        f.write("| ZNCC  | sum(IL-mu)*(IR-mu)/den| Orta       | Mükemmel (Doğrusal bağımsız| Normalize olduğu için dengeli     |\n")
        f.write("-" * 80 + "\n\n")

        f.write("3. DETAYLI METRİK DEĞERLENDİRMESİ:\n\n")
        f.write("A) SAD (Sum of Absolute Differences):\n")
        f.write("   - Avantajlar: Yalnızca çıkarma ve toplama işlemleri içerir. Donanım (FPGA/GPU/SIMD) üzerinde\n")
        f.write("     en hızlı çalışan ve en az enerji tüketen metriktir. Aykırı değerlere karşı SSD'ye göre daha toleranslıdır.\n")
        f.write("   - Dezavantajlar: İki kamera arasında parlaklık veya pozlama (exposure) farkı varsa hızla yanılır.\n\n")

        f.write("B) SSD (Sum of Squared Differences):\n")
        f.write("   - Avantajlar: Gaussian gürültü modeli altında teorik olarak optimal maksimum olabilirlik kestiricisine uyar.\n")
        f.write("     Ufak piksel farklılıklarını cezalandırarak keskin minimumlar üretir.\n")
        f.write("   - Dezavantajlar: Karesel büyüme nedeniyle oklüzyon, speküler yansıma ve aykırı değerlere (outlier) aşırı duyarlıdır.\n\n")

        f.write("C) ZNCC (Zero-mean Normalized Cross-Correlation):\n")
        f.write("   - Avantajlar: Sıfır ortalamalı normalizasyon sayesinde iki kamera arasındaki doğrusal kazanç ve parlaklık\n")
        f.write("     farklarına karşı (I_R = a * I_L + b) TAMAMEN BAĞIŞIKTIR (Invariant). Dış mekan otonom sürüşte çok başarılıdır.\n")
        f.write("   - Dezavantajlar: Karekök, çarpım ve varyans bölme işlemleri nedeniyle hesaplama yükü SAD'ye kıyasla daha fazladır.\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Rapor Dosyası: {rapor_yol}")
    print("[BAŞARILI] Ödev 8.3 Python analizleri tamamlandı.")

if __name__ == "__main__":
    main()
