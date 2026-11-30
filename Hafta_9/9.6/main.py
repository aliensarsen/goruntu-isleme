"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.6
FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram Karşılaştırmalı Benchmark ve Analiz

Tüm 7 yöntemi aynı test görüntüsü (384x288) üzerinde kararlı durum 10 tekrarlı medyan
süreleriyle ölçer, öznitelik boyutlarını ve karakteristik yeteneklerini görselleştirir.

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


def brief_tanimlayici_hesapla(gri, keypoints, n_bits=256, patch_size=31, seed=42):
    """
    Calonder et al. (2010) BRIEF (Binary Robust Independent Elementary Features):
    Gaussian yumuşatılmış görüntü üzerinde her anahtar nokta çevresinde rastgele
    (Gaussian dağılımlı) 256 piksel çiftini karşılaştırarak 256-bit (32 bayt) ikili
    tanımlayıcı üretir.
    """
    rng = np.random.default_rng(seed)
    sigma = patch_size / 5.0
    yarim = patch_size // 2
    p1 = np.clip(np.round(rng.normal(0, sigma, size=(n_bits, 2))), -yarim, yarim).astype(np.int32)
    p2 = np.clip(np.round(rng.normal(0, sigma, size=(n_bits, 2))), -yarim, yarim).astype(np.int32)

    bulanik = cv2.GaussianBlur(gri, (5, 5), 1.0)
    h, w = gri.shape

    gecerli_kp = [
        kp for kp in keypoints
        if yarim <= kp.pt[0] < w - yarim and yarim <= kp.pt[1] < h - yarim
    ][:500]

    n = len(gecerli_kp)
    if n == 0:
        return [], np.zeros((0, n_bits // 8), dtype=np.uint8)

    xs = np.array([int(round(kp.pt[0])) for kp in gecerli_kp], dtype=np.int32)[:, None]
    ys = np.array([int(round(kp.pt[1])) for kp in gecerli_kp], dtype=np.int32)[:, None]

    val1 = bulanik[ys + p1[:, 1], xs + p1[:, 0]]
    val2 = bulanik[ys + p2[:, 1], xs + p2[:, 0]]
    bits = (val1 < val2).astype(np.uint8)
    packed = np.packbits(bits, axis=1)
    return gecerli_kp, packed


def lbp_hizli(gri):
    h, w = gri.shape
    padded = cv2.copyMakeBorder(gri, 1, 1, 1, 1, cv2.BORDER_REFLECT_101)
    merkez = padded[1 : h + 1, 1 : w + 1]
    ofsetler = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
    lbp = np.zeros((h, w), dtype=np.uint8)
    for idx, (dy, dx) in enumerate(ofsetler):
        lbp |= ((padded[1 + dy : h + 1 + dy, 1 + dx : w + 1 + dx] >= merkez).astype(np.uint8) << idx)
    hist = np.bincount(lbp.ravel(), minlength=256).astype(np.float32)
    return lbp, hist


def hog_hizli(gri, hucre=8, sele=9):
    h, w = gri.shape
    hc, wc = (h // hucre) * hucre, (w // hucre) * hucre
    img = gri[:hc, :wc].astype(np.float32)
    gx = np.zeros_like(img)
    gy = np.zeros_like(img)
    gx[:, 1:-1] = img[:, 2:] - img[:, :-2]
    gy[1:-1, :] = img[2:, :] - img[:-2, :]
    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx))) % 180.0
    ny, nx = hc // hucre, wc // hucre
    bins = np.clip((ang / (180.0 / sele)).astype(np.int32), 0, sele - 1)
    b_r = bins.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    m_r = mag.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    cell_h = np.zeros((ny, nx, sele), dtype=np.float32)
    for b in range(sele):
        cell_h[:, :, b] = np.sum(np.where(b_r == b, m_r, 0.0), axis=(2, 3))
    # 2x2 blok L2 normalizasyon
    b_stack = np.concatenate([cell_h[:-1, :-1], cell_h[:-1, 1:], cell_h[1:, :-1], cell_h[1:, 1:]], axis=2)
    norm = np.sqrt(np.sum(b_stack ** 2, axis=2, keepdims=True) + 1e-10)
    return (b_stack / norm).ravel()


def color_histogram_hesapla(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hist_bgr = cv2.calcHist([bgr], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256]).ravel()
    hist_hsv = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]).ravel()
    return hist_bgr, hist_hsv


