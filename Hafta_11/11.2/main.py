"""
Görüntü İşleme Dersi - Hafta 11 / Ödev 11.2
ROI LBP Histogramı, HOG ve Diğer Özniteliklerin Vektörleştirilmesi

Görev:
  "Resmin belli bir bölgesinde (ROI - Region of Interest) elde edilen LBP
   histogramını, HoG ve diğer öznitelikleri birer öznitelik vektörü haline getiriniz."

Özellikler:
  Her ROI standart 64x64 kanonik pencereye ölçeklenerek tüm bölgelerden
  sabit boyutlu, sınıflandırıcı ve benzerlik ölçümüne hazır öznitelik vektörleri üretilir:
    1. Uniform LBP Histogram Vektörü (P=8, R=1):
       - Global 59-seleli + 2x2 uzamsal ızgara (4 x 59 = 236 boyut) -> Toplam 295 boyut
    2. HOG Öznitelik Vektörü (Dalal & Triggs, sıfırdan):
       - 64x64 üzerinde 8x8 hücre, 9 yön selesi, 2x2 blok (L2-Hys) -> 7x7x2x2x9 = 1.764 boyut
    3. SIFT Havuzlanmış (Pooled) Öznitelik Vektörü:
       - ROI içi SIFT tanımlayıcılarının Ortalama (128) + Std (128) havuzlaması -> 256 boyut
    4. ORB İkili Bit-Yoğunluğu Vektörü:
       - ROI içi 256-bit rBRIEF tanımlayıcılarının bit-bazlı ortalaması -> 256 boyut
    5. İstatistiksel + Kenar Yoğunluğu + Hu Momentleri Şekil Vektörü:
       - Ortalama, std, çarpıklık, basıklık, Shannon entropisi, Canny kenar oranı + 7 log-Hu -> 13 boyut
    6. Birleşik (Fused) Süper Öznitelik Vektörü:
       - L2-normalize [RGB(48) | LBP(295) | HOG(1764) | İstat+Hu(13)] = 2.120 boyut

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


def l2_normalize(v):
    norm = float(np.linalg.norm(v))
    return (v / (norm + 1e-12)).astype(np.float32)


def uniform_lbp_lut_olustur():
    """256 adet 8-bit LBP kodunu 59 Uniform LBP selesine (0..57 uniform, 58 non-uniform) eşler."""
    lut = np.full(256, 58, dtype=np.uint8)
    sira = 0
    for kod in range(256):
        bitler = [(kod >> i) & 1 for i in range(8)]
        gecis = sum(bitler[i] != bitler[(i + 1) % 8] for i in range(8))
        if gecis <= 2:
            lut[kod] = sira
            sira += 1
    return lut


UNIFORM_LUT = uniform_lbp_lut_olustur()


def lbp_haritasi_hesapla(gri):
    """P=8, R=1 temel LBP kodu (0..255) ve 59-seleli Uniform LBP haritasını üretir."""
    g = np.pad(gri, 1, mode="edge")
    merkez = g[1:-1, 1:-1]
    komsular = [
        g[0:-2, 0:-2], g[0:-2, 1:-1], g[0:-2, 2:],
        g[1:-1, 2:],   g[2:,   2:],   g[2:,   1:-1],
        g[2:,   0:-2], g[1:-1, 0:-2],
    ]
    lbp = np.zeros_like(merkez, dtype=np.uint8)
    for i, komsu in enumerate(komsular):
        lbp |= ((komsu >= merkez).astype(np.uint8) << i)
    ulbp = UNIFORM_LUT[lbp]
    return lbp, ulbp


def roi_lbp_vektoru(roi_gri_64):
    """
    Global 59-sele + 2x2 uzamsal ızgara (4 x 59 = 236) -> 295 boyutlu
    L2-normalize Uniform LBP öznitelik vektörü çıkarır.
    """
    _, ulbp = lbp_haritasi_hesapla(roi_gri_64)
    h, w = ulbp.shape

    parcalar = []
    # Global 59-seleli histogram
    h_global = np.bincount(ulbp.ravel(), minlength=59).astype(np.float32)
    parcalar.append(h_global / (h_global.sum() + 1e-12))

    # 2x2 uzamsal blok histogramları (konumsal doku bilgisi için)
    hy, hx = h // 2, w // 2
    for ry in range(2):
        for rx in range(2):
            blok = ulbp[ry * hy : (ry + 1) * hy, rx * hx : (rx + 1) * hx]
            hb = np.bincount(blok.ravel(), minlength=59).astype(np.float32)
            parcalar.append(hb / (hb.sum() + 1e-12))

    vektor = l2_normalize(np.concatenate(parcalar, axis=0))
    return vektor, ulbp


def roi_hog_vektoru(roi_gri_64, hucre=8, blok=2, sele=9):
    """
    Sıfırdan Dalal & Triggs HOG (64x64 -> 8x8 hücre, 7x7 blok, 2x2x9 = 36/blok -> 1.764 boyut).
    """
    img = roi_gri_64.astype(np.float32)
    h, w = img.shape
    gx = np.zeros_like(img)
    gy = np.zeros_like(img)
    gx[:, 1:-1] = img[:, 2:] - img[:, :-2]
    gy[1:-1, :] = img[2:, :] - img[:-2, :]

    buyukluk = np.hypot(gx, gy)
    aci = (np.degrees(np.arctan2(gy, gx))) % 180.0

    ny, nx = h // hucre, w // hucre
    sele_gen = 180.0 / sele
    konum = aci / sele_gen - 0.5
    alt = np.floor(konum).astype(np.int32)
    w_ust = konum - alt
    w_alt = 1.0 - w_ust
    s1 = alt % sele
    s2 = (alt + 1) % sele

    s1_b = s1.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    s2_b = s2.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w1_b = (buyukluk * w_alt).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w2_b = (buyukluk * w_ust).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)

    hucre_hist = np.zeros((ny, nx, sele), dtype=np.float32)
    for b in range(sele):
        hucre_hist[:, :, b] = (
            np.sum(np.where(s1_b == b, w1_b, 0.0), axis=(2, 3))
            + np.sum(np.where(s2_b == b, w2_b, 0.0), axis=(2, 3))
        )

    nby, nbx = ny - blok + 1, nx - blok + 1
    eps = 1e-5
    bloklar = np.zeros((nby, nbx, blok * blok * sele), dtype=np.float32)
    for by in range(nby):
        for bx in range(nbx):
            v = hucre_hist[by : by + blok, bx : bx + blok, :].ravel()
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            v = np.minimum(v, 0.2)
            v = v / np.sqrt(np.sum(v ** 2) + eps ** 2)
            bloklar[by, bx] = v

    hog_vec = l2_normalize(bloklar.ravel())
    return hog_vec, hucre_hist


def hog_gorsel_ciz(hucre_hist, hucre=8, olcek=3):
    ny, nx, sele = hucre_hist.shape
    cpx = hucre * olcek
    tuval = np.zeros((ny * cpx, nx * cpx), dtype=np.float32)
    yaricap = cpx * 0.44
    sele_gen = 180.0 / sele
    ust = float(np.percentile(hucre_hist, 98.5)) + 1e-5
    for cy in range(ny):
        my = int((cy + 0.5) * cpx)
        for cx in range(nx):
            mx = int((cx + 0.5) * cpx)
            for b in range(sele):
                s = min(hucre_hist[cy, cx, b] / ust, 1.0)
                if s < 0.08:
                    continue
                rad = np.radians((b + 0.5) * sele_gen + 90.0)
                dx = int(round(np.cos(rad) * yaricap))
                dy = int(round(np.sin(rad) * yaricap))
                cv2.line(tuval, (mx - dx, my - dy), (mx + dx, my + dy), float(s), 1, cv2.LINE_AA)
    return np.clip(tuval * 255.0, 0, 255).astype(np.uint8)


def roi_sift_havuz_vektoru(roi_gri):
    """ROI içi SIFT anahtar noktalarının (Ortalama 128 + Std 128 = 256-B) havuz vektörü."""
    sift = cv2.SIFT_create(contrastThreshold=0.02, edgeThreshold=15)
    kp, desc = sift.detectAndCompute(roi_gri, None)
    if desc is None or len(desc) == 0:
        return np.zeros(256, dtype=np.float32), 0
    ort = desc.mean(axis=0)
    std = desc.std(axis=0)
    return l2_normalize(np.concatenate([ort, std], axis=0)), len(kp)


def roi_orb_bit_vektoru(roi_gri):
    """ROI içi ORB 256-bit rBRIEF tanımlayıcılarını bit-yoğunluğu vektörüne (256-B) dönüştürür."""
    orb = cv2.ORB_create(nfeatures=200, edgeThreshold=7, patchSize=15, fastThreshold=10)
    kp, desc = orb.detectAndCompute(roi_gri, None)
    if desc is None or len(desc) == 0:
        return np.zeros(256, dtype=np.float32), 0
    bitler = np.unpackbits(desc, axis=1).astype(np.float32)  # (N, 256)
    return l2_normalize(bitler.mean(axis=0)), len(kp)


def roi_istatistik_hu_vektoru(roi_gri_64):
    """
    1. ve yüksek dereceden parlaklık istatistikleri (ortalama, std, çarpıklık, basıklık,
    Shannon entropisi), Canny kenar yoğunluğu ve 7 log-ölçekli Hu momenti -> 13 boyutlu vektör.
    """
    x = roi_gri_64.astype(np.float64) / 255.0
    ort = float(x.mean())
    std = float(x.std())
    z = (x - ort) / (std + 1e-8)
    carpiklik = float(np.mean(z ** 3))
    basiklik = float(np.mean(z ** 4) - 3.0)

    hist = np.bincount(roi_gri_64.ravel(), minlength=256).astype(np.float64)
    p = hist / (hist.sum() + 1e-12)
    p_poz = p[p > 0]
    entropi = float(-np.sum(p_poz * np.log2(p_poz))) / 8.0  # [0, 1] normalize

    kenar = cv2.Canny(roi_gri_64, 60, 140)
    kenar_orani = float(np.mean(kenar > 0))

    momentler = cv2.moments(roi_gri_64)
    hu = cv2.HuMoments(momentler).ravel()
    hu_log = [-np.sign(h) * np.log10(abs(h) + 1e-12) / 10.0 for h in hu]

    ham = np.array([ort, std, carpiklik / 5.0, basiklik / 10.0, entropi, kenar_orani] + hu_log, dtype=np.float32)
    return l2_normalize(ham), {"entropi_bit": entropi * 8.0, "kenar_orani": kenar_orani}


def roi_rgb_48_vektoru(roi_bgr):
    roi_rgb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2RGB)
    parcalar = [cv2.calcHist([roi_rgb], [k], None, [16], [0, 256]).ravel() for k in range(3)]
    return l2_normalize(np.concatenate(parcalar, axis=0).astype(np.float32))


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

    print("=" * 80)
    print("  Ödev 11.2: ROI LBP, HOG ve Diğer Özniteliklerin Vektörleştirilmesi")
    print("=" * 80)

    roiler = [
        ("ROI-1: Turuncu Lamba", (215, 92, 88, 96)),
        ("ROI-2: Beyaz Büst", (136, 138, 84, 108)),
        ("ROI-3: Mavi Klasörler", (42, 48, 76, 56)),
        ("ROI-4: Arka Poster", (316, 38, 66, 84)),
    ]

    sonuclar = []
    vektor_kayit = {}

    for ad, (x, y, rw, rh) in roiler:
        roi_bgr = bgr[y : y + rh, x : x + rw]
        roi_gri = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY)
        roi_gri_64 = cv2.resize(roi_gri, (64, 64), interpolation=cv2.INTER_AREA)

        t0 = time.perf_counter()
        v_lbp, ulbp_harita = roi_lbp_vektoru(roi_gri_64)
        t_lbp = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        v_hog, hucre_hist = roi_hog_vektoru(roi_gri_64)
        t_hog = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        v_sift, n_sift = roi_sift_havuz_vektoru(roi_gri)
        t_sift = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        v_orb, n_orb = roi_orb_bit_vektoru(roi_gri)
        t_orb = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        v_stat, stat_bilgi = roi_istatistik_hu_vektoru(roi_gri_64)
        t_stat = (time.perf_counter() - t0) * 1000.0

        v_rgb = roi_rgb_48_vektoru(roi_bgr)
        v_birlesik = l2_normalize(np.concatenate([v_rgb, v_lbp, v_hog, v_stat], axis=0))

        hog_gorsel = hog_gorsel_ciz(hucre_hist, hucre=8, olcek=3)
        etiket = ad.split(":")[0]
        vektor_kayit[f"{etiket}_lbp"] = v_lbp
        vektor_kayit[f"{etiket}_hog"] = v_hog
        vektor_kayit[f"{etiket}_sift"] = v_sift
        vektor_kayit[f"{etiket}_orb"] = v_orb
        vektor_kayit[f"{etiket}_stat_hu"] = v_stat
        vektor_kayit[f"{etiket}_birlesik"] = v_birlesik

        sonuclar.append({
            "ad": ad,
            "kutu": (x, y, rw, rh),
            "roi_rgb": cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2RGB),
            "ulbp": ulbp_harita,
            "hog_gorsel": hog_gorsel,
            "v_lbp": v_lbp,
            "v_hog": v_hog,
            "v_sift": v_sift,
            "v_orb": v_orb,
            "v_stat": v_stat,
            "v_birlesik": v_birlesik,
            "n_sift": n_sift,
            "n_orb": n_orb,
            "stat_bilgi": stat_bilgi,
            "sureler": (t_lbp, t_hog, t_sift, t_orb, t_stat),
        })

        print(
            f"  {ad:<24} | LBP:{len(v_lbp)} ({t_lbp:.2f}ms) | HOG:{len(v_hog)} ({t_hog:.2f}ms) | "
            f"SIFT:{len(v_sift)} (kp={n_sift:2d}) | ORB:{len(v_orb)} (kp={n_orb:2d}) | "
            f"İstat+Hu:{len(v_stat)} | Birleşik:{len(v_birlesik)}"
        )

    npz_yol = os.path.join(cikti_dizini, "roi_coklu_oznitelik_vektorleri.npz")
    np.savez(npz_yol, **vektor_kayit)

    # 4 satır (her ROI) x 5 sütun (ROI, Uniform LBP, HOG Glyph, LBP Histogramı, HOG Öznitelik Profili)
    fig, axes = plt.subplots(4, 5, figsize=(17, 11.5))
    fig.suptitle(
        "Hafta 11 - Ödev 11.2: ROI Çoklu Öznitelik Vektörleri (LBP, HOG, SIFT, ORB, İstatistik + Hu)",
        fontsize=14,
        fontweight="bold",
    )

    sutun_basliklari = [
        "ROI Görüntüsü",
        "Uniform LBP Haritası (64×64)",
        "HOG Yön Çizimleri (8×8 Hücre)",
        "Global Uniform LBP Vektörü (59-B)",
        "HOG Vektör Profili (İlk 180 Eleman)",
    ]
    for col, baslik in enumerate(sutun_basliklari):
        axes[0, col].set_title(baslik, fontsize=10, fontweight="bold")

    for row, s in enumerate(sonuclar):
        axes[row, 0].imshow(s["roi_rgb"])
        axes[row, 0].set_ylabel(s["ad"], fontsize=9.5, fontweight="bold")
        axes[row, 0].set_xticks([])
        axes[row, 0].set_yticks([])

        axes[row, 1].imshow(s["ulbp"], cmap="turbo", vmin=0, vmax=58)
        axes[row, 1].axis("off")

        axes[row, 2].imshow(s["hog_gorsel"], cmap="inferno")
        axes[row, 2].axis("off")

        axes[row, 3].bar(np.arange(59), s["v_lbp"][:59], color="#2a9d8f", width=0.85)
        axes[row, 3].set_xlim(-1, 59)
        axes[row, 3].grid(axis="y", alpha=0.25)
        axes[row, 3].tick_params(labelsize=8)

        axes[row, 4].plot(np.arange(180), s["v_hog"][:180], color="#e76f51", linewidth=1.0)
        axes[row, 4].fill_between(np.arange(180), s["v_hog"][:180], color="#e76f51", alpha=0.25)
        axes[row, 4].set_xlim(0, 180)
        axes[row, 4].grid(axis="y", alpha=0.25)
        axes[row, 4].tick_params(labelsize=8)
        axes[row, 4].text(
            0.98, 0.88,
            f"SIFT kp={s['n_sift']} | ORB kp={s['n_orb']}\nEntropi={s['stat_bilgi']['entropi_bit']:.2f} bit",
            transform=axes[row, 4].transAxes,
            ha="right", va="top", fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", alpha=0.85),
        )

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    panel_yol = os.path.join(cikti_dizini, "roi_coklu_oznitelik_paneli.png")
    plt.savefig(panel_yol, dpi=130)
    plt.close()

    # Ayrıntılı Rapor
    rapor_yol = os.path.join(cikti_dizini, "roi_oznitelik_vektorleri_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 88 + "\n")
        f.write("HAFTA 11 - ÖDEV 11.2: ROI LBP, HOG VE DİĞER ÖZNİTELİK VEKTÖRLERİ RAPORU\n")
        f.write("=" * 88 + "\n\n")
        f.write(f"Girdi Görüntüsü    : {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write("Kanonik ROI Boyutu : 64x64 piksel (tüm ROI'lerden sabit boyutlu vektör garantisi)\n\n")

        f.write("ÖZNİTELİK VEKTÖR MİMARİSİ:\n")
        f.write("  1. Uniform LBP (Global + 2x2 Izgara) :   295 boyut (59 + 4*59, L2-normalize)\n")
        f.write("  2. HOG (8x8 hücre, 2x2 blok, 9 yön)  : 1.764 boyut (7*7*2*2*9, L2-Hys + L2)\n")
        f.write("  3. SIFT Havuzlama (Ort + Std)        :   256 boyut (128 + 128, L2-normalize)\n")
        f.write("  4. ORB Bit-Yoğunluğu                 :   256 boyut (256-bit rBRIEF ortalaması)\n")
        f.write("  5. İstatistik + Kenar + 7 Hu Momenti :    13 boyut (L2-normalize)\n")
        f.write("  6. Birleşik Süper Vektör             : 2.120 boyut [RGB(48)|LBP(295)|HOG(1764)|İst(13)]\n\n")

        f.write(
            f"{'ROI Adı':<22} {'LBP(ms)':>8} {'HOG(ms)':>8} {'SIFT kp':>8} "
            f"{'ORB kp':>7} {'Entropi':>8} {'Kenar%':>8} {'||v||2':>7}\n"
        )
        f.write("-" * 88 + "\n")
        for s in sonuclar:
            t_lbp, t_hog, _, _, _ = s["sureler"]
            f.write(
                f"{s['ad']:<22} {t_lbp:8.2f} {t_hog:8.2f} {s['n_sift']:8d} "
                f"{s['n_orb']:7d} {s['stat_bilgi']['entropi_bit']:8.2f} "
                f"{s['stat_bilgi']['kenar_orani']*100:7.1f}% {np.linalg.norm(s['v_birlesik']):7.4f}\n"
            )

        f.write("\nDEĞERLENDİRME:\n")
        f.write("  - LBP vektörü yerel mikro-dokuyu (düz yüzey, kenar, köşe) yakalar ve monotonik\n")
        f.write("    parlaklık değişimlerine değişmezdir (en hızlı: < 1 ms).\n")
        f.write("  - HOG vektörü nesne geometrisini ve baskın kontur yönelimlerini 1.764 boyutta\n")
        f.write("    kodlar (ör. Mavi Klasörlerde düşey kenarlar, Lambada eğik kenarlar baskındır).\n")
        f.write("  - SIFT ve ORB değişken sayıda anahtar nokta ürettiğinden, sabit uzunluklu vektör\n")
        f.write("    elde etmek için istatistiksel havuzlama (mean/std veya bit ortalaması) şarttır.\n")
        f.write("  - Farklı öznitelikler birleştirilmeden önce her blok ayrı ayrı L2 normalize\n")
        f.write("    edildiğinde, büyük boyutlu HOG'un renk veya şekil bilgisini ezmesi engellenir.\n")
        f.write("=" * 88 + "\n")

    print(f"[KAYDEDİLDİ] Panel     : {panel_yol}")
    print(f"[KAYDEDİLDİ] Vektörler : {npz_yol}")
    print(f"[KAYDEDİLDİ] Rapor     : {rapor_yol}")
    print("[BAŞARILI] Ödev 11.2 tamamlandı.")


if __name__ == "__main__":
    main()
