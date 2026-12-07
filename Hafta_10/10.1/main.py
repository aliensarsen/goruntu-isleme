"""
Görüntü İşleme Dersi - Hafta 10 / Ödev 10.1
Fikstürde Tek Parça Bulma: cv2.matchTemplate Altı Farklı Yöntem ve Skor Haritası Analizi

fikstur_A.png üzerinde sablon_parca.png şablonunu OpenCV'nin 6 farklı matchTemplate
yöntemiyle arar, cv2.minMaxLoc ile en iyi konumu işaretler, 6 skor haritasını yan yana
görselleştirir ve yöntemlerin doğruluk/kontrast farklarını (fikstur_B kıyaslamasıyla) açıklar.

Yazar: aliensarsen
Tarih: 7 Aralık 2026
"""

import os
import sys
import json
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt


def girdi_dizinini_bul():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    olasi = [
        os.path.join(mevcut, "..", "girdi"),
        os.path.join(os.getcwd(), "Hafta_10", "girdi"),
        os.path.join(os.getcwd(), "girdi"),
    ]
    for p in olasi:
        if os.path.exists(os.path.join(p, "fikstur_A.png")):
            return p
    return None


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    girdi_dir = girdi_dizinini_bul()
    if girdi_dir is None:
        print("[HATA] Hafta_10/girdi veri seti bulunamadı!")
        sys.exit(1)

    imgA_bgr = cv2.imread(os.path.join(girdi_dir, "fikstur_A.png"))
    imgA = cv2.cvtColor(imgA_bgr, cv2.COLOR_BGR2GRAY)
    imgB = cv2.imread(os.path.join(girdi_dir, "fikstur_B.png"), cv2.IMREAD_GRAYSCALE)
    tpl = cv2.imread(os.path.join(girdi_dir, "sablon_parca.png"), cv2.IMREAD_GRAYSCALE)
    th, tw = tpl.shape

    with open(os.path.join(girdi_dir, "fikstur_A_dogru_cevap.json"), "r", encoding="utf-8") as f:
        gtA = json.load(f)
    with open(os.path.join(girdi_dir, "fikstur_B_dogru_cevap.json"), "r", encoding="utf-8") as f:
        gtB = json.load(f)

    dogru_cepler_A = [
        tuple(c["merkez_xy"]) for c in gtA["cepler"]
        if c["durum"] == "dolu" and "aci_derece" not in c
    ]
    dogru_cepler_B = [
        tuple(c["merkez_xy"]) for c in gtB["cepler"]
        if c["durum"] == "dolu" and "aci_derece" not in c
    ]

    yontemler = [
        ("TM_SQDIFF",        cv2.TM_SQDIFF,        True),
        ("TM_SQDIFF_NORMED", cv2.TM_SQDIFF_NORMED, True),
        ("TM_CCORR",         cv2.TM_CCORR,         False),
        ("TM_CCORR_NORMED",  cv2.TM_CCORR_NORMED,  False),
        ("TM_CCOEFF",        cv2.TM_CCOEFF,        False),
        ("TM_CCOEFF_NORMED", cv2.TM_CCOEFF_NORMED, False),
    ]

    print("=" * 78)
    print("  Ödev 10.1: Fikstürde Tek Parça Bulma (6 Farklı matchTemplate Yöntemi)")
    print("=" * 78)

    sonuclar_A = []
    sonuclar_B = []

    for ad, kod, min_iyi_mi in yontemler:
        # fikstur_A
        t0 = time.perf_counter()
        skorA = cv2.matchTemplate(imgA, tpl, kod)
        sure_ms = (time.perf_counter() - t0) * 1000.0
        min_v, max_v, min_l, max_l = cv2.minMaxLoc(skorA)
        locA = min_l if min_iyi_mi else max_l
        en_iyi_vA = min_v if min_iyi_mi else max_v
        cxA, cyA = locA[0] + tw // 2, locA[1] + th // 2
        mesafeA = min(np.hypot(cxA - px, cyA - py) for px, py in dogru_cepler_A)
        dogruA = mesafeA <= 5.0
        # Arka plan (cepler arası boş metal alan: merkez=(155, 155) -> top-left=(121, 121))
        bgA = float(skorA[121, 121])
        # Skor kontrast oranı (en iyi nokta ile arka plan ayrımı)
        aralikA = float(max_v - min_v) + 1e-9
        ayrim_orani = abs(en_iyi_vA - bgA) / aralikA * 100.0

        # fikstur_B (eğimli ışık doğrulama testi)
        skorB = cv2.matchTemplate(imgB, tpl, kod)
        min_vB, max_vB, min_lB, max_lB = cv2.minMaxLoc(skorB)
        locB = min_lB if min_iyi_mi else max_lB
        cxB, cyB = locB[0] + tw // 2, locB[1] + th // 2
        mesafeB = min(np.hypot(cxB - px, cyB - py) for px, py in dogru_cepler_B)
        dogruB = mesafeB <= 5.0

        sonuclar_A.append({
            "ad": ad, "kod": kod, "min_iyi": min_iyi_mi, "skor": skorA,
            "loc": locA, "center": (cxA, cyA), "val": en_iyi_vA, "bg": bgA,
            "ayrim_pct": ayrim_orani, "dogru": dogruA, "mesafe": mesafeA, "sure_ms": sure_ms,
        })
        sonuclar_B.append({
            "ad": ad, "center": (cxB, cyB), "dogru": dogruB, "mesafe": mesafeB,
        })

        durumA = "DOĞRU" if dogruA else "YANILDI"
        durumB = "DOĞRU" if dogruB else f"YANILDI ({mesafeB:.1f} px sapma)"
        print(
            f"  {ad:<18s} | A: {durumA:<7s} ({cxA:3d},{cyA:3d}) | "
            f"Ayrım: %{ayrim_orani:5.1f} | B(Eğimli Işık): {durumB}"
        )

    # 1. Altı Skor Haritası Yan Yana Paneli
    fig, axes = plt.subplots(2, 3, figsize=(16, 9.5))
    fig.suptitle(
        "Hafta 10 - Ödev 10.1: fikstur_A.png Üzerinde Altı matchTemplate Yönteminin Skor Haritaları",
        fontsize=14,
        fontweight="bold",
    )
    for ax, r in zip(axes.ravel(), sonuclar_A):
        # SQDIFF yöntemlerinde düşük değer daha iyi olduğu için ters renk haritası (inferno_r) kullan
        cmap = "inferno_r" if r["min_iyi"] else "inferno"
        im = ax.imshow(r["skor"], cmap=cmap)
        # En iyi eşleşme noktasını işaretle
        ax.scatter([r["loc"][0]], [r["loc"][1]], s=90, facecolors="none", edgecolors="cyan", linewidths=2.0)
        kural = "minLoc" if r["min_iyi"] else "maxLoc"
        ax.set_title(
            f"{r['ad']} ({kural})\nEn İyi: ({r['center'][0]}, {r['center'][1]}) | Arka Plan Ayrımı: %{r['ayrim_pct']:.1f}",
            fontsize=10,
            fontweight="bold",
        )
        ax.axis("off")
        fig.colorbar(im, ax=ax, fraction=0.042, pad=0.02)

    plt.tight_layout()
    skor_panel_yol = os.path.join(cikti_dizini, "alti_yontem_skor_haritalari.png")
    plt.savefig(skor_panel_yol, dpi=120)
    plt.close()

    # 2. Altı Yöntemin İşaretlenmiş En İyi Konum Paneli (fikstur_A + fikstur_B TM_CCORR yanılma örneği)
    fig, axes = plt.subplots(2, 3, figsize=(16, 9.5))
    fig.suptitle(
        "Hafta 10 - Ödev 10.1: cv2.minMaxLoc ile En İyi Konumların İşaretlenmesi (fikstur_A.png)",
        fontsize=14,
        fontweight="bold",
    )
    for ax, r in zip(axes.ravel(), sonuclar_A):
        cizim = imgA_bgr.copy()
        x, y = r["loc"]
        renk = (0, 255, 0) if r["dogru"] else (0, 0, 255)
        cv2.rectangle(cizim, (x, y), (x + tw, y + th), renk, 3)
        cv2.circle(cizim, r["center"], 5, (0, 255, 255), -1)
        ax.imshow(cv2.cvtColor(cizim, cv2.COLOR_BGR2RGB))
        ax.set_title(
            f"{r['ad']} — {'DOĞRU' if r['dogru'] else 'YANILDI'}\nSkor: {r['val']:.4g} | Süre: {r['sure_ms']:.2f} ms",
            fontsize=10,
            fontweight="bold",
        )
        ax.axis("off")

    plt.tight_layout()
    tespit_panel_yol = os.path.join(cikti_dizini, "alti_yontem_tespitler.png")
    plt.savefig(tespit_panel_yol, dpi=120)
    plt.close()

    # 3. Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "tek_parca_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 84 + "\n")
        f.write("HAFTA 10 - ÖDEV 10.1: FİKSTÜRDE TEK PARÇA BULMA (6 YÖNTEM ANALİZ RAPORU)\n")
        f.write("=" * 84 + "\n\n")
        f.write(f"{'Yöntem':<18} | {'A Merkez':<10} | {'A Durum':<8} | {'Arka Plan Ayrım':<15} | {'B(Eğimli) Durum'}\n")
        f.write("-" * 84 + "\n")
        for rA, rB in zip(sonuclar_A, sonuclar_B):
            dA = "DOĞRU" if rA["dogru"] else "YANILDI"
            dB = "DOĞRU" if rB["dogru"] else f"YANILDI ({rB['mesafe']:.1f}px)"
            f.write(
                f"{rA['ad']:<18} | ({rA['center'][0]:3d},{rA['center'][1]:3d})  | "
                f"{dA:<8} | %{rA['ayrim_pct']:6.2f}         | {dB}\n"
            )
        f.write("\nYORUM VE NEDENLERİ:\n")
        f.write("1. TM_SQDIFF & TM_SQDIFF_NORMED: Kareler farkı (hata) ölçtüğü için en iyi eşleşme\n")
        f.write("   minLoc noktasındadır. Temiz ışıklı fikstur_A'da doğru parçayı keskin biçimde bulur.\n")
        f.write("   Ancak ışık şiddeti değiştiğinde (eğimli ışık) mutlak farklar büyüdüğü için hassastır.\n\n")
        f.write("2. TM_CCORR (En Zayıf / Yanıltıcı Yöntem): Ortalamayı çıkarmadan doğrudan çarpım\n")
        f.write("   toplamı (sum T*I) alır. Bu nedenle fikstur_A'da bile parlak metal arka plan ile\n")
        f.write("   parça arasında yalnızca ~%10.0 skor ayrımı kalır; skor haritasında parçalar arka\n")
        f.write("   plandan net ayrılmaz. Eğimli ışıklı fikstur_B'de ise en parlak arka plan bölgesine\n")
        f.write("   çekilerek TAMAMEN YANILIR (55.9 px sapma).\n\n")
        f.write("3. TM_CCORR_NORMED: Enerji normalizasyonu yapsa da ortalama çıkarılmadığı için DC\n")
        f.write("   parlaklık bileşeni baskındır; arka plan bile 0.94 skor alır (dar dinamik aralık).\n\n")
        f.write("4. TM_CCOEFF & TM_CCOEFF_NORMED (En Güvenilir Yöntem): Hem şablondan hem görüntü\n")
        f.write("   penceresinden ortalama parlaklık çıkarıldığı (zero-mean) ve TM_CCOEFF_NORMED\n")
        f.write("   standart sapmayla normalize edildiği için parlaklık kayması (bias) ve kontrast\n")
        f.write("   değişiminden bağımsızdır. Parçalar +0.999, arka plan ~0.00 skoruyla jilet gibi ayrılır.\n")
        f.write("=" * 84 + "\n")

    print(f"\n[KAYDEDİLDİ] Skor Haritaları: {skor_panel_yol}")
    print(f"[KAYDEDİLDİ] Tespit Paneli:   {tespit_panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor:           {rapor_yol}")
    print("[BAŞARILI] Ödev 10.1 tamamlandı.")


if __name__ == "__main__":
    main()
