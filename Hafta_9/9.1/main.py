"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.1
n x n Komşulukta 8-Seleli Parlaklık Histogramı ve Baskın Sele ID (Mod) Filtresi

Her bir pikselin n x n komşuluğu için 8-seleli (8-bin) parlaklık histogramı oluşturulur;
çıktı piksel en yüksek değerli sele ID'si (0..7) olarak atanır ve görselleştirme için
parlaklık 32 ile çarpılarak (0, 32, 64, ..., 224) kaydedilir ve incelenir.

Yazar: aliensarsen
Tarih: 30 Kasım 2026
"""

import os
import sys
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt


def girdi_yolunu_bul():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        return sys.argv[1]
    olasi = [
        os.path.join(mevcut_dizin, "..", "girdi", "ornek_resim.png"),
        os.path.join(os.getcwd(), "Hafta_9", "girdi", "ornek_resim.png"),
        os.path.join(os.getcwd(), "girdi", "ornek_resim.png"),
    ]
    for p in olasi:
        if os.path.exists(p):
            return p
    return None


def komsuluk_8sele_mod_filtresi(gri, n=5):
    """
    Her pikselin n x n komşuluğunda 8-seleli parlaklık histogramını hesaplar
    ve en yüksek frekansa sahip sele ID'sini (0..7) döndürür.

    Sele aralıkları (genişlik = 256 / 8 = 32):
        Sele 0: [  0,  31]   Sele 4: [128, 159]
        Sele 1: [ 32,  63]   Sele 5: [160, 191]
        Sele 2: [ 64,  95]   Sele 6: [192, 223]
        Sele 3: [ 96, 127]   Sele 7: [224, 255]
    """
    assert n % 2 == 1 and n >= 3, "Komşuluk boyutu n >= 3 tek sayı olmalıdır."
    h, w = gri.shape
    t0 = time.perf_counter()

    # Her pikseli ait olduğu sele ID'sine eşle: 0..7
    sele_haritasi = (gri // 32).astype(np.uint8)

    # Her sele için n x n komşuluktaki piksel sayısını (histogram yüksekliğini) hesapla
    hist_yigini = np.zeros((h, w, 8), dtype=np.float32)
    for b in range(8):
        ikili_maske = (sele_haritasi == b).astype(np.float32)
        hist_yigini[:, :, b] = cv2.boxFilter(
            ikili_maske,
            ddepth=-1,
            ksize=(n, n),
            normalize=False,
            borderType=cv2.BORDER_REFLECT_101,
        )

    # En yüksek değerli sele ID'si (mod)
    baskin_sele = np.argmax(hist_yigini, axis=2).astype(np.uint8)

    # Çıktı parlaklığını 32 ile çarp
    cikti_x32 = (baskin_sele * 32).astype(np.uint8)

    sure_ms = (time.perf_counter() - t0) * 1000.0
    return baskin_sele, cikti_x32, sure_ms


def dogrudan_dongulu_dogrulama(gri, roi_bbox, n=5):
    """
    Algoritmayı doğrulamak için belirli bir ROI üzerinde saf iç içe döngülerle
    8-seleli histogram kurarak en yüksek sele ID'sini hesaplar.
    """
    x0, y0, rw, rh = roi_bbox
    k = n // 2
    padded = cv2.copyMakeBorder(gri, k, k, k, k, cv2.BORDER_REFLECT_101)
    sonuc = np.zeros((rh, rw), dtype=np.uint8)

    for ry in range(rh):
        y = y0 + ry
        for rx in range(rw):
            x = x0 + rx
            pencere = padded[y : y + n, x : x + n]
            hist = np.bincount((pencere // 32).ravel(), minlength=8)
            sonuc[ry, rx] = int(np.argmax(hist))
    return sonuc


def psnr_hesapla(ref, test):
    mse = float(np.mean((ref.astype(np.float64) - test.astype(np.float64)) ** 2))
    if mse == 0.0:
        return float("inf")
    return 10.0 * np.log10((255.0 ** 2) / mse)


def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    girdi_yol = girdi_yolunu_bul()
    if girdi_yol is None:
        print("[HATA] Girdi resmi bulunamadı!")
        sys.exit(1)

    bgr = cv2.imread(girdi_yol)
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gri.shape

    print("=" * 72)
    print("  Ödev 9.1: n x n Komşulukta 8-Seleli Parlaklık Histogramı Mod Filtresi")
    print("=" * 72)
    print(f"[BİLGİ] Girdi: {os.path.basename(girdi_yol)} ({w}x{h})")

    n_degerleri = [3, 5, 9, 15]
    sonuclar = {}

    for n in n_degerleri:
        baskin_sele, cikti_x32, sure_ms = komsuluk_8sele_mod_filtresi(gri, n=n)
        psnr_val = psnr_hesapla(gri, cikti_x32)
        benzersiz = np.unique(cikti_x32).tolist()
        sonuclar[n] = {
            "sele": baskin_sele,
            "cikti": cikti_x32,
            "sure_ms": sure_ms,
            "psnr": psnr_val,
            "benzersiz": benzersiz,
        }
        cv2.imwrite(os.path.join(cikti_dizini, f"mod_8sele_n{n}_x32.png"), cikti_x32)
        print(f"  -> n={n:2d}x{n:<2d} | Süre: {sure_ms:5.2f} ms | PSNR: {psnr_val:5.2f} dB | Seviyeler: {benzersiz}")

    # Ham sele ID (0..7) görselini de kaydet (32 ile çarpma öncesi vs sonrası farkı için)
    cv2.imwrite(os.path.join(cikti_dizini, "ham_sele_id_n5.png"), sonuclar[5]["sele"])

    # Saf döngü ile doğrulama (n=5, 60x60 ROI)
    roi = (120, 90, 60, 60)
    dongulu_roi = dogrudan_dongulu_dogrulama(gri, roi, n=5)
    x0, y0, rw, rh = roi
    vektorize_roi = sonuclar[5]["sele"][y0 : y0 + rh, x0 : x0 + rw]
    dogrulama_farki = int(np.sum(np.abs(dongulu_roi.astype(int) - vektorize_roi.astype(int))))
    print(f"\n[DOĞRULAMA] Saf Döngü vs Vektörize (60x60 ROI, n=5) Toplam Piksel Farkı: {dogrulama_farki}")

    # Karşılaştırma Paneli
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    fig.suptitle(
        "Hafta 9 - Ödev 9.1: n×n Komşulukta 8-Seleli Parlaklık Histogramı (Baskın Sele ID × 32)",
        fontsize=14,
        fontweight="bold",
    )

    axes[0, 0].imshow(gri, cmap="gray", vmin=0, vmax=255)
    axes[0, 0].set_title(f"Orijinal Gri Görüntü\n({w}×{h}, 256 Ton)", fontsize=10, fontweight="bold")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(sonuclar[5]["sele"], cmap="gray", vmin=0, vmax=255)
    axes[0, 1].set_title("Ham Sele ID (0..7, ×32 Öncesi)\nNeredeyse Tamamen Siyah Görünür", fontsize=10, fontweight="bold")
    axes[0, 1].axis("off")

    for ax, n in zip([axes[0, 2], axes[1, 0], axes[1, 1], axes[1, 2]], n_degerleri):
        res = sonuclar[n]
        ax.imshow(res["cikti"], cmap="gray", vmin=0, vmax=255)
        ax.set_title(
            f"n = {n}×{n} Komşuluk (Sele ID × 32)\nSüre: {res['sure_ms']:.2f} ms | PSNR: {res['psnr']:.2f} dB",
            fontsize=10,
            fontweight="bold",
        )
        ax.axis("off")

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "komsuluk_8sele_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # 8-Sele Dağılım Histogramı Grafiği (Orijinal vs n=5 vs n=15)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    seleler = np.arange(8)
    genislik = 0.25
    h_orig = np.bincount((gri // 32).ravel(), minlength=8)
    h_n5 = np.bincount(sonuclar[5]["sele"].ravel(), minlength=8)
    h_n15 = np.bincount(sonuclar[15]["sele"].ravel(), minlength=8)

    ax.bar(seleler - genislik, h_orig, genislik, label="Orijinal (8-Sele)", color="#4c72b0")
    ax.bar(seleler, h_n5, genislik, label="Mod Filtresi (n=5×5)", color="#55a868")
    ax.bar(seleler + genislik, h_n15, genislik, label="Mod Filtresi (n=15×15)", color="#c44e52")
    ax.set_xticks(seleler)
    ax.set_xticklabels([f"Sele {i}\n({i*32}-{i*32+31})" for i in seleler], fontsize=8)
    ax.set_ylabel("Piksel Sayısı")
    ax.set_title("8-Seleli Parlaklık Dağılımı: Orijinal vs. Komşuluk Mod Filtresi", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    hist_yol = os.path.join(cikti_dizini, "sele_dagilim_grafigi.png")
    plt.savefig(hist_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "komsuluk_histogram_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.1: n x n KOMŞULUKTA 8-SELELİ PARLAKLIK HİSTOGRAMI RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"Saf Döngü vs Vektörize Doğrulama Farkı (60x60 ROI, n=5): {dogrulama_farki} piksel\n\n")
        f.write("1. SAYISAL SONUÇLAR:\n")
        for n in n_degerleri:
            r = sonuclar[n]
            f.write(f"   - n={n:2d}x{n:<2d} | Süre: {r['sure_ms']:6.2f} ms | PSNR: {r['psnr']:5.2f} dB | Değerler: {r['benzersiz']}\n")
        f.write("\n2. GÖRSEL VE KURAMSAL İNCELEME:\n")
        f.write("   a) Neden 32 ile Çarpılır?\n")
        f.write("      8-seleli histogramın sele ID'leri yalnızca {0, 1, 2, 3, 4, 5, 6, 7} aralığındadır.\n")
        f.write("      8-bit (0..255) bir görüntü dosyasına doğrudan kaydedildiğinde tüm pikseller siyaha\n")
        f.write("      çok yakın görünür. 32 ile çarpıldığında (256 / 8 = 32) sele ID'leri 0..224 dinamik\n")
        f.write("      aralığına yayılarak insan gözüyle incelenebilir hale gelir.\n\n")
        f.write("   b) İşlemin Görüntü Üzerindeki Etkisi (Yerel Mod Filtresi + Kuantalama):\n")
        f.write("      - Bu işlem matematiksel olarak '3-bit (8 seviye) nicemleme' ile 'n x n yerel mod\n")
        f.write("        (en sık tekrar eden değer) filtresi'nin birleşimidir.\n")
        f.write("      - Ortalama (Mean) filtreden farklı olarak ara tonlar üretmez; keskin nesne\n")
        f.write("        kenarlarını korurken doku ve gürültüyü düzleştirir (posterizasyon / çizgi film etkisi).\n")
        f.write("      - n büyüdükçe (3 -> 5 -> 9 -> 15) ince detaylar elenir, büyük homojen bölgeler baskınlaşır.\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.1 tamamlandı.")


if __name__ == "__main__":
    main()
