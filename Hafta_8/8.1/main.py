"""
Görüntü İşleme Dersi - Hafta 8 / Ödev 8.1
OpenCV StereoBM ve StereoSGBM ile Fark Haritası (Disparity Map) Oluşturma ve Derinlik Analizi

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
    """Girdi stereo resimlerinin yolunu dinamik olarak tespit eder."""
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

def stereo_bm_hesapla(sol_gri, sag_gri, num_disp=32, block_size=15):
    """
    OpenCV StereoBM (Block Matching) algoritması ile disparite haritası üretir.
    Süre ölçümü yapar ve disparite matrisini float32 piksel cinsine normalize eder.
    """
    stereo_bm = cv2.StereoBM.create(
        numDisparities=num_disp,
        blockSize=block_size
    )
    # Parametre optimizasyonları
    stereo_bm.setPreFilterType(cv2.STEREO_BM_PREFILTER_XSOBEL)
    stereo_bm.setPreFilterCap(31)
    stereo_bm.setMinDisparity(0)
    stereo_bm.setTextureThreshold(10)
    stereo_bm.setUniquenessRatio(15)
    stereo_bm.setSpeckleWindowSize(100)
    stereo_bm.setSpeckleRange(32)

    t0 = time.perf_counter()
    raw_disp = stereo_bm.compute(sol_gri, sag_gri)
    t1 = time.perf_counter()
    sure_ms = (t1 - t0) * 1000.0

    # OpenCV 16-bit fixed point formatında döndürür (16'ya bölerek gerçek piksel ötelenmesi bulunur)
    disp = raw_disp.astype(np.float32) / 16.0
    return disp, sure_ms

def stereo_sgbm_hesapla(sol_bgr, sag_bgr, num_disp=32, block_size=5):
    """
    OpenCV StereoSGBM (Semi-Global Block Matching) algoritması ile disparite haritası üretir.
    P1 ve P2 düzgünlük cezaları dinamik hesaplanır.
    """
    channels = 1 if len(sol_bgr.shape) == 2 else sol_bgr.shape[2]
    p1 = 8 * channels * (block_size ** 2)
    p2 = 32 * channels * (block_size ** 2)

    stereo_sgbm = cv2.StereoSGBM.create(
        minDisparity=0,
        numDisparities=num_disp,
        blockSize=block_size,
        P1=p1,
        P2=p2,
        disp12MaxDiff=1,
        uniquenessRatio=10,
        speckleWindowSize=100,
        speckleRange=32,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
    )

    t0 = time.perf_counter()
    raw_disp = stereo_sgbm.compute(sol_bgr, sag_bgr)
    t1 = time.perf_counter()
    sure_ms = (t1 - t0) * 1000.0

    disp = raw_disp.astype(np.float32) / 16.0
    return disp, sure_ms

def disparite_gorsellestir(disp, max_disp=32):
    """
    Disparite matrisini 0-255 aralığına normalize eder ve JET renk haritası uygular.
    Geçersiz (negatif) pikseller siyah (0) olarak maskelenir.
    """
    mask_gecerli = disp > 0
    disp_norm = np.zeros_like(disp, dtype=np.uint8)
    
    if np.any(mask_gecerli):
        # 0 - max_disp aralığını 0 - 255'e ölçekle
        kirpilmis = np.clip(disp, 0, max_disp)
        disp_norm[mask_gecerli] = ((kirpilmis[mask_gecerli] / max_disp) * 255.0).astype(np.uint8)
    
    renkli = cv2.applyColorMap(disp_norm, cv2.COLORMAP_JET)
    renkli[~mask_gecerli] = [0, 0, 0] # Geçersiz pikseller siyah
    return disp_norm, renkli

def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    f_sol, f_sag = dosya_yollarini_bul()
    if f_sol is None or f_sag is None:
        print("[HATA] Tsukuba resimleri (scene1.row3.col1.ppm / scene1.row3.col3.ppm) bulunamadı!")
        sys.exit(1)

    print("=" * 70)
    print("  Ödev 8.1: OpenCV StereoBM ve StereoSGBM Fark Haritası Analizi")
    print("=" * 70)
    print(f"[BİLGİ] Sol Resim (1. Kamera): {os.path.basename(f_sol)}")
    print(f"[BİLGİ] Sağ Resim (3. Kamera): {os.path.basename(f_sag)}")

    sol_bgr = cv2.imread(f_sol)
    sag_bgr = cv2.imread(f_sag)
    sol_gri = cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2GRAY)
    sag_gri = cv2.cvtColor(sag_bgr, cv2.COLOR_BGR2GRAY)

    h, w = sol_gri.shape
    print(f"[BİLGİ] Görüntü Boyutları: {w}x{h} piksel")

    num_disp = 32  # Tsukuba 1. ve 3. resimler arasındaki taban mesafesi için ideal

    # 1. StereoBM Hesapla
    print("\n[1/3] StereoBM (Yerel Blok Eşleştirme) çalıştırılıyor...")
    disp_bm, sure_bm = stereo_bm_hesapla(sol_gri, sag_gri, num_disp=num_disp, block_size=15)
    _, disp_bm_renkli = disparite_gorsellestir(disp_bm, max_disp=num_disp)
    print(f"      -> Tamamlandı: {sure_bm:.2f} ms | Geçerli piksel: {np.sum(disp_bm > 0)} / {w*h}")

    # 2. StereoSGBM Hesapla
    print("\n[2/3] StereoSGBM (Yarı Küresel Blok Eşleştirme) çalıştırılıyor...")
    disp_sgbm, sure_sgbm = stereo_sgbm_hesapla(sol_bgr, sag_bgr, num_disp=num_disp, block_size=5)
    _, disp_sgbm_renkli = disparite_gorsellestir(disp_sgbm, max_disp=num_disp)
    print(f"      -> Tamamlandı: {sure_sgbm:.2f} ms | Geçerli piksel: {np.sum(disp_sgbm > 0)} / {w*h}")

    # Çıktı dosyalarını kaydet
    cv2.imwrite(os.path.join(cikti_dizini, "disparite_stereobm_renkli.png"), disp_bm_renkli)
    cv2.imwrite(os.path.join(cikti_dizini, "disparite_stereosgbm_renkli.png"), disp_sgbm_renkli)

    # 3. Kapsamlı Karşılaştırma Paneli Oluştur
    print("\n[3/3] Karşılaştırma paneli ve rapor hazırlanıyor...")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 8 - Ödev 8.1: OpenCV StereoBM ve StereoSGBM Karşılaştırmalı Analiz", fontsize=15, fontweight='bold')

    # Sol Görüntü
    axes[0, 0].imshow(cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title(f"Sol Referans Görüntü (Kamera 1)\n{w}x{h} px", fontsize=11, fontweight='bold')
    axes[0, 0].axis('off')

    # Sağ Görüntü
    axes[0, 1].imshow(cv2.cvtColor(sag_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 1].set_title(f"Sağ Hedef Görüntü (Kamera 3)\n{w}x{h} px", fontsize=11, fontweight='bold')
    axes[0, 1].axis('off')

    # StereoBM Disparite
    im_bm = axes[1, 0].imshow(cv2.cvtColor(disp_bm_renkli, cv2.COLOR_BGR2RGB))
    axes[1, 0].set_title(f"OpenCV StereoBM (Yerel Blok Eşleme)\nSüre: {sure_bm:.2f} ms | Blok: 15x15 | MaxDisp: {num_disp}", fontsize=11, fontweight='bold')
    axes[1, 0].axis('off')

    # StereoSGBM Disparite
    im_sgbm = axes[1, 1].imshow(cv2.cvtColor(disp_sgbm_renkli, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(f"OpenCV StereoSGBM (Yarı-Küresel Eşleme)\nSüre: {sure_sgbm:.2f} ms | Blok: 5x5 | P1/P2 Düzgünlük", fontsize=11, fontweight='bold')
    axes[1, 1].axis('off')

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "karsilastirma_stereobm_sgbm_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()
    print(f"[KAYDEDİLDİ] Panel Görseli: {panel_yol}")

    # Rapor Dosyasını Yaz
    rapor_yol = os.path.join(cikti_dizini, "stereo_analiz_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 8 - ÖDEV 8.1: OPENCV STEREOBM VE STEREOSGBM ANALİZ RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write("1. DENEYSEL BAŞARIM VE SÜRE ÖLÇÜMLERİ:\n")
        f.write(f"- Görüntü Çözünürlüğü: {w} x {h} piksel (Toplam: {w*h} piksel)\n")
        f.write(f"- StereoBM Çalışma Süresi: {sure_bm:.2f} ms\n")
        f.write(f"- StereoBM Geçerli Piksel Oranı: %{100.0 * np.sum(disp_bm > 0) / (w*h):.2f}\n")
        f.write(f"- StereoSGBM Çalışma Süresi: {sure_sgbm:.2f} ms\n")
        f.write(f"- StereoSGBM Geçerli Piksel Oranı: %{100.0 * np.sum(disp_sgbm > 0) / (w*h):.2f}\n\n")

        f.write("2. HOCANIN SORULARININ CEVAPLARI VE KURAMSAL DERİNLİK ANALİZİ:\n\n")
        f.write("Soru 1: Bu haritadaki renklerin anlamı nedir?\n")
        f.write("Cevap:\n")
        f.write("Disparite (fark) haritasındaki piksel değeri, sol ve sağ kameralardaki eşleşen noktalar\n")
        f.write("arasındaki yatay piksel ötelemesini (d = x_sol - x_sag) temsil eder.\n")
        f.write("JET renk haritasında:\n")
        f.write("- KIRMIZI / SARI (Sıcak Renkler): Yüksek disparite değerleridir (20-32 piksel).\n")
        f.write("  Ön plandaki kameraya ÇOK YAKIN nesneleri (masa lambası, heykelcik/büst) gösterir.\n")
        f.write("- MAVİ / LACİVERT (Soğuk Renkler): Düşük disparite değerleridir (0-10 piksel).\n")
        f.write("  Kameradan ÇOK UZAKTAKİ arka plan nesnelerini (kitaplık, arka duvar) gösterir.\n")
        f.write("- SİYAH BÖLGELER: Eşleştirme yapılamayan (d <= 0 veya sol sınırda sağda karşılığı\n")
        f.write("  olmayan oklüzyon/kapanma) geçersiz alanları ifade eder.\n\n")

        f.write("Soru 2: Sizce bu harita gerçek bir derinlik ölçümü sağlıyor mu?\n")
        f.write("Cevap:\n")
        f.write("HAYIR, disparite haritası tek başına metrik/fiziksel bir derinlik ölçümü (metre/mm) SAĞLAMAZ.\n")
        f.write("Yalnızca 'göreli derinlik' (relative depth ordering - hangisi önde hangisi arkada) sunar.\n")
        f.write("Gerçek (fiziksel) derinliğin (Z metre) elde edilebilmesi için şu iki temel kalibrasyon\n")
        f.write("parametresine kesinlikle ihtiyaç vardır:\n")
        f.write("   Z = (f * B) / d\n")
        f.write("Burada:\n")
        f.write("- f: Kameraların odak uzaklığı (focal length, piksel cinsinden fx).\n")
        f.write("- B: İki kamera arasındaki fiziksel taban mesafesi (baseline, metre/mm cinsinden).\n")
        f.write("- d: Hesaplanan disparite değeri (piksel cinsinden).\n")
        f.write("Bu kalibrasyon sabitleri (f ve B) bilinmeden piksel ötelemesi (d), metre cinsinden\n")
        f.write("fiziksel bir uzaklığa dönüştürülemez. Ayrıca derinlik ile disparite ters orantılı\n")
        f.write("olduğundan derinlik çözünürlüğü uzaklaştıkça karesel olarak düşer (dZ ~= (Z^2 / (f*B)) * dd).\n\n")

        f.write("3. STEREOBM VE STEREOSGBM KARŞILAŞTIRMASI:\n")
        f.write("- StereoBM: Çok hızlıdır (yerel pencere blok eşleme). Ancak dokusuz düz alanlarda\n")
        f.write("  (örneğin tek renkli masa, duvar) blok benzerlikleri ayırt edilemediğinden yoğun\n")
        f.write("  boşluklar ve 'bloklaşma' (blocky artifacts) hataları üretir.\n")
        f.write("- StereoSGBM: Yarı-küresel (Semi-Global) dinamik programlama ve P1/P2 düzgünlük\n")
        f.write("  (smoothness) cezaları kullandığı için nesne sınırlarını jilet gibi korurken dokusuz\n")
        f.write("  yüzeyleri pürüzsüz doldurur; çok daha kaliteli ve tutarlı bir harita üretir.\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Rapor Dosyası: {rapor_yol}")
    print("[BAŞARILI] Ödev 8.1 analizleri tamamlandı.")

if __name__ == "__main__":
    main()
