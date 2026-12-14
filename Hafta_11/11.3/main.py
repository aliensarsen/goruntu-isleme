"""
Görüntü İşleme Dersi - Hafta 11 / Ödev 11.3
İki Öznitelik Vektörü Arasındaki Yakınlık / Benzerlik Ölçütleri

Görev:
  "İki öznitelik vektörünün birbirlerine yakınlığını ölçecek bir ölçütü yazıp
   gerçekleyiniz."

Özellikler:
  1. Saf NumPy ile sıfırdan 6 temel öznitelik vektörü yakınlık/mesafe ölçütü gerçeklenir:
       - Öklid Mesafesi (Euclidean / L2 Distance)
       - Manhattan Mesafesi (City-Block / L1 Distance)
       - Kosinüs Benzerliği (Cosine Similarity) & Kosinüs Mesafesi (1 - cos)
       - Ki-Kare Mesafesi (Chi-Square Distance)
       - Histogram Kesişimi (Histogram Intersection Similarity)
       - Bhattacharyya Mesafesi (Bhattacharyya Distance)
  2. Histogram tabanlı sıfırdan ölçütler OpenCV cv2.compareHist ile sayısal olarak doğrulanır.
  3. Aynı görüntüden 6 ROI üzerinde (aynı nesnenin kaydırılmış ve aydınlatması değiştirilmiş
     çiftleri dahil) Renk, LBP, HOG ve Birleşik vektörler için 6x6 benzerlik/mesafe matrisleri
     hesaplanır ve En Yakın Komşu (Top-1 Retrieval) doğruluğu ölçülür.

Yazar: aliensarsen
Tarih: 14 Aralık 2026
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
        os.path.join(os.getcwd(), "Hafta_11", "girdi", "ornek_resim.png"),
        os.path.join(os.getcwd(), "girdi", "ornek_resim.png"),
    ]
    for p in olasi:
        if os.path.exists(p):
            return p
    return None


# ==============================================================================
# SIFIRDAN GERÇEKLENEN 6 ÖZNİTELİK VEKTÖRÜ YAKINLIK / MESAFE ÖLÇÜTÜ (SAF NUMPY)
# ==============================================================================

def oklid_mesafesi(u, v):
    """L2 (Öklid) mesafesi: sqrt(sum((u_i - v_i)^2)). Küçük = daha yakın (0 = özdeş)."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    return float(np.sqrt(np.sum((u - v) ** 2)))


def manhattan_mesafesi(u, v):
    """L1 (Manhattan) mesafesi: sum(|u_i - v_i|). Küçük = daha yakın (0 = özdeş)."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    return float(np.sum(np.abs(u - v)))


def kosinus_benzerligi(u, v, eps=1e-12):
    """Kosinüs benzerliği: (u . v) / (||u|| * ||v||). Büyük = daha yakın (1 = aynı yön)."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    pay = float(np.dot(u, v))
    payda = float(np.sqrt(np.dot(u, u)) * np.sqrt(np.dot(v, v)))
    if payda < eps:
        return 0.0
    return float(np.clip(pay / payda, -1.0, 1.0))


def kosinus_mesafesi(u, v):
    """Kosinüs mesafesi: 1 - kosinus_benzerligi(u, v). Küçük = daha yakın (0 = özdeş)."""
    return 1.0 - kosinus_benzerligi(u, v)


def ki_kare_mesafesi(u, v, eps=1e-12):
    """Simetrik Ki-Kare mesafesi: 0.5 * sum((u_i - v_i)^2 / (u_i + v_i)). Histogramlar için ideal."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    payda = u + v
    maske = payda > eps
    return float(0.5 * np.sum(((u[maske] - v[maske]) ** 2) / payda[maske]))


def histogram_kesisimi(u, v):
    """Histogram kesişimi: sum(min(u_i, v_i)). L1-normalize histogramlarda [0, 1], 1 = özdeş."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    return float(np.sum(np.minimum(u, v)))