def olc_medyan(fn, tekrar=10):
    sonuc = fn()  # Isınma (warm-up)
    sureler = []
    for _ in range(tekrar):
        t0 = time.perf_counter()
        sonuc = fn()
        sureler.append((time.perf_counter() - t0) * 1000.0)
    return sonuc, float(np.median(sureler))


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

    print("=" * 76)
    print("  Ödev 9.6: 7 Öznitelik Yönteminin Karşılaştırmalı Benchmark Analizi")
    print("=" * 76)

    fast = cv2.FastFeatureDetector_create(threshold=20, nonmaxSuppression=True)
    orb = cv2.ORB_create(nfeatures=500)
    sift = cv2.SIFT_create()

    kp_fast, t_fast = olc_medyan(lambda: fast.detect(gri, None))
    (kp_brief, des_brief), t_brief = olc_medyan(lambda: brief_tanimlayici_hesapla(gri, kp_fast))
    (kp_orb, des_orb), t_orb = olc_medyan(lambda: orb.detectAndCompute(gri, None))
    hog_vec, t_hog = olc_medyan(lambda: hog_hizli(gri))
    (kp_sift, des_sift), t_sift = olc_medyan(lambda: sift.detectAndCompute(gri, None))
    (_, lbp_hist), t_lbp = olc_medyan(lambda: lbp_hizli(gri))
    (hist_bgr, hist_hsv), t_color = olc_medyan(lambda: color_histogram_hesapla(bgr))

    kayitlar = [
        ("Color Hist.", t_color, f"{len(hist_bgr)} (8³ BGR)", "Global Renk"),
        ("FAST",        t_fast,  f"{len(kp_fast)} köşe (0 B)", "Dedektör"),
        ("LBP",         t_lbp,   "256 / 59 sele", "Doku (Texture)"),
        ("BRIEF",       t_brief, f"{des_brief.shape[0]}×32 B (256-bit)", "İkili Tanımlayıcı"),
        ("ORB",         t_orb,   f"{des_orb.shape[0]}×32 B (256-bit)", "Dedektör + İkili"),
        ("HOG",         t_hog,   f"{len(hog_vec):,} float32", "Şekil / Gradyan"),
        ("SIFT",        t_sift,  f"{des_sift.shape[0]}×512 B (128-D)", "Dedektör + Float"),
    ]

    for ad, ms, boyut, rol in kayitlar:
        print(f"  {ad:<12s} | Süre: {ms:6.2f} ms | Çıktı: {boyut:<22s} | Rol: {rol}")

    # Karşılaştırma Paneli: (1) Süre Grafiği + (2) Yetenek Isı Haritası
    fig, axes = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [1.0, 1.25]})
    fig.suptitle(
        "Hafta 9 - Ödev 9.6: FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram Karşılaştırması",
        fontsize=13,
        fontweight="bold",
    )

    # Sol: Süre Bar Grafiği
    adlar = [k[0] for k in kayitlar]
    sureler = [k[1] for k in kayitlar]
    renkler = ["#3182ce", "#38a169", "#805ad5", "#319795", "#2f855a", "#dd6b20", "#e53e3e"]
    barlar = axes[0].barh(adlar, sureler, color=renkler)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Medyan Çalışma Süresi (ms) — 384×288 px, 10 Tekrar", fontweight="bold")
    axes[0].set_title("Çalışma Hızı Kıyaslaması (Daha Kısa = Daha Hızlı)", fontweight="bold")
    axes[0].grid(axis="x", alpha=0.3)
    for bar, s in zip(barlar, sureler):
        axes[0].text(s + 0.15, bar.get_y() + bar.get_height() / 2, f"{s:.2f} ms", va="center", fontsize=9, fontweight="bold")
    axes[0].set_xlim(0, max(sureler) * 1.22)

    # Sağ: Kuramsal Özellik Skor Matrisi (1=Zayıf, 2=Orta, 3=Yüksek)
    kriterler = ["Hız", "Ölçek\nDeğişmez.", "Dönme\nDeğişmez.", "Işık\nDayanımı", "Ayırt\nEdicilik", "Bellek\nVerimi"]
    yontemler_mat = ["FAST", "BRIEF", "ORB", "HOG", "SIFT", "LBP", "Color Hist."]
    skorlar = np.array([
        [3, 1, 1, 1, 1, 3],  # FAST (yalnızca dedektör)
        [3, 1, 1, 2, 2, 3],  # BRIEF
        [3, 2, 3, 2, 2, 3],  # ORB
        [2, 1, 1, 3, 3, 1],  # HOG
        [1, 3, 3, 3, 3, 1],  # SIFT
        [3, 1, 2, 3, 2, 3],  # LBP
        [3, 3, 3, 1, 1, 3],  # Color Histogram
    ])
    etiket_map = {1: "Düşük", 2: "Orta", 3: "Yüksek"}

    im = axes[1].imshow(skorlar, cmap="YlGn", vmin=0.5, vmax=3.4, aspect="auto")
    axes[1].set_xticks(range(len(kriterler)))
    axes[1].set_xticklabels(kriterler, fontsize=9, fontweight="bold")
    axes[1].set_yticks(range(len(yontemler_mat)))
    axes[1].set_yticklabels(yontemler_mat, fontsize=10, fontweight="bold")
    axes[1].set_title("Kuramsal Yetenek ve Dayanıklılık Matrisi", fontweight="bold")

    for r in range(skorlar.shape[0]):
        for c in range(skorlar.shape[1]):
            v = skorlar[r, c]
            axes[1].text(
                c, r, etiket_map[v],
                ha="center", va="center",
                color="white" if v == 3 else "black",
                fontsize=9, fontweight="bold",
            )

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "oznitelik_karsilastirma_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Özet Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "oznitelik_karsilastirma_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 84 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.6: ÖZNİTELİK ÇIKARICILARI KARŞILAŞTIRMALI BENCHMARK RAPORU\n")
        f.write("=" * 84 + "\n\n")
        f.write(f"Test Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} px) | 10 Tekrarlı Medyan Süre\n\n")
        f.write(f"{'Yöntem':<14} | {'Süre (ms)':>10} | {'Çıktı / Boyut':<24} | {'Kategori'}\n")
        f.write("-" * 84 + "\n")
        for ad, ms, boyut, rol in kayitlar:
            f.write(f"{ad:<14} | {ms:10.2f} | {boyut:<24} | {rol}\n")
        f.write("=" * 84 + "\n")

    print(f"\n[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.6 benchmark tamamlandı.")


if __name__ == "__main__":
    main()
