"""
Görüntü İşleme Dersi - Hafta 12 / Ödev 12.2
128x128 ROI Öznitelik Çıkarımı (Renk + LBP + HoG) ve CV_32F / CV_32S Matris Oluşturma

Görev:
  "Her resmi (ROI) sabit bir boyuta getiriniz (örneğin 128x128). Geçen hafta
   yazdığınız renk histogramı, LBP ve HoG özniteliklerini çıkarıp normalize ediniz
   ve uç uca ekleyiniz. Her satırı bir resme karşılık gelen CV_32F türünde bir
   öznitelik matrisi ve CV_32S türünde bir etiket vektörü oluşturunuz."

Öznitelik Vektörü Mimarisi (128x128 kanonik görüntü üzerinde):
  1. Renk Histogramı (176 boyut):
     - 1B RGB (16x3 = 48-B, L2-norm) + 3B HSV (8x4x4 = 128-B, L2-norm) -> L2-norm (176-B)
  2. Uniform LBP Histogramı (295 boyut):
     - P=8, R=1, 59-seleli Uniform LBP: Global (59-B) + 2x2 uzamsal ızgara (4x59 = 236-B) -> L2-norm
  3. HoG (Dalal & Triggs, sıfırdan, 1.764 boyut):
     - 128x128 görüntü, 16x16 hücre (8x8 hücre), 2x2 blok (7x7 blok, L2-Hys), 9 yön -> 7x7x2x2x9 = 1.764-B -> L2-norm
  Toplam Birleşik Vektör: 176 + 295 + 1.764 = 2.235 boyut (CV_32F / float32)
  * Her resim kendi içinde bağımsız L2-normalize edilir -> test setinden sıfır veri sızıntısı!

Yazar: aliensarsen
Tarih: 21 Aralık 2026
"""

import json
import os
import sys
import time

for p in [
    "/opt/homebrew/lib/python3.14/site-packages",
    "/Users/aliensarsen/.gemini/antigravity/scratch/image_processing/.venv/lib/python3.14/site-packages",
]:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.append(p)

import cv2
import numpy as np
import matplotlib.pyplot as plt


HEDEF_BOYUT = (128, 128)  # (W, H)


def l2_norm(v):
    n = float(np.linalg.norm(v))
    return (v / (n + 1e-12)).astype(np.float32)


def uniform_lbp_lut_olustur():
    lut = np.full(256, 58, dtype=np.uint8)
    sira = 0
    for kod in range(256):
        bitler = [(kod >> i) & 1 for i in range(8)]
        if sum(bitler[i] != bitler[(i + 1) % 8] for i in range(8)) <= 2:
            lut[kod] = sira
            sira += 1
    return lut


UNIFORM_LUT = uniform_lbp_lut_olustur()


def renk_ozniteligi_cikar(bgr_128):
    """Hafta 11.1 renk histogramı: 48-B 1B RGB + 128-B 3B HSV = 176 boyut (L2 normalize)."""
    rgb = bgr_128[:, :, ::-1]
    parcalar = []
    for k in range(3):
        idx = np.clip((rgb[:, :, k].ravel() / 16.0).astype(np.int32), 0, 15)
        parcalar.append(np.bincount(idx, minlength=16).astype(np.float32))
    v_rgb = l2_norm(np.concatenate(parcalar, axis=0))

    hsv = cv2.cvtColor(bgr_128, cv2.COLOR_BGR2HSV)
    hist_hsv = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]).ravel().astype(np.float32)
    v_hsv = l2_norm(hist_hsv)

    return l2_norm(np.concatenate([v_rgb, v_hsv], axis=0))


def lbp_ozniteligi_cikar(gri_128):
    """Hafta 11.2 Uniform LBP: Global 59-B + 2x2 ızgara (236-B) = 295 boyut (L2 normalize)."""
    g = np.pad(gri_128, 1, mode="edge")
    m = g[1:-1, 1:-1]
    komsular = [
        g[0:-2, 0:-2], g[0:-2, 1:-1], g[0:-2, 2:], g[1:-1, 2:],
        g[2:, 2:], g[2:, 1:-1], g[2:, 0:-2], g[1:-1, 0:-2],
    ]
    lbp = np.zeros_like(m, dtype=np.uint8)
    for i, k in enumerate(komsular):
        lbp |= ((k >= m).astype(np.uint8) << i)
    ulbp = UNIFORM_LUT[lbp]

    h, w = ulbp.shape
    parcalar = []
    hg = np.bincount(ulbp.ravel(), minlength=59).astype(np.float32)
    parcalar.append(hg / (hg.sum() + 1e-12))

    hy, hx = h // 2, w // 2
    for ry in range(2):
        for rx in range(2):
            blok = ulbp[ry * hy : (ry + 1) * hy, rx * hx : (rx + 1) * hx]
            hb = np.bincount(blok.ravel(), minlength=59).astype(np.float32)
            parcalar.append(hb / (hb.sum() + 1e-12))

    return l2_norm(np.concatenate(parcalar, axis=0)), ulbp