def bhattacharyya_mesafesi(u, v, eps=1e-12):
    """Bhattacharyya (Hellinger) mesafesi: sqrt(1 - sum(sqrt(p_i * q_i))). [0, 1], 0 = özdeş."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    p = u / (np.sum(u) + eps)
    q = v / (np.sum(v) + eps)
    bc = float(np.clip(np.sum(np.sqrt(np.maximum(p * q, 0.0))), 0.0, 1.0))
    return float(np.sqrt(max(0.0, 1.0 - bc)))


# ==============================================================================
# ÖZNİTELİK VEKTÖRÜ ÇIKARICILARI (RENK, UNIFORM LBP, HOG VE BİRLEŞİK)
# ==============================================================================

def uniform_lbp_lut():
    lut = np.full(256, 58, dtype=np.uint8)
    sira = 0
    for kod in range(256):
        bitler = [(kod >> i) & 1 for i in range(8)]
        if sum(bitler[i] != bitler[(i + 1) % 8] for i in range(8)) <= 2:
            lut[kod] = sira
            sira += 1
    return lut


ULBP_LUT = uniform_lbp_lut()


def renk_vektoru_cikar(roi_bgr):
    """48-B (16x3) L1-normalize RGB renk histogramı."""
    roi_rgb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2RGB)
    h = np.concatenate([cv2.calcHist([roi_rgb], [k], None, [16], [0, 256]).ravel() for k in range(3)])
    h = h.astype(np.float32)
    return h / (h.sum() + 1e-12)


def lbp_vektoru_cikar(roi_bgr):
    """59-B L1-normalize Uniform LBP histogramı (64x64 kanonik pencere)."""
    gri = cv2.resize(cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY), (64, 64), interpolation=cv2.INTER_AREA)
    g = np.pad(gri, 1, mode="edge")
    m = g[1:-1, 1:-1]
    komsular = [
        g[0:-2, 0:-2], g[0:-2, 1:-1], g[0:-2, 2:], g[1:-1, 2:],
        g[2:, 2:], g[2:, 1:-1], g[2:, 0:-2], g[1:-1, 0:-2],
    ]
    lbp = np.zeros_like(m, dtype=np.uint8)
    for i, k in enumerate(komsular):
        lbp |= ((k >= m).astype(np.uint8) << i)
    ulbp = ULBP_LUT[lbp]
    h = np.bincount(ulbp.ravel(), minlength=59).astype(np.float32)
    return h / (h.sum() + 1e-12)


def hog_vektoru_cikar(roi_bgr, hucre=8, blok=2, sele=9):
    """64x64 üzerinde L2-normalize 1.764-B HOG vektörü."""
    img = cv2.resize(cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY), (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
    gx = np.zeros_like(img)
    gy = np.zeros_like(img)
    gx[:, 1:-1] = img[:, 2:] - img[:, :-2]
    gy[1:-1, :] = img[2:, :] - img[:-2, :]
    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx))) % 180.0

    ny, nx = 64 // hucre, 64 // hucre
    sgen = 180.0 / sele
    pos = ang / sgen - 0.5
    alt = np.floor(pos).astype(np.int32)
    wu = pos - alt
    wa = 1.0 - wu
    s1, s2 = alt % sele, (alt + 1) % sele

    s1b = s1.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    s2b = s2.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w1b = (mag * wa).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w2b = (mag * wu).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)

    ch = np.zeros((ny, nx, sele), dtype=np.float32)
    for b in range(sele):
        ch[:, :, b] = np.sum(np.where(s1b == b, w1b, 0.0), axis=(2, 3)) + np.sum(np.where(s2b == b, w2b, 0.0), axis=(2, 3))

    nby, nbx = ny - blok + 1, nx - blok + 1
    eps = 1e-5
    bloklar = []
    for by in range(nby):
        for bx in range(nbx):
            v = ch[by : by + blok, bx : bx + blok, :].ravel()
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            v = np.minimum(v, 0.2)
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            bloklar.append(v)
    vec = np.concatenate(bloklar, axis=0).astype(np.float32)
    return vec / (np.linalg.norm(vec) + 1e-12)


def birlesik_vektor_cikar(v_renk, v_lbp, v_hog):
    """Her modaliteyi ayrı ayrı L2 normalize ederek dengeli birleştirir."""
    r = v_renk / (np.linalg.norm(v_renk) + 1e-12)
    l = v_lbp / (np.linalg.norm(v_lbp) + 1e-12)
    h = v_hog / (np.linalg.norm(v_hog) + 1e-12)
    birlesik = np.concatenate([r, l, h], axis=0).astype(np.float32)
    return birlesik / (np.linalg.norm(birlesik) + 1e-12)


def matris_hesapla(vektorler, olcut_fn):
    n = len(vektorler)
    M = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            M[i, j] = olcut_fn(vektorler[i], vektorler[j])
    return M


def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    girdi_yol = girdi_yolunu_bul()
    if girdi_yol is None:
        print("[HATA] Girdi resmi bulunamadı!")
        sys.exit(1)

    bgr = cv2.imread(girdi_yol)
    h, w = bgr.shape[:2]

    print("=" * 82)
    print("  Ödev 11.3: İki Öznitelik Vektörü Yakınlık ve Benzerlik Ölçütleri")
    print("=" * 82)

    # 6 test ROI'si: 2 adet eşleşen çift (Lamba-1/Lamba-2, Büst-1/Büst-2 parlaklık değişimli)
    # ve 2 adet tamamen farklı nesne (Klasörler, Poster)
    lamba_1 = bgr[92:182, 218:298]
    lamba_2 = bgr[97:187, 223:303]  # 5 px kaydırılmış aynı lamba
    bust_1 = bgr[140:240, 138:218]
    bust_2 = np.clip(bgr[144:244, 142:222].astype(np.float32) * 1.15 + 12, 0, 255).astype(np.uint8)  # 4 px kayık + parlak
    klasorler = bgr[48:104, 42:118]
    poster = bgr[38:122, 316:382]

    etiketler = [
        "Lamba-1",
        "Lamba-2 (Kayık)",
        "Büst-1",
        "Büst-2 (+Parlak)",
        "Klasörler",
        "Poster",
    ]
    siniflar = ["Lamba", "Lamba", "Büst", "Büst", "Klasör", "Poster"]
    roiler = [lamba_1, lamba_2, bust_1, bust_2, klasorler, poster]

    renk_veks = [renk_vektoru_cikar(r) for r in roiler]
    lbp_veks = [lbp_vektoru_cikar(r) for r in roiler]
    hog_veks = [hog_vektoru_cikar(r) for r in roiler]
    birlesik_veks = [birlesik_vektor_cikar(r, l, g) for r, l, g in zip(renk_veks, lbp_veks, hog_veks)]

    # 1. OpenCV cv2.compareHist Doğrulaması (Histogram Kesişimi, Bhattacharyya, Ki-Kare)
    p = renk_veks[0].astype(np.float32)
    q = renk_veks[2].astype(np.float32)
    fark_kesisim = abs(histogram_kesisimi(p, q) - cv2.compareHist(p, q, cv2.HISTCMP_INTERSECT))
    fark_bhat = abs(bhattacharyya_mesafesi(p, q) - cv2.compareHist(p, q, cv2.HISTCMP_BHATTACHARYYA))
    # OpenCV HISTCMP_CHISQR_ALT = 2 * sum((p-q)^2 / (p+q)) = 4 * simetrik_ki_kare
    fark_kikare = abs(4.0 * ki_kare_mesafesi(p, q) - cv2.compareHist(p, q, cv2.HISTCMP_CHISQR_ALT))

    print("[DOĞRULAMA] Saf NumPy vs OpenCV cv2.compareHist Mutlak Farklar:")
    print(f"  - Histogram Kesişimi : {fark_kesisim:.2e}")
    print(f"  - Bhattacharyya      : {fark_bhat:.2e}")
    print(f"  - Ki-Kare (4x alt)   : {fark_kikare:.2e}")

    # 2. Çiftler bazında 6 ölçütün karşılaştırmalı hesabı (Renk + LBP + Birleşik üzerinde)
    test_ciftleri = [
        ("Aynı Nesne (Lamba-1 vs Lamba-2)", 0, 1),
        ("Aynı Nesne+Işık (Büst-1 vs Büst-2)", 2, 3),
        ("Farklı Nesne (Lamba-1 vs Büst-1)", 0, 2),
        ("Farklı Nesne (Lamba-1 vs Klasörler)", 0, 4),
        ("Farklı Nesne (Büst-1 vs Poster)", 2, 5),
    ]

    print("\n[KARŞILAŞTIRMA] Renk Histogramı (48-B L1) Üzerinde 6 Ölçüt:")
    print(f"{'Çift':<37} {'Öklid↓':>8} {'Manh.↓':>8} {'Kosinüs↑':>9} {'Ki-Kare↓':>9} {'Kesişim↑':>9} {'Bhatt.↓':>8}")
    print("-" * 92)
    cift_tablosu = []
    for aciklama, i, j in test_ciftleri:
        u, v = renk_veks[i], renk_veks[j]
        satir = (
            aciklama,
            oklid_mesafesi(u, v),
            manhattan_mesafesi(u, v),
            kosinus_benzerligi(u, v),
            ki_kare_mesafesi(u, v),
            histogram_kesisimi(u, v),
            bhattacharyya_mesafesi(u, v),
        )
        cift_tablosu.append(satir)
        print(
            f"{satir[0]:<37} {satir[1]:8.4f} {satir[2]:8.4f} {satir[3]:9.4f} "
            f"{satir[4]:9.4f} {satir[5]:9.4f} {satir[6]:8.4f}"
        )

    # 3. 6x6 Benzerlik / Mesafe Matrisleri
    M_renk_bhat = matris_hesapla(renk_veks, bhattacharyya_mesafesi)
    M_lbp_kikare = matris_hesapla(lbp_veks, ki_kare_mesafesi)
    M_hog_cos = matris_hesapla(hog_veks, kosinus_benzerligi)
    M_birlesik_cos = matris_hesapla(birlesik_veks, kosinus_benzerligi)

    # 4. Top-1 En Yakın Komşu Eşleştirme Başarısı (Eşli 4 sorgu: Lamba-1, Lamba-2, Büst-1, Büst-2)
    def top1_dogruluk(M, buyuk_iyi=True):
        dogru = 0
        sorgular = [0, 1, 2, 3]
        detay = []
        for idx in sorgular:
            satir = M[idx].copy()
            satir[idx] = -1e9 if buyuk_iyi else 1e9
            en_yakin = int(np.argmax(satir) if buyuk_iyi else np.argmin(satir))
            eslesti = siniflar[en_yakin] == siniflar[idx]
            dogru += int(eslesti)
            detay.append((etiketler[idx], etiketler[en_yakin], satir[en_yakin], eslesti))
        return dogru, len(sorgular), detay

    t1_renk = top1_dogruluk(M_renk_bhat, buyuk_iyi=False)
    t1_lbp = top1_dogruluk(M_lbp_kikare, buyuk_iyi=False)
    t1_hog = top1_dogruluk(M_hog_cos, buyuk_iyi=True)
    t1_birlesik = top1_dogruluk(M_birlesik_cos, buyuk_iyi=True)

    print("\n[TOP-1 EN YAKIN KOMŞU BAŞARISI (Lamba ve Büst Çiftleri)]:")
    print(f"  - Renk (Bhattacharyya)  : {t1_renk[0]}/{t1_renk[1]} (%{100*t1_renk[0]/t1_renk[1]:.0f})")
    print(f"  - LBP  (Ki-Kare)        : {t1_lbp[0]}/{t1_lbp[1]} (%{100*t1_lbp[0]/t1_lbp[1]:.0f})")
    print(f"  - HOG  (Kosinüs)        : {t1_hog[0]}/{t1_hog[1]} (%{100*t1_hog[0]/t1_hog[1]:.0f})")
    print(f"  - Birleşik (Kosinüs)    : {t1_birlesik[0]}/{t1_birlesik[1]} (%{100*t1_birlesik[0]/t1_birlesik[1]:.0f})")

    # 5. Hız Ölçümü (10.000 çift karşılaştırma, 128-B rastgele normalize vektör)
    rng = np.random.default_rng(42)
    a = rng.random(128)
    b = rng.random(128)
    a /= a.sum()
    b /= b.sum()
    olcutler = [
        ("Öklid (L2)", oklid_mesafesi),
        ("Manhattan (L1)", manhattan_mesafesi),
        ("Kosinüs Benzerliği", kosinus_benzerligi),
        ("Ki-Kare (Chi-Square)", ki_kare_mesafesi),
        ("Histogram Kesişimi", histogram_kesisimi),
        ("Bhattacharyya", bhattacharyya_mesafesi),
    ]
    hizlar = []
    for ad, fn in olcutler:
        t0 = time.perf_counter()
        for _ in range(5000):
            fn(a, b)
        us = (time.perf_counter() - t0) * 1e6 / 5000.0
        hizlar.append((ad, us))

    # Görselleştirme Paneli: Üstte 6 ROI önizleme, altta 2x2 ısı haritası (6x6 matrisler)
    fig = plt.figure(figsize=(15.5, 11.5))
    fig.suptitle(
        "Hafta 11 - Ödev 11.3: Öznitelik Vektörü Yakınlık Ölçütleri ve 6×6 Mesafe/Benzerlik Matrisleri",
        fontsize=14,
        fontweight="bold",
    )
    gs = fig.add_gridspec(3, 6, height_ratios=[0.65, 1.25, 1.25], hspace=0.45, wspace=0.35)

    for idx, (roi, etiket) in enumerate(zip(roiler, etiketler)):
        ax = fig.add_subplot(gs[0, idx])
        ax.imshow(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
        ax.set_title(f"{idx+1}. {etiket}", fontsize=9, fontweight="bold")
        ax.axis("off")

    def isi_haritasi_ciz(ax, M, baslik, cmap, fmt="{:.2f}", vmin=None, vmax=None):
        im = ax.imshow(M, cmap=cmap, vmin=vmin, vmax=vmax)
        ax.set_title(baslik, fontsize=10.5, fontweight="bold")
        ax.set_xticks(range(6))
        ax.set_yticks(range(6))
        ax.set_xticklabels(etiketler, rotation=28, ha="right", fontsize=8)
        ax.set_yticklabels(etiketler, fontsize=8)
        orta = (M.min() + M.max()) / 2.0
        for i in range(6):
            for j in range(6):
                deger = M[i, j]
                renk = "white" if (cmap.endswith("_r") and deger < orta) or (not cmap.endswith("_r") and deger < orta) else "black"
                if cmap == "YlGnBu_r":
                    renk = "white" if deger < orta else "black"
                elif cmap == "viridis":
                    renk = "white" if deger < orta else "black"
                ax.text(j, i, fmt.format(deger), ha="center", va="center", color=renk, fontsize=8, fontweight="bold")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    isi_haritasi_ciz(
        fig.add_subplot(gs[1, :3]), M_renk_bhat,
        f"Renk Histogramı (48-B) — Bhattacharyya Mesafesi ↓ (Top-1: {t1_renk[0]}/{t1_renk[1]})",
        "YlGnBu_r", vmin=0.0, vmax=1.0
    )
    isi_haritasi_ciz(
        fig.add_subplot(gs[1, 3:]), M_lbp_kikare,
        f"Uniform LBP (59-B) — Ki-Kare (χ²) Mesafesi ↓ (Top-1: {t1_lbp[0]}/{t1_lbp[1]})",
        "YlGnBu_r", vmin=0.0, vmax=float(M_lbp_kikare.max())
    )
    isi_haritasi_ciz(
        fig.add_subplot(gs[2, :3]), M_hog_cos,
        f"HOG (1.764-B) — Kosinüs Benzerliği ↑ (Top-1: {t1_hog[0]}/{t1_hog[1]})",
        "viridis", vmin=0.0, vmax=1.0
    )
    isi_haritasi_ciz(
        fig.add_subplot(gs[2, 3:]), M_birlesik_cos,
        f"Birleşik Vektör (1.871-B) — Kosinüs Benzerliği ↑ (Top-1: {t1_birlesik[0]}/{t1_birlesik[1]})",
        "viridis", vmin=0.0, vmax=1.0
    )

    panel_yol = os.path.join(cikti_dizini, "vektor_yakinlik_matrisleri.png")
    plt.savefig(panel_yol, dpi=130, bbox_inches="tight")
    plt.close()

    # Sayısal Rapor
    rapor_yol = os.path.join(cikti_dizini, "yakinlik_olcutleri_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 94 + "\n")
        f.write("HAFTA 11 - ÖDEV 11.3: İKİ ÖZNİTELİK VEKTÖRÜ YAKINLIK ÖLÇÜTLERİ RAPORU\n")
        f.write("=" * 94 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n\n")

        f.write("1. OPENCV cv2.compareHist DOĞRULAMASI (Saf NumPy vs OpenCV Mutlak Hata):\n")
        f.write(f"   - Histogram Kesişimi : {fark_kesisim:.3e}\n")
        f.write(f"   - Bhattacharyya      : {fark_bhat:.3e}\n")
        f.write(f"   - Ki-Kare (4x alt)   : {fark_kikare:.3e}\n\n")

        f.write("2. SEÇİLİ ROI ÇİFTLERİ İÇİN 6 ÖLÇÜT KARŞILAŞTIRMASI (48-B RGB Histogramı):\n")
        f.write(f"{'Çift':<37} {'Öklid↓':>8} {'Manh.↓':>8} {'Kosinüs↑':>9} {'Ki-Kare↓':>9} {'Kesişim↑':>9} {'Bhatt.↓':>8}\n")
        f.write("-" * 94 + "\n")
        for s in cift_tablosu:
            f.write(f"{s[0]:<37} {s[1]:8.4f} {s[2]:8.4f} {s[3]:9.4f} {s[4]:9.4f} {s[5]:9.4f} {s[6]:8.4f}\n")

        f.write("\n3. TOP-1 EN YAKIN KOMŞU EŞLEŞTİRME SONUÇLARI:\n")
        for baslik, res in [
            ("Renk (Bhattacharyya↓)", t1_renk),
            ("LBP  (Ki-Kare↓)", t1_lbp),
            ("HOG  (Kosinüs↑)", t1_hog),
            ("Birleşik (Kosinüs↑)", t1_birlesik),
        ]:
            f.write(f"   {baslik:<24}: {res[0]}/{res[1]} (%{100*res[0]/res[1]:.0f})\n")
            for sorgu, bulunan, skor, ok in res[2]:
                durum = "DOĞRU" if ok else "YANLIŞ"
                f.write(f"     - {sorgu:<18} -> {bulunan:<18} (skor={skor:.4f}) [{durum}]\n")

        f.write("\n4. HIZ ÖLÇÜMÜ (128-B Vektör, 5.000 Tekrar Ortalaması):\n")
        for ad, us in hizlar:
            f.write(f"   - {ad:<24}: {us:6.2f} µs/karşılaştırma\n")

        f.write("\n5. HANGİ ÖLÇÜT NE ZAMAN TERCİH EDİLMELİ?\n")
        f.write("   - Öklid (L2)         : Genel amaçlı, L2-normalize sürekli vektörlerde (HOG, CNN).\n")
        f.write("   - Manhattan (L1)     : Aykırı değerlere (outlier) L2'den daha dayanıklı.\n")
        f.write("   - Kosinüs Benzerliği : Vektör büyüklüğünden bağımsız açı ölçümü; yüksek boyutlu HOG\n")
        f.write("                          ve birleşik vektörlerde en kararlı sonuçları verir.\n")
        f.write("   - Ki-Kare (χ²)       : LBP ve renk histogramlarında düşük olasılıklı sele farklarını\n")
        f.write("                          ağırlıklandırarak ince doku ayrımlarını güçlendirir.\n")
        f.write("   - Histogram Kesişimi : Hızlı ve kısmi örtüşmeye (occlusion) dayanıklıdır.\n")
        f.write("   - Bhattacharyya      : İki olasılık dağılımı arasındaki istatistiksel örtüşmeyi\n")
        f.write("                          [0, 1] aralığında kararlı biçimde ölçer (MeanShift/CamShift).\n")
        f.write("=" * 94 + "\n")

    print(f"\n[KAYDEDİLDİ] Panel : {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor : {rapor_yol}")
    print("[BAŞARILI] Ödev 11.3 tamamlandı.")


if __name__ == "__main__":
    main()
