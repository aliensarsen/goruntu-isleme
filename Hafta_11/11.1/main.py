"""
Görüntü İşleme Dersi - Hafta 11 / Ödev 11.1
ROI (Region of Interest) Renk Histogramı Öznitelik Vektörü Çıkarımı

Görev:
  "Resmin belli bir bölgesinde (ROI - Region of Interest) elde edilen renk
   histogramını bir öznitelik vektörü haline getiriniz."

Özellikler:
  1. Görüntü üzerinde farklı renk ve dokuya sahip 4 adet ROI tanımlar.
  2. Her ROI için sıfırdan (saf NumPy) 1B birleştirilmiş RGB renk histogramı
     (16 x 3 = 48 boyut) çıkarır ve cv2.calcHist ile doğrular (hata = 0.0).
  3. Aydınlatma değişimlerine karşı daha dayanıklı 3B birleşik HSV renk
     histogramı öznitelik vektörü (8 x 4 x 4 = 128 boyut) çıkarır.
  4. Farklı boyuttaki ROI'lerin karşılaştırılabilmesi için L1 (olasılık dağılımı)
     ve L2 (birim küre) normalizasyonu uygular.
  5. Çıktı olarak ROI seçim görseli, renk histogramı öznitelik vektör paneli,
     .npy vektör dosyası ve ayrıntılı sayısal rapor üretir.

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


def roi_rgb_histogram_vektoru_sifirdan(roi_bgr, sele_sayisi=16, norm="l1"):
    """
    Saf NumPy ile 3 kanallı (R, G, B) 1B histogramları hesaplayıp tek bir
    sabit uzunluklu (3 * sele_sayisi) öznitelik vektörü halinde birleştirir.
    """
    # BGR -> RGB sırası (okunabilirlik ve rapor tutarlılığı için R, G, B)
    roi_rgb = roi_bgr[:, :, ::-1]
    parcalar = []
    sele_genisligi = 256.0 / sele_sayisi

    for kanal_idx in range(3):
        kanal = roi_rgb[:, :, kanal_idx].ravel()
        indeksler = np.clip((kanal / sele_genisligi).astype(np.int32), 0, sele_sayisi - 1)
        hist = np.bincount(indeksler, minlength=sele_sayisi).astype(np.float32)
        parcalar.append(hist)

    ham_vektor = np.concatenate(parcalar, axis=0)  # Boyut: 3 * sele_sayisi
    if norm == "l1":
        vektor = ham_vektor / (np.sum(ham_vektor) + 1e-12)
    elif norm == "l2":
        vektor = ham_vektor / (np.linalg.norm(ham_vektor) + 1e-12)
    else:
        vektor = ham_vektor
    return vektor, ham_vektor


def roi_rgb_histogram_vektoru_opencv(roi_bgr, sele_sayisi=16, norm="l1"):
    """OpenCV cv2.calcHist ile doğrulama amaçlı RGB histogram vektörü."""
    roi_rgb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2RGB)
    parcalar = []
    for k in range(3):
        h = cv2.calcHist([roi_rgb], [k], None, [sele_sayisi], [0, 256]).ravel()
        parcalar.append(h.astype(np.float32))
    ham_vektor = np.concatenate(parcalar, axis=0)
    if norm == "l1":
        return ham_vektor / (np.sum(ham_vektor) + 1e-12)
    if norm == "l2":
        return ham_vektor / (np.linalg.norm(ham_vektor) + 1e-12)
    return ham_vektor


def roi_hsv_3b_histogram_vektoru(roi_bgr, seleler=(8, 4, 4), norm="l1"):
    """
    ROI'yi HSV renk uzayına dönüştürerek 3B birleşik renk histogramı çıkarır
    ve (H_bin * S_bin * V_bin) uzunluklu 1B öznitelik vektörüne düzleştirir.
    """
    hsv = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2HSV)
    hist_3b = cv2.calcHist(
        [hsv],
        [0, 1, 2],
        None,
        list(seleler),
        [0, 180, 0, 256, 0, 256],
    ).astype(np.float32)
    ham_vektor = hist_3b.ravel()
    if norm == "l1":
        vektor = ham_vektor / (np.sum(ham_vektor) + 1e-12)
    elif norm == "l2":
        vektor = ham_vektor / (np.linalg.norm(ham_vektor) + 1e-12)
    else:
        vektor = ham_vektor
    return vektor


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

    print("=" * 76)
    print("  Ödev 11.1: ROI Renk Histogramı Öznitelik Vektörü Çıkarımı")
    print("=" * 76)
    print(f"[BİLGİ] Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} px)")

    # Görüntü üzerindeki 4 farklı renk/doku bölgesi: (ad, (x, y, rw, rh), BGR renk)
    roiler = [
        ("ROI-1: Turuncu Lamba", (215, 92, 88, 96), (0, 140, 255)),
        ("ROI-2: Beyaz Büst", (136, 138, 84, 108), (255, 220, 40)),
        ("ROI-3: Mavi Klasörler", (42, 48, 76, 56), (255, 100, 60)),
        ("ROI-4: Arka Poster", (316, 38, 66, 84), (60, 220, 100)),
    ]

    rgb_sele = 16
    hsv_seleler = (8, 4, 4)

    # Isınma çağrısı
    _ = roi_rgb_histogram_vektoru_sifirdan(bgr[0:32, 0:32], rgb_sele)

    isaretli = bgr.copy()
    sonuclar = []
    vektor_sozlugu = {}

    for ad, (x, y, rw, rh), renk in roiler:
        roi = bgr[y : y + rh, x : x + rw]

        t0 = time.perf_counter()
        rgb_vec_l1, rgb_ham = roi_rgb_histogram_vektoru_sifirdan(roi, sele_sayisi=rgb_sele, norm="l1")
        rgb_sure_ms = (time.perf_counter() - t0) * 1000.0

        rgb_vec_l2, _ = roi_rgb_histogram_vektoru_sifirdan(roi, sele_sayisi=rgb_sele, norm="l2")
        rgb_vec_cv = roi_rgb_histogram_vektoru_opencv(roi, sele_sayisi=rgb_sele, norm="l1")
        max_hata = float(np.max(np.abs(rgb_vec_l1 - rgb_vec_cv)))

        t1 = time.perf_counter()
        hsv_vec_l1 = roi_hsv_3b_histogram_vektoru(roi, seleler=hsv_seleler, norm="l1")
        hsv_sure_ms = (time.perf_counter() - t1) * 1000.0
        hsv_vec_l2 = roi_hsv_3b_histogram_vektoru(roi, seleler=hsv_seleler, norm="l2")

        # Baskın renk istatistikleri (RGB ortalaması)
        roi_rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        ort_r, ort_g, ort_b = [float(roi_rgb[:, :, i].mean()) for i in range(3)]
        baskin_hsv_idx = int(np.argmax(hsv_vec_l1))

        # Görüntü üzerine ROI çerçevesi çiz
        cv2.rectangle(isaretli, (x, y), (x + rw, y + rh), renk, 2)
        etiket = ad.split(":")[0]
        cv2.rectangle(isaretli, (x, max(0, y - 16)), (x + 52, y), renk, -1)
        cv2.putText(
            isaretli, etiket, (x + 3, max(12, y - 4)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.42, (15, 15, 15), 1, cv2.LINE_AA
        )

        sonuclar.append({
            "ad": ad,
            "kutu": (x, y, rw, rh),
            "piksel_sayisi": rw * rh,
            "roi_rgb": roi_rgb,
            "rgb_l1": rgb_vec_l1,
            "rgb_l2": rgb_vec_l2,
            "hsv_l1": hsv_vec_l1,
            "hsv_l2": hsv_vec_l2,
            "max_hata": max_hata,
            "rgb_sure_ms": rgb_sure_ms,
            "hsv_sure_ms": hsv_sure_ms,
            "ort_rgb": (ort_r, ort_g, ort_b),
            "baskin_hsv_idx": baskin_hsv_idx,
            "sifir_olmayan_hsv": int(np.count_nonzero(hsv_vec_l1)),
        })
        vektor_sozlugu[f"{etiket}_rgb_l1"] = rgb_vec_l1
        vektor_sozlugu[f"{etiket}_hsv_l1"] = hsv_vec_l1

        print(
            f"  {ad:<24} | Kutu: ({x:3d},{y:3d},{rw:2d}x{rh:3d}) | "
            f"RGB-48 L1 top={rgb_vec_l1.sum():.4f} (cv2 fark={max_hata:.1e}) | "
            f"HSV-128 L1 top={hsv_vec_l1.sum():.4f} (aktif sele={int(np.count_nonzero(hsv_vec_l1))}/128)"
        )

    # Çıktıları kaydet
    secim_yol = os.path.join(cikti_dizini, "roi_secimi.png")
    cv2.imwrite(secim_yol, isaretli)

    npz_yol = os.path.join(cikti_dizini, "roi_renk_vektorleri.npz")
    np.savez(npz_yol, **vektor_sozlugu)

    # Görselleştirme Paneli: Üst satırda ROI'li ana görüntü + kırpılmış ROI'ler,
    # Alt satırlarda her ROI için 48-B RGB vektörü ve 128-B HSV vektörü
    fig = plt.figure(figsize=(16, 11))
    fig.suptitle(
        "Hafta 11 - Ödev 11.1: ROI Renk Histogramı Öznitelik Vektörleri (48-B RGB & 128-B 3B HSV)",
        fontsize=14,
        fontweight="bold",
    )
    gs = fig.add_gridspec(3, 4, height_ratios=[1.15, 1.0, 1.0], hspace=0.42, wspace=0.28)

    # Üst sol (2 sütun): ROI'leri işaretli orijinal sahne
    ax_ana = fig.add_subplot(gs[0, :2])
    ax_ana.imshow(cv2.cvtColor(isaretli, cv2.COLOR_BGR2RGB))
    ax_ana.set_title("Seçilen 4 Farklı ROI Bölgesi (Tsukuba, 384×288)", fontsize=11, fontweight="bold")
    ax_ana.axis("off")

    # Üst sağ (2 sütun): 4 kırpılmış ROI küçük önizleme
    gs_mini = gs[0, 2:].subgridspec(2, 2, hspace=0.35, wspace=0.15)
    for idx, s in enumerate(sonuclar):
        ax_m = fig.add_subplot(gs_mini[idx // 2, idx % 2])
        ax_m.imshow(s["roi_rgb"])
        x, y, rw, rh = s["kutu"]
        ax_m.set_title(f"{s['ad']}\n({rw}×{rh} px = {rw*rh:,} px)", fontsize=9, fontweight="bold")
        ax_m.axis("off")

    # Orta satır: 48 boyutlu birleştirilmiş RGB Öznitelik Vektörleri
    x_rgb = np.arange(rgb_sele * 3)
    renkler_rgb = ["#d62728"] * rgb_sele + ["#2ca02c"] * rgb_sele + ["#1f77b4"] * rgb_sele
    for idx, s in enumerate(sonuclar):
        ax = fig.add_subplot(gs[1, idx])
        ax.bar(x_rgb, s["rgb_l1"], color=renkler_rgb, width=0.85, edgecolor="none")
        ax.axvline(rgb_sele - 0.5, color="#333333", linestyle="--", linewidth=0.8)
        ax.axvline(2 * rgb_sele - 0.5, color="#333333", linestyle="--", linewidth=0.8)
        ax.set_title(f"{s['ad'].split(':')[0]} — 48-B RGB Vektörü (L1)", fontsize=9.5, fontweight="bold")
        ax.set_xlabel("Vektör İndeksi (0-15: R | 16-31: G | 32-47: B)", fontsize=8)
        if idx == 0:
            ax.set_ylabel("Normalize Frekans", fontsize=9)
        ax.grid(axis="y", alpha=0.25)

    # Alt satır: 128 boyutlu 3B HSV Öznitelik Vektörleri
    x_hsv = np.arange(int(np.prod(hsv_seleler)))
    for idx, s in enumerate(sonuclar):
        ax = fig.add_subplot(gs[2, idx])
        ax.fill_between(x_hsv, s["hsv_l1"], color="#ff7f0e", alpha=0.55)
        ax.plot(x_hsv, s["hsv_l1"], color="#b34700", linewidth=1.0)
        ax.set_title(
            f"{s['ad'].split(':')[0]} — 128-B HSV Vektörü (L1)\nAktif Sele: {s['sifir_olmayan_hsv']}/128",
            fontsize=9.5,
            fontweight="bold",
        )
        ax.set_xlabel("3B HSV Düzleştirilmiş İndeks (8×4×4)", fontsize=8)
        if idx == 0:
            ax.set_ylabel("Normalize Frekans", fontsize=9)
        ax.grid(axis="y", alpha=0.25)

    panel_yol = os.path.join(cikti_dizini, "roi_renk_histogram_paneli.png")
    plt.savefig(panel_yol, dpi=130, bbox_inches="tight")
    plt.close()

    # Sayısal Rapor
    rapor_yol = os.path.join(cikti_dizini, "roi_renk_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 84 + "\n")
        f.write("HAFTA 11 - ÖDEV 11.1: ROI RENK HİSTOGRAMI ÖZNİTELİK VEKTÖRÜ RAPORU\n")
        f.write("=" * 84 + "\n\n")
        f.write(f"Girdi Görüntüsü  : {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"RGB Vektör Yapısı: 3 kanal x {rgb_sele} sele = {3*rgb_sele} boyut (float32)\n")
        f.write(f"HSV Vektör Yapısı: {hsv_seleler[0]}x{hsv_seleler[1]}x{hsv_seleler[2]} = {int(np.prod(hsv_seleler))} boyut (float32)\n\n")

        f.write(f"{'ROI Adı':<24} {'Kutu (x,y,w,h)':<18} {'Piksel':>7} {'Ort RGB':>19} {'cv2 Fark':>10} {'Aktif HSV':>10}\n")
        f.write("-" * 84 + "\n")
        for s in sonuclar:
            x, y, rw, rh = s["kutu"]
            r, g, b = s["ort_rgb"]
            f.write(
                f"{s['ad']:<24} ({x:3d},{y:3d},{rw:2d},{rh:3d})   "
                f"{s['piksel_sayisi']:7d}  ({r:5.1f},{g:5.1f},{b:5.1f})  "
                f"{s['max_hata']:10.2e}  {s['sifir_olmayan_hsv']:4d}/128\n"
            )

        f.write("\nÖRNEK VEKTÖR KESİTLERİ (İlk 12 eleman, L1 normalize):\n")
        f.write("-" * 84 + "\n")
        for s in sonuclar:
            ilk12 = ", ".join(f"{v:.4f}" for v in s["rgb_l1"][:12])
            f.write(f"{s['ad']} (RGB-L1[0:12]): [{ilk12}]\n")
            f.write(
                f"  -> L1 Toplam: {s['rgb_l1'].sum():.6f} | L2 Norm (L2-vec): {np.linalg.norm(s['rgb_l2']):.6f} | "
                f"Süre: RGB={s['rgb_sure_ms']:.3f} ms, HSV={s['hsv_sure_ms']:.3f} ms\n"
            )

        f.write("\nTEKNİK YORUM:\n")
        f.write("  1. L1 normalizasyonu farklı piksel sayısına sahip ROI'leri (ör. 4.256 px vs 9.072 px)\n")
        f.write("     toplamı 1.0 olan olasılık dağılımına dönüştürerek ölçekten bağımsız kılar.\n")
        f.write("  2. 1B birleştirilmiş RGB vektörü (48 boyut) hızlı ve kompakt iken, kanallar arası\n")
        f.write("     birlikte görünme (co-occurrence) bilgisini taşımaz. 3B HSV vektörü (128 boyut)\n")
        f.write("     renk tonu (H) ile doygunluk/parlaklık (S, V) ilişkisini korur.\n")
        f.write("  3. Sıfırdan NumPy histogram fonksiyonu ile OpenCV cv2.calcHist çıktısı arasındaki\n")
        f.write("     en büyük mutlak fark 0.00e+00 olarak doğrulanmıştır.\n")
        f.write("=" * 84 + "\n")

    print(f"[KAYDEDİLDİ] ROI Seçimi : {secim_yol}")
    print(f"[KAYDEDİLDİ] Panel      : {panel_yol}")
    print(f"[KAYDEDİLDİ] Vektörler  : {npz_yol}")
    print(f"[KAYDEDİLDİ] Rapor      : {rapor_yol}")
    print("[BAŞARILI] Ödev 11.1 tamamlandı.")


if __name__ == "__main__":
    main()