def hog_ozniteligi_cikar(gri_128, hucre=16, blok=2, sele=9):
    """
    Hafta 11.2 sıfırdan Dalal & Triggs HoG:
    128x128 görüntüde 16x16 hücre (8x8), 2x2 blok (7x7), 9 yön -> 1.764 boyut (L2 normalize).
    """
    img = gri_128.astype(np.float32)
    h, w = img.shape
    gx = np.zeros_like(img)
    gy = np.zeros_like(img)
    gx[:, 1:-1] = img[:, 2:] - img[:, :-2]
    gy[1:-1, :] = img[2:, :] - img[:-2, :]

    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx))) % 180.0

    ny, nx = h // hucre, w // hucre
    sgen = 180.0 / sele
    pos = ang / sgen - 0.5
    alt = np.floor(pos).astype(np.int32)
    wu = pos - alt
    wa = 1.0 - wu
    s1 = alt % sele
    s2 = (alt + 1) % sele

    s1b = s1.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    s2b = s2.reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w1b = (mag * wa).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)
    w2b = (mag * wu).reshape(ny, hucre, nx, hucre).transpose(0, 2, 1, 3)

    hucre_hist = np.zeros((ny, nx, sele), dtype=np.float32)
    for b in range(sele):
        hucre_hist[:, :, b] = (
            np.sum(np.where(s1b == b, w1b, 0.0), axis=(2, 3))
            + np.sum(np.where(s2b == b, w2b, 0.0), axis=(2, 3))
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

    return l2_norm(bloklar.ravel()), hucre_hist


def hog_gorsel_ciz(hucre_hist, hucre=16):
    ny, nx, sele = hucre_hist.shape
    tuval = np.zeros((ny * hucre, nx * hucre), dtype=np.float32)
    yaricap = hucre * 0.44
    sgen = 180.0 / sele
    ust = float(np.percentile(hucre_hist, 98.5)) + 1e-5
    for cy in range(ny):
        my = int((cy + 0.5) * hucre)
        for cx in range(nx):
            mx = int((cx + 0.5) * hucre)
            for b in range(sele):
                s = min(hucre_hist[cy, cx, b] / ust, 1.0)
                if s < 0.08:
                    continue
                rad = np.radians((b + 0.5) * sgen + 90.0)
                dx = int(round(np.cos(rad) * yaricap))
                dy = int(round(np.sin(rad) * yaricap))
                cv2.line(tuval, (mx - dx, my - dy), (mx + dx, my + dy), float(s), 1, cv2.LINE_AA)
    return np.clip(tuval * 255.0, 0, 255).astype(np.uint8)


def kume_oznitelikleri_cikar(ornek_listesi, veri_koku):
    X_list = []
    y_list = []
    yol_list = []

    for item in ornek_listesi:
        tam_yol = os.path.join(veri_koku, item["yol"])
        bgr = cv2.imread(tam_yol)
        bgr_128 = cv2.resize(bgr, HEDEF_BOYUT, interpolation=cv2.INTER_AREA)
        gri_128 = cv2.cvtColor(bgr_128, cv2.COLOR_BGR2GRAY)

        v_renk = renk_ozniteligi_cikar(bgr_128)
        v_lbp, _ = lbp_ozniteligi_cikar(gri_128)
        v_hog, _ = hog_ozniteligi_cikar(gri_128)

        # Her modalite ayrı ayrı L2-normalize olduğu için birleştirmede dengeli katkı sağlar
        birlesik = np.concatenate([v_renk, v_lbp, v_hog], axis=0).astype(np.float32)
        X_list.append(birlesik)
        y_list.append(item["etiket"])
        yol_list.append(item["yol"])

    # OpenCV CV_32F (float32) ve CV_32S (int32) matrisleri
    X = np.ascontiguousarray(np.vstack(X_list), dtype=np.float32)
    y = np.ascontiguousarray(np.array(y_list, dtype=np.int32).reshape(-1, 1))
    return X, y, yol_list


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    ayrim_yol = os.path.join(mevcut, "..", "12.1", "cikti", "veri_ayrimi.json")
    veri_koku = os.path.abspath(os.path.join(mevcut, "..", "girdi", "caltech101"))
    if not os.path.exists(ayrim_yol):
        print("[HATA] Önce Ödev 12.1 çalıştırılmalıdır! (veri_ayrimi.json bulunamadı)")
        sys.exit(1)

    with open(ayrim_yol, "r", encoding="utf-8") as f:
        ayrim = json.load(f)

    siniflar = ayrim["siniflar"]
    print("=" * 80)
    print("  Ödev 12.2: 128x128 Renk + LBP + HoG Öznitelik Matrisi (CV_32F & CV_32S)")
    print("=" * 80)

    t0 = time.perf_counter()
    X_egitim, y_egitim, yol_egitim = kume_oznitelikleri_cikar(ayrim["egitim"], veri_koku)
    t_eg = time.perf_counter() - t0

    t1 = time.perf_counter()
    X_test, y_test, yol_test = kume_oznitelikleri_cikar(ayrim["test"], veri_koku)
    t_te = time.perf_counter() - t1

    # Doğrulamalar
    assert X_egitim.dtype == np.float32 and X_test.dtype == np.float32, "CV_32F (float32) olmalı!"
    assert y_egitim.dtype == np.int32 and y_test.dtype == np.int32, "CV_32S (int32) olmalı!"
    assert np.isfinite(X_egitim).all() and np.isfinite(X_test).all(), "NaN/Inf tespit edildi!"

    # Dilim indeksleri (12.5 ablation çalışması için)
    dilimler = {"renk": [0, 176], "lbp": [176, 471], "hog": [471, 2235]}

    print(f"[EĞİTİM] X_egitim: {X_egitim.shape}, dtype={X_egitim.dtype} (CV_32F) | y_egitim: {y_egitim.shape}, dtype={y_egitim.dtype} (CV_32S) | Süre: {t_eg:.2f} sn")
    print(f"[TEST]   X_test  : {X_test.shape}, dtype={X_test.dtype} (CV_32F) | y_test  : {y_test.shape}, dtype={y_test.dtype} (CV_32S) | Süre: {t_te:.2f} sn")
    print(f"[BOYUT]  Renk=176 | Uniform LBP=295 | HoG=1.764 | Toplam={X_egitim.shape[1]} | Ortalama={((t_eg+t_te)*1000/(len(X_egitim)+len(X_test))):.2f} ms/resim")

    # Öznitelikleri kaydet (12.3, 12.4, 12.5 için)
    npz_yol = os.path.join(cikti_dizini, "oznitelikler.npz")
    np.savez_compressed(
        npz_yol,
        X_egitim=X_egitim,
        y_egitim=y_egitim,
        yol_egitim=np.array(yol_egitim),
        X_test=X_test,
        y_test=y_test,
        yol_test=np.array(yol_test),
        siniflar=np.array(siniflar),
        dilim_renk=np.array(dilimler["renk"], dtype=np.int32),
        dilim_lbp=np.array(dilimler["lbp"], dtype=np.int32),
        dilim_hog=np.array(dilimler["hog"], dtype=np.int32),
    )

    # Görselleştirme Paneli: 5 sınıfın 128x128 örneği, LBP haritası, HoG çizimi ve birleşik vektör profili
    fig, axes = plt.subplots(5, 4, figsize=(15, 13))
    fig.suptitle(
        "Hafta 12 - Ödev 12.2: 128×128 ROI → Renk (176) + Uniform LBP (295) + HoG (1.764) = 2.235-B CV_32F Vektörü",
        fontsize=13,
        fontweight="bold",
    )
    basliklar = ["128×128 ROI Görüntüsü", "Uniform LBP Haritası", "HoG Gradyan Çizimi (16×16)", "Birleşik Öznitelik Profili (Renk | LBP | HoG)"]
    for c, b in enumerate(basliklar):
        axes[0, c].set_title(b, fontsize=10, fontweight="bold")

    for r, sinif_adi in enumerate(siniflar):
        idx_ilk = next(i for i, e in enumerate(y_egitim.ravel()) if e == r)
        bgr = cv2.imread(os.path.join(veri_koku, yol_egitim[idx_ilk]))
        bgr_128 = cv2.resize(bgr, HEDEF_BOYUT, interpolation=cv2.INTER_AREA)
        gri_128 = cv2.cvtColor(bgr_128, cv2.COLOR_BGR2GRAY)
        _, ulbp = lbp_ozniteligi_cikar(gri_128)
        _, ch = hog_ozniteligi_cikar(gri_128)
        hog_img = hog_gorsel_ciz(ch, hucre=16)

        axes[r, 0].imshow(cv2.cvtColor(bgr_128, cv2.COLOR_BGR2RGB))
        axes[r, 0].set_ylabel(f"[{r}] {sinif_adi}", fontsize=10, fontweight="bold")
        axes[r, 0].set_xticks([]); axes[r, 0].set_yticks([])

        axes[r, 1].imshow(ulbp, cmap="turbo", vmin=0, vmax=58)
        axes[r, 1].axis("off")

        axes[r, 2].imshow(hog_img, cmap="inferno")
        axes[r, 2].axis("off")

        vec = X_egitim[idx_ilk]
        axes[r, 3].plot(np.arange(0, 176), vec[0:176], color="#1f77b4", linewidth=0.9, label="Renk (176)")
        axes[r, 3].plot(np.arange(176, 471), vec[176:471], color="#2ca02c", linewidth=0.9, label="LBP (295)")
        axes[r, 3].plot(np.arange(471, 2235), vec[471:2235], color="#d62728", linewidth=0.55, alpha=0.85, label="HoG (1764)")
        axes[r, 3].axvline(176, color="#333", linestyle="--", linewidth=0.7)
        axes[r, 3].axvline(471, color="#333", linestyle="--", linewidth=0.7)
        axes[r, 3].set_xlim(0, 2235)
        axes[r, 3].grid(axis="y", alpha=0.25)
        if r == 0:
            axes[r, 3].legend(loc="upper right", fontsize=7.5)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    panel_yol = os.path.join(cikti_dizini, "oznitelik_matrisi_paneli.png")
    plt.savefig(panel_yol, dpi=125)
    plt.close()

    # Rapor
    rapor_yol = os.path.join(cikti_dizini, "oznitelik_matrisi_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 84 + "\n")
        f.write("HAFTA 12 - ÖDEV 12.2: ÖZNİTELİK MATRİSİ (CV_32F) VE ETİKET VEKTÖRÜ (CV_32S) RAPORU\n")
        f.write("=" * 84 + "\n\n")
        f.write(f"Sabit Görüntü Boyutu : {HEDEF_BOYUT[0]}x{HEDEF_BOYUT[1]} piksel (INTER_AREA)\n")
        f.write(f"Eğitim Matrisi       : X_egitim {X_egitim.shape}, dtype={X_egitim.dtype} (OpenCV CV_32F)\n")
        f.write(f"Eğitim Etiketleri    : y_egitim {y_egitim.shape}, dtype={y_egitim.dtype} (OpenCV CV_32S)\n")
        f.write(f"Test Matrisi         : X_test   {X_test.shape}, dtype={X_test.dtype} (OpenCV CV_32F)\n")
        f.write(f"Test Etiketleri      : y_test   {y_test.shape}, dtype={y_test.dtype} (OpenCV CV_32S)\n\n")
        f.write("ÖZNİTELİK BLOĞU DİLİMLERİ (Her Blok Bağımsız L2-Normalize):\n")
        f.write("  1. Renk Histogramı [   0 :  176] :   176 boyut (48-B 1B RGB + 128-B 3B HSV)\n")
        f.write("  2. Uniform LBP     [ 176 :  471] :   295 boyut (59-B Global + 2x2 Izgara 236-B)\n")
        f.write("  3. HoG (16x16 h.)  [ 471 : 2235] : 1.764 boyut (7x7 blok x 2x2 hücre x 9 yön)\n")
        f.write(f"  TOPLAM                           : {X_egitim.shape[1]} boyut | Satır L2 Normu = {np.linalg.norm(X_egitim[0]):.4f} (sqrt(3))\n\n")
        f.write(f"Çıkarım Süresi: Eğitim={t_eg:.2f} sn, Test={t_te:.2f} sn (Ort. {(t_eg+t_te)*1000/(len(X_egitim)+len(X_test)):.2f} ms/resim)\n")
        f.write("Veri Sızıntısı Kontrolü: Normalizasyon resim bazlı (satır-içi L2) yapıldığı için\n")
        f.write("test kümesine ait hiçbir istatistik eğitim sürecine karışmamıştır.\n")
        f.write("=" * 84 + "\n")

    print(f"[KAYDEDİLDİ] Matris NPZ : {npz_yol}")
    print(f"[KAYDEDİLDİ] Panel      : {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor      : {rapor_yol}")
    print("[BAŞARILI] Ödev 12.2 tamamlandı.")


if __name__ == "__main__":
    main()
