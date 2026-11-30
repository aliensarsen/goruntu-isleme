"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.3
HOG (Histogram of Oriented Gradients - Yönlendirilmiş Gradyan Histogramı) Öznitelik Çıkarımı

Dalal & Triggs (2005) standardına uygun olarak sıfırdan HOG öznitelik vektörü
(8x8 hücre, 9 yön selesi, 2x2 blok L2-Hys normalizasyonu) çıkarır ve
hücre gradyan yönlerini görselleştirir.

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


def hog_hesapla(gri, hucre_boyutu=8, blok_boyutu=2, sele_sayisi=9):
    """
    Sıfırdan Dalal & Triggs (2005) HOG Öznitelik Çıkarıcısı.
    Adımlar:
      1. 1B merkezli gradyanlar: Gx = [-1, 0, 1], Gy = [-1, 0, 1]^T
      2. Büyüklük M ve işaretsiz açı theta in [0, 180)
      3. 8x8 hücrelerde çift doğrusal (bilinear) açı oylaması ile 9-seleli histogram
      4. 2x2 hücreli kayan bloklarda L2-Hys normalizasyonu
    """
    t0 = time.perf_counter()
    h, w = gri.shape
    # Hücre boyutunun tam katına kırp
    h_kirp = (h // hucre_boyutu) * hucre_boyutu
    w_kirp = (w // hucre_boyutu) * hucre_boyutu
    img = gri[:h_kirp, :w_kirp].astype(np.float32)

    # 1. Gradyanlar ([-1, 0, 1])
    gx = np.zeros_like(img)
    gy = np.zeros_like(img)
    gx[:, 1:-1] = img[:, 2:] - img[:, :-2]
    gy[1:-1, :] = img[2:, :] - img[:-2, :]

    buyukluk = np.hypot(gx, gy)
    aci = (np.degrees(np.arctan2(gy, gx))) % 180.0  # İşaretsiz yön [0, 180)

    # 2. Hücre histogramları (bilinear oylama)
    n_hucre_y = h_kirp // hucre_boyutu
    n_hucre_x = w_kirp // hucre_boyutu
    sele_genisligi = 180.0 / sele_sayisi  # 20 derece

    # Her pikselin komşu 2 seleye katkısını hesapla
    konum = aci / sele_genisligi - 0.5
    alt_sele = np.floor(konum).astype(np.int32)
    agirlik_ust = konum - alt_sele
    agirlik_alt = 1.0 - agirlik_ust

    sele_1 = alt_sele % sele_sayisi
    sele_2 = (alt_sele + 1) % sele_sayisi

    hucre_hist = np.zeros((n_hucre_y, n_hucre_x, sele_sayisi), dtype=np.float32)

    # Pikselleri hücrelere yeniden şekillendirerek hızlı toplama
    s1_b = sele_1.reshape(n_hucre_y, hucre_boyutu, n_hucre_x, hucre_boyutu).transpose(0, 2, 1, 3)
    s2_b = sele_2.reshape(n_hucre_y, hucre_boyutu, n_hucre_x, hucre_boyutu).transpose(0, 2, 1, 3)
    w1_b = (buyukluk * agirlik_alt).reshape(n_hucre_y, hucre_boyutu, n_hucre_x, hucre_boyutu).transpose(0, 2, 1, 3)
    w2_b = (buyukluk * agirlik_ust).reshape(n_hucre_y, hucre_boyutu, n_hucre_x, hucre_boyutu).transpose(0, 2, 1, 3)

    for b in range(sele_sayisi):
        hucre_hist[:, :, b] = (
            np.sum(np.where(s1_b == b, w1_b, 0.0), axis=(2, 3))
            + np.sum(np.where(s2_b == b, w2_b, 0.0), axis=(2, 3))
        )

    # 3. Blok Normalizasyonu (2x2 hücre, L2-Hys)
    n_blok_y = n_hucre_y - blok_boyutu + 1
    n_blok_x = n_hucre_x - blok_boyutu + 1
    eps = 1e-5
    bloklar = np.zeros((n_blok_y, n_blok_x, blok_boyutu, blok_boyutu, sele_sayisi), dtype=np.float32)

    for by in range(n_blok_y):
        for bx in range(n_blok_x):
            v = hucre_hist[by : by + blok_boyutu, bx : bx + blok_boyutu, :].ravel()
            # L2 normalizasyonu
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            # Hys kırpma (0.2) ve tekrar L2 normalizasyonu
            v = np.minimum(v, 0.2)
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            bloklar[by, bx] = v.reshape(blok_boyutu, blok_boyutu, sele_sayisi)

    hog_vektoru = bloklar.ravel()
    sure_ms = (time.perf_counter() - t0) * 1000.0
    return hog_vektoru, hucre_hist, buyukluk, aci, sure_ms


def hog_gorsellestir(hucre_hist, hucre_boyutu=8, olcek=2):
    """
    Her 8x8 hücrenin yönlendirilmiş gradyan histogramını kenar doğrultusunda
    (theta + 90 derece) parlak çizgilerle (HOG glyph) görselleştirir.
    """
    n_hucre_y, n_hucre_x, sele_sayisi = hucre_hist.shape
    c_px = hucre_boyutu * olcek
    tuval = np.zeros((n_hucre_y * c_px, n_hucre_x * c_px), dtype=np.float32)

    yaricap = c_px * 0.45
    sele_genisligi = 180.0 / sele_sayisi
    # Görselleştirme kontrastı için üst %99 yüzdelik normalizasyonu
    ust_sinir = float(np.percentile(hucre_hist, 99.5)) + 1e-5

    for cy in range(n_hucre_y):
        merkez_y = int((cy + 0.5) * c_px)
        for cx in range(n_hucre_x):
            merkez_x = int((cx + 0.5) * c_px)
            for b in range(sele_sayisi):
                siddet = min(hucre_hist[cy, cx, b] / ust_sinir, 1.0)
                if siddet < 0.05:
                    continue
                # Kenar yönü gradyana diktir (+90 derece)
                aci_rad = np.radians((b + 0.5) * sele_genisligi + 90.0)
                dx = int(round(np.cos(aci_rad) * yaricap))
                dy = int(round(np.sin(aci_rad) * yaricap))
                cv2.line(
                    tuval,
                    (merkez_x - dx, merkez_y - dy),
                    (merkez_x + dx, merkez_y + dy),
                    float(siddet),
                    thickness=1,
                    lineType=cv2.LINE_AA,
                )

    return np.clip(tuval * 255.0, 0, 255).astype(np.uint8)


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
    print("  Ödev 9.3: HOG (Histogram of Oriented Gradients) Öznitelik Çıkarımı")
    print("=" * 72)

    hucre_boyutu = 8
    blok_boyutu = 2
    sele_sayisi = 9

    hog_vektoru, hucre_hist, buyukluk, aci, sure_ms = hog_hesapla(
        gri, hucre_boyutu=hucre_boyutu, blok_boyutu=blok_boyutu, sele_sayisi=sele_sayisi
    )
    hog_gorsel = hog_gorsellestir(hucre_hist, hucre_boyutu=hucre_boyutu, olcek=2)

    # Gradyan büyüklüğü görseli
    grad_norm = cv2.normalize(buyukluk, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    # HOG bindirilmiş (overlay) görüntü
    gri_buyuk = cv2.resize(gri, (hog_gorsel.shape[1], hog_gorsel.shape[0]), interpolation=cv2.INTER_LINEAR)
    overlay = cv2.cvtColor((gri_buyuk * 0.45).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    overlay[:, :, 1] = np.maximum(overlay[:, :, 1], hog_gorsel)  # Yeşil kanalda HOG çizgileri
    overlay[:, :, 2] = np.maximum(overlay[:, :, 2], (hog_gorsel * 0.6).astype(np.uint8))

    n_hy, n_hx, _ = hucre_hist.shape
    n_by, n_bx = n_hy - blok_boyutu + 1, n_hx - blok_boyutu + 1

    print(f"[BİLGİ] Görüntü: {w}x{h} | Hücre Izgarası: {n_hx}x{n_hy} ({hucre_boyutu}x{hucre_boyutu} px)")
    print(f"[BİLGİ] Blok Izgarası: {n_bx}x{n_by} ({blok_boyutu}x{blok_boyutu} hücre, L2-Hys)")
    print(f"[BİLGİ] Toplam HOG Öznitelik Vektörü Boyutu: {len(hog_vektoru):,} float32")
    print(f"[BİLGİ] Çalışma Süresi: {sure_ms:.2f} ms")

    cv2.imwrite(os.path.join(cikti_dizini, "hog_oznitelik_resmi.png"), hog_gorsel)
    cv2.imwrite(os.path.join(cikti_dizini, "hog_overlay.png"), overlay)

    # 2x2 Analiz Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 9 - Ödev 9.3: HOG (Histogram of Oriented Gradients) Öznitelik Analizi", fontsize=14, fontweight="bold")

    axes[0, 0].imshow(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title(f"Orijinal Görüntü ({w}×{h})", fontsize=11, fontweight="bold")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(grad_norm, cmap="inferno")
    axes[0, 1].set_title("Gradyan Büyüklüğü Haritası (|∇I|)", fontsize=11, fontweight="bold")
    axes[0, 1].axis("off")

    axes[1, 0].imshow(hog_gorsel, cmap="gray")
    axes[1, 0].set_title(f"HOG Öznitelik Görselleştirmesi\n{n_hx}×{n_hy} Hücre | 9 Yön | Vektör: {len(hog_vektoru):,}", fontsize=11, fontweight="bold")
    axes[1, 0].axis("off")

    axes[1, 1].imshow(cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(f"HOG + Görüntü Bindirme (Overlay)\nSüre: {sure_ms:.2f} ms | Blok Normalizasyonu: L2-Hys", fontsize=11, fontweight="bold")
    axes[1, 1].axis("off")

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "hog_analiz_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "hog_raporu.txt")
    global_yon_hist = np.sum(hucre_hist, axis=(0, 1))
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.3: HOG (HISTOGRAM OF ORIENTED GRADIENTS) RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"Hücre Boyutu: {hucre_boyutu}x{hucre_boyutu} px -> {n_hx}x{n_hy} = {n_hx*n_hy} hücre\n")
        f.write(f"Blok Boyutu: {blok_boyutu}x{blok_boyutu} hücre (%50 örtüşmeli) -> {n_bx}x{n_by} = {n_bx*n_by} blok\n")
        f.write(f"Yön Sele Sayısı: {sele_sayisi} (0..180 derece, 20 derece aralıkla)\n")
        f.write(f"Toplam HOG Öznitelik Boyutu: {n_bx} x {n_by} x {blok_boyutu} x {blok_boyutu} x {sele_sayisi} = {len(hog_vektoru)}\n")
        f.write(f"Normalizasyon Yöntemi: L2-Hys (kırpma eşiği = 0.2)\n")
        f.write(f"Çalışma Süresi: {sure_ms:.2f} ms\n\n")
        f.write("GENEL YÖN DAĞILIMI (Toplam Gradyan Ağırlığı):\n")
        for b in range(sele_sayisi):
            f.write(f"  Sele {b} ({b*20:3d}° - {(b+1)*20:3d}°): {global_yon_hist[b]:12.1f}\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.3 tamamlandı.")


if __name__ == "__main__":
    main()
