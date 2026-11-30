"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.5
ORB (Oriented FAST and Rotated BRIEF) Öznitelik Çıkarımı ve Görselleştirme

ORB anahtar noktalarını (yönelimli FAST köşeleri) ve 256-bit (32 bayt) ikili rBRIEF
tanımlayıcılarını çıkarır; Hamming mesafesiyle dönme/ölçek eşleşmesi ve SIFT'e karşı
hız kıyaslaması yapar.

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
    print("  Ödev 9.5: ORB (Oriented FAST and Rotated BRIEF) Öznitelik Çıkarımı")
    print("=" * 72)

    # 1. ORB Anahtar Nokta ve 256-bit (32 bayt) İkili Tanımlayıcı Çıkarımı
    orb = cv2.ORB_create(nfeatures=500, scaleFactor=1.2, nlevels=8)
    sift = cv2.SIFT_create()

    # OpenCV iş parçacığı havuzu (thread pool) ısınması için ön çağrı
    keypoints, descriptors = orb.detectAndCompute(gri, None)
    sift.detectAndCompute(gri, None)

    # 10 tekrarlı medyan süre ölçümü (kararlı durum performansı)
    orb_sureler, sift_sureler = [], []
    for _ in range(10):
        t0 = time.perf_counter()
        keypoints, descriptors = orb.detectAndCompute(gri, None)
        orb_sureler.append((time.perf_counter() - t0) * 1000.0)

        ts0 = time.perf_counter()
        sift.detectAndCompute(gri, None)
        sift_sureler.append((time.perf_counter() - ts0) * 1000.0)

    orb_sure_ms = float(np.median(orb_sureler))
    sift_sure_ms = float(np.median(sift_sureler))
    hizlanma = sift_sure_ms / max(orb_sure_ms, 1e-4)

    # Zengin anahtar nokta görseli
    orb_zengin = cv2.drawKeypoints(
        bgr, keypoints, None, color=(0, 255, 0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
    )
    cv2.imwrite(os.path.join(cikti_dizini, "orb_oznitelik_resmi.png"), orb_zengin)

    # 256-bit ikili tanımlayıcı matrisini bit düzeyinde aç (N x 256)
    bit_matrisi = np.unpackbits(descriptors, axis=1)

    # 2. Dönme + Ölçek Değişmezliği Eşleştirme Testi (Hamming Mesafesi)
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle=30.0, scale=0.85)
    gri_donmus = cv2.warpAffine(gri, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    bgr_donmus = cv2.warpAffine(bgr, M, (w, h), borderMode=cv2.BORDER_REFLECT)

    kp_donmus, des_donmus = orb.detectAndCompute(gri_donmus, None)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = sorted(bf.match(descriptors, des_donmus), key=lambda m: m.distance)
    iyi_eslesmeler = [m for m in matches if m.distance <= 50]

    eslesme_gorseli = cv2.drawMatches(
        bgr, keypoints, bgr_donmus, kp_donmus, iyi_eslesmeler[:40], None,
        flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
    )
    cv2.imwrite(os.path.join(cikti_dizini, "orb_donme_olcek_eslesme.png"), eslesme_gorseli)

    piramit_seviyeleri = [kp.octave for kp in keypoints]
    seviye_sayilari = [piramit_seviyeleri.count(lvl) for lvl in range(8)]

    print(f"[BİLGİ] Görüntü: {w}x{h} | Tespit Edilen ORB Anahtar Noktası: {len(keypoints)}")
    print(f"[BİLGİ] Tanımlayıcı Matrisi: {descriptors.shape} ({descriptors.dtype} -> 256-bit ikili)")
    print(f"[BİLGİ] ORB Süresi: {orb_sure_ms:.2f} ms | SIFT Süresi: {sift_sure_ms:.2f} ms ({hizlanma:.1f}x daha hızlı)")
    print(f"[TEST] 30° Dönme + 0.85× Ölçek Hamming (≤50 bit) Eşleşmesi: {len(iyi_eslesmeler)} eşleşme")

    # 2x2 Analiz Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 9 - Ödev 9.5: ORB (Oriented FAST and Rotated BRIEF) Öznitelik Analizi", fontsize=14, fontweight="bold")

    axes[0, 0].imshow(cv2.cvtColor(orb_zengin, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title(
        f"ORB Zengin Anahtar Noktaları ({len(keypoints)} nokta)\nSüre: {orb_sure_ms:.2f} ms (SIFT'ten {hizlanma:.1f}× hızlı)",
        fontsize=10,
        fontweight="bold",
    )
    axes[0, 0].axis("off")

    axes[0, 1].imshow(bit_matrisi[:80, :], aspect="auto", cmap="binary")
    axes[0, 1].set_title("İlk 80 ORB Noktasının 256-Bit İkili (rBRIEF) Tanımlayıcı Matrisi", fontsize=10, fontweight="bold")
    axes[0, 1].set_xlabel("Bit İndeksi (0..255)")
    axes[0, 1].set_ylabel("Anahtar Nokta İndeksi")

    axes[1, 0].bar(range(8), seviye_sayilari, color="#2f855a")
    axes[1, 0].set_title("Ölçek Piramidi Seviyelerine Göre ORB Nokta Dağılımı", fontsize=10, fontweight="bold")
    axes[1, 0].set_xlabel("Piramit Seviyesi (Octave 0..7)")
    axes[1, 0].set_ylabel("Anahtar Nokta Sayısı")
    axes[1, 0].grid(axis="y", alpha=0.3)

    axes[1, 1].imshow(cv2.cvtColor(eslesme_gorseli, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(
        f"Dönme (30°) + Ölçek (0.85×) Hamming Eşleşmesi\nMesafe ≤ 50 bit: {len(iyi_eslesmeler)} Eşleşme (İlk 40)",
        fontsize=10,
        fontweight="bold",
    )
    axes[1, 1].axis("off")

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "orb_analiz_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "orb_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.5: ORB (ORIENTED FAST AND ROTATED BRIEF) RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"Tespit Edilen ORB Anahtar Nokta Sayısı: {len(keypoints)}\n")
        f.write(f"Tanımlayıcı Boyutu ve Tipi: {descriptors.shape} ({descriptors.dtype}, 32 bayt = 256 bit/nokta)\n")
        f.write(f"ORB Süresi: {orb_sure_ms:.2f} ms (SIFT: {sift_sure_ms:.2f} ms -> {hizlanma:.1f}x daha hızlı)\n")
        f.write(f"Bellek Tasarrufu: SIFT (512 B/nokta) vs ORB (32 B/nokta) -> 16x daha az bellek\n")
        f.write(f"Piramit Seviye Dağılımı (0..7): {seviye_sayilari}\n")
        f.write(f"30° Dönme + 0.85x Ölçek Hamming (<=50 bit): {len(iyi_eslesmeler)} eşleşme\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.5 tamamlandı.")


if __name__ == "__main__":
    main()
