"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.4
SIFT (Scale-Invariant Feature Transform) Öznitelik Çıkarımı ve Görselleştirme

SIFT anahtar noktalarını (ölçek ve yönelim bilgisiyle) ve 128 boyutlu tanımlayıcılarını
çıkarır, DoG (Difference of Gaussians) tepkisini ve dönme/ölçek değişmezliği eşleşmesini
görselleştirir.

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
    print("  Ödev 9.4: SIFT (Scale-Invariant Feature Transform) Öznitelik Çıkarımı")
    print("=" * 72)

    # 1. SIFT Anahtar Nokta ve 128-B Tanımlayıcı Çıkarımı
    sift = cv2.SIFT_create()
    t0 = time.perf_counter()
    keypoints, descriptors = sift.detectAndCompute(gri, None)
    sure_ms = (time.perf_counter() - t0) * 1000.0

    # Zengin anahtar nokta görseli (yarıçap = ölçek, çizgi = baskın yönelim)
    sift_zengin = cv2.drawKeypoints(
        bgr, keypoints, None, flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
    )
    cv2.imwrite(os.path.join(cikti_dizini, "sift_oznitelik_resmi.png"), sift_zengin)

    # 2. DoG (Difference of Gaussians) Ölçek Uzayı Tepkisi Örneği
    g1 = cv2.GaussianBlur(gri.astype(np.float32), (0, 0), sigmaX=1.2)
    g2 = cv2.GaussianBlur(gri.astype(np.float32), (0, 0), sigmaX=2.4)
    dog = np.abs(g2 - g1)
    dog_norm = cv2.normalize(dog, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    # 3. Ölçek + Dönme Değişmezliği Testi (30° döndürme + 0.85x ölçekleme)
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle=30.0, scale=0.85)
    gri_donmus = cv2.warpAffine(gri, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    bgr_donmus = cv2.warpAffine(bgr, M, (w, h), borderMode=cv2.BORDER_REFLECT)

    kp_donmus, des_donmus = sift.detectAndCompute(gri_donmus, None)
    bf = cv2.BFMatcher(cv2.NORM_L2)
    knn_matches = bf.knnMatch(descriptors, des_donmus, k=2)
    iyi_eslesmeler = [m for m, n in knn_matches if m.distance < 0.75 * n.distance]
    iyi_eslesmeler = sorted(iyi_eslesmeler, key=lambda m: m.distance)

    eslesme_gorseli = cv2.drawMatches(
        bgr, keypoints, bgr_donmus, kp_donmus, iyi_eslesmeler[:40], None,
        flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
    )
    cv2.imwrite(os.path.join(cikti_dizini, "sift_donme_olcek_eslesme.png"), eslesme_gorseli)

    olcekler = np.array([kp.size for kp in keypoints])
    yonler = np.array([kp.angle for kp in keypoints])

    print(f"[BİLGİ] Görüntü: {w}x{h} | Tespit Edilen SIFT Anahtar Noktası: {len(keypoints)}")
    print(f"[BİLGİ] Tanımlayıcı Matrisi: {descriptors.shape} ({descriptors.dtype})")
    print(f"[BİLGİ] Çalışma Süresi: {sure_ms:.2f} ms")
    print(f"[BİLGİ] Ölçek Aralığı: min={olcekler.min():.2f}, ort={olcekler.mean():.2f}, maks={olcekler.max():.2f}")
    print(f"[TEST] 30° Dönme + 0.85× Ölçek Lowe Ratio Eşleşmesi: {len(iyi_eslesmeler)} iyi eşleşme")

    # 2x2 Analiz Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 9 - Ödev 9.4: SIFT (Scale-Invariant Feature Transform) Öznitelik Analizi", fontsize=14, fontweight="bold")

    axes[0, 0].imshow(cv2.cvtColor(sift_zengin, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title(
        f"SIFT Zengin Anahtar Noktaları ({len(keypoints)} nokta)\nSüre: {sure_ms:.2f} ms | Çember=Ölçek, Çizgi=Yönelim",
        fontsize=10,
        fontweight="bold",
    )
    axes[0, 0].axis("off")

    axes[0, 1].imshow(dog_norm, cmap="inferno")
    axes[0, 1].set_title("DoG (Difference of Gaussians) Ölçek Tepkisi\n|G(σ=2.4) − G(σ=1.2)|", fontsize=10, fontweight="bold")
    axes[0, 1].axis("off")

    axes[1, 0].imshow(descriptors[:60, :], aspect="auto", cmap="viridis")
    axes[1, 0].set_title("İlk 60 Anahtar Noktanın 128-B SIFT Tanımlayıcı Isı Haritası", fontsize=10, fontweight="bold")
    axes[1, 0].set_xlabel("Tanımlayıcı Boyutu (0..127)")
    axes[1, 0].set_ylabel("Anahtar Nokta İndeksi")

    axes[1, 1].imshow(cv2.cvtColor(eslesme_gorseli, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(
        f"Dönme (30°) + Ölçek (0.85×) Değişmezliği Testi\nLowe Ratio (0.75): {len(iyi_eslesmeler)} Eşleşme (İlk 40)",
        fontsize=10,
        fontweight="bold",
    )
    axes[1, 1].axis("off")

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "sift_analiz_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "sift_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.4: SIFT (SCALE-INVARIANT FEATURE TRANSFORM) RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"Tespit Edilen Anahtar Nokta Sayısı: {len(keypoints)}\n")
        f.write(f"Tanımlayıcı Boyutu ve Tipi: {descriptors.shape} ({descriptors.dtype}, 128 x 4 = 512 bayt/nokta)\n")
        f.write(f"Çalışma Süresi: {sure_ms:.2f} ms\n")
        f.write(f"Anahtar Nokta Ölçeği (px): min={olcekler.min():.2f}, ort={olcekler.mean():.2f}, maks={olcekler.max():.2f}\n")
        f.write(f"Yönelim Açısı Aralığı: {yonler.min():.1f}° - {yonler.max():.1f}°\n")
        f.write(f"30° Dönme + 0.85x Ölçek Değişmezliği (Lowe Ratio 0.75): {len(iyi_eslesmeler)} kararlı eşleşme\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.4 tamamlandı.")


if __name__ == "__main__":
    main()
