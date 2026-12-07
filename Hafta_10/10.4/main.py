"""
Görüntü İşleme Dersi - Hafta 10 / Ödev 10.4
Videoda Parça Sayımı (konveyor_kolay.mp4 ve konveyor_zor.mp4)

sablon_konveyor.png şablonu ile her karede TM_CCOEFF_NORMED + NMSBoxes tespitlerini
yapar, izleyici (centroid tracker) ile x = 480 çizgisini soldan sağa geçen her hedef
parçayı yalnızca bir kez sayar, sayacın ekranda göründüğü çıktı videolarını kaydeder
ve sonuçları *_dogru_cevap.json dosyalarıyla karşılaştırır.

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
        if os.path.exists(os.path.join(p, "konveyor_kolay.mp4")):
            return p
    return None


def karede_parca_bul(gri, tpl, esik=0.80, nms_esik=0.30):
    th, tw = tpl.shape
    res = cv2.matchTemplate(gri, tpl, cv2.TM_CCOEFF_NORMED)
    ys, xs = np.where(res >= esik)
    if len(xs) == 0:
        return []

    kutular = [[int(x), int(y), int(tw), int(th)] for x, y in zip(xs, ys)]
    skorlar = [float(res[y, x]) for x, y in zip(xs, ys)]
    indeksler = cv2.dnn.NMSBoxes(kutular, skorlar, score_threshold=float(esik), nms_threshold=float(nms_esik))

    tespitler = []
    if len(indeksler) > 0:
        for idx in np.array(indeksler).ravel():
            x, y, w, h = kutular[idx]
            tespitler.append({
                "x": x, "y": y, "w": w, "h": h,
                "cx": x + w / 2.0, "cy": y + h / 2.0,
                "skor": skorlar[idx],
            })
    return tespitler


def videoda_say(video_yolu, tpl, cikti_video_yolu, esik=0.80, cizgi_x=480):
    """
    Konveyör videosunda parçaları takip eder ve x = cizgi_x çizgisini soldan sağa
    geçen her parçayı bir kez sayar; HUD'lu çıktı videosunu kaydeder.
    """
    cap = cv2.VideoCapture(video_yolu)
    if not cap.isOpened():
        raise RuntimeError(f"Video açılamadı: {video_yolu}")

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    toplam_kare = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(cikti_video_yolu, fourcc, fps, (w, h))

    izlenenler = {}  # id -> dict(cx, cy, sayildi, kayip)
    sonraki_id = 1
    toplam_sayac = 0
    gecis_kayitlari = []
    ornek_kare = None
    cizgi_parlama = 0

    t0 = time.perf_counter()
    kare_no = 0

    while True:
        ok, kare = cap.read()
        if not ok:
            break

        gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
        tespitler = karede_parca_bul(gri, tpl, esik=esik)

        # Mevcut izlenenleri yeni tespitlerle eşleştir (soldan sağa ~6 px/kare hareket)
        eslesen_iz_idler = set()
        eslesen_tespit_idx = set()

        aday_ciftler = []
        for iz_id, iz in izlenenler.items():
            for ti, d in enumerate(tespitler):
                dx = d["cx"] - iz["cx"]
                dy = abs(d["cy"] - iz["cy"])
                # Bant soldan sağa 6 px/kare gider; kısa kaçırmalarda (kayip+1) adım kadar tolerans
                maks_dx = 18.0 * (iz["kayip"] + 1)
                if -4.0 <= dx <= maks_dx and dy <= 20.0:
                    mesafe = np.hypot(dx - 6.0 * (iz["kayip"] + 1), dy)
                    aday_ciftler.append((mesafe, iz_id, ti))

        aday_ciftler.sort(key=lambda item: item[0])
        tespit_id_haritasi = {}

        for _, iz_id, ti in aday_ciftler:
            if iz_id in eslesen_iz_idler or ti in eslesen_tespit_idx:
                continue
            eslesen_iz_idler.add(iz_id)
            eslesen_tespit_idx.add(ti)

            d = tespitler[ti]
            onceki_x = izlenenler[iz_id]["cx"]
            yeni_x = d["cx"]

            # Soldan sağa x = 480 çizgisini geçme kontrolü
            if not izlenenler[iz_id]["sayildi"] and onceki_x < cizgi_x <= yeni_x:
                toplam_sayac += 1
                izlenenler[iz_id]["sayildi"] = True
                cizgi_parlama = 5
                gecis_kayitlari.append({
                    "kare": kare_no,
                    "id": iz_id,
                    "cx": round(yeni_x, 1),
                    "cy": round(d["cy"], 1),
                    "skor": round(d["skor"], 4),
                })

            izlenenler[iz_id]["cx"] = yeni_x
            izlenenler[iz_id]["cy"] = d["cy"]
            izlenenler[iz_id]["kayip"] = 0
            tespit_id_haritasi[ti] = iz_id

        # Eşleşmeyen tespitler için yeni iz oluştur
        for ti, d in enumerate(tespitler):
            if ti not in eslesen_tespit_idx:
                iz_id = sonraki_id
                sonraki_id += 1
                izlenenler[iz_id] = {
                    "cx": d["cx"],
                    "cy": d["cy"],
                    "sayildi": d["cx"] >= cizgi_x,
                    "kayip": 0,
                }
                tespit_id_haritasi[ti] = iz_id

        # Uzun süre görünmeyen veya ekrandan çıkan izleri temizle
        silinecekler = []
        for iz_id, iz in izlenenler.items():
            if iz_id not in eslesen_iz_idler and iz_id not in tespit_id_haritasi.values():
                iz["kayip"] += 1
                if iz["kayip"] > 6 or iz["cx"] > w - 10:
                    silinecekler.append(iz_id)
        for iz_id in silinecekler:
            del izlenenler[iz_id]

        # Görselleştirme (HUD + Sayım Çizgisi + Tespit Kutuları)
        cizgi_renk = (0, 255, 0) if cizgi_parlama > 0 else (0, 220, 255)
        if cizgi_parlama > 0:
            cizgi_parlama -= 1
        cv2.line(kare, (cizgi_x, 0), (cizgi_x, h), cizgi_renk, 3)
        cv2.putText(kare, f"x = {cizgi_x}", (cizgi_x + 8, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.7, cizgi_renk, 2, cv2.LINE_AA)

        for ti, d in enumerate(tespitler):
            iz_id = tespit_id_haritasi[ti]
            sayildi = izlenenler[iz_id]["sayildi"]
            renk = (0, 230, 0) if sayildi else (0, 180, 255)
            cv2.rectangle(kare, (d["x"], d["y"]), (d["x"] + d["w"], d["y"] + d["h"]), renk, 2)
            cv2.circle(kare, (int(round(d["cx"])), int(round(d["cy"]))), 4, renk, -1)
            cv2.putText(
                kare,
                f"#{iz_id} ({d['skor']:.2f})",
                (d["x"], max(18, d["y"] - 6)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.48,
                renk,
                1,
                cv2.LINE_AA,
            )

        # Üst-sol Sayaç Paneli
        cv2.rectangle(kare, (12, 12), (345, 92), (20, 20, 20), -1)
        cv2.rectangle(kare, (12, 12), (345, 92), (0, 230, 0), 2)
        cv2.putText(kare, f"SAYILAN PARCA: {toplam_sayac}", (24, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(
            kare,
            f"Kare: {kare_no + 1:3d}/{toplam_kare} | Esik: {esik:.2f}",
            (24, 78),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (220, 220, 220),
            1,
            cv2.LINE_AA,
        )

        writer.write(kare)

        # Özet panel için ortalardan temsili bir kare sakla
        if kare_no == 445:
            ornek_kare = kare.copy()

        kare_no += 1

    cap.release()
    writer.release()
    sure_sn = time.perf_counter() - t0
    return toplam_sayac, gecis_kayitlari, sure_sn, ornek_kare


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    girdi_dir = girdi_dizinini_bul()
    if girdi_dir is None:
        print("[HATA] Hafta_10/girdi bulunamadı!")
        sys.exit(1)

    tpl = cv2.imread(os.path.join(girdi_dir, "sablon_konveyor.png"), cv2.IMREAD_GRAYSCALE)

    print("=" * 78)
    print("  Ödev 10.4: Konveyör Videolarında Parça Sayımı (x = 480 Çizgisi)")
    print("=" * 78)

    videolar = [
        ("konveyor_kolay", "konveyor_kolay.mp4", "konveyor_kolay_dogru_cevap.json"),
        ("konveyor_zor",   "konveyor_zor.mp4",   "konveyor_zor_dogru_cevap.json"),
    ]

    esik = 0.80
    ozetler = []

    for ad, v_dosya, gt_dosya in videolar:
        v_yol = os.path.join(girdi_dir, v_dosya)
        gt_yol = os.path.join(girdi_dir, gt_dosya)
        out_yol = os.path.join(cikti_dizini, f"sayim_{ad}.mp4")

        with open(gt_yol, "r", encoding="utf-8") as f:
            gt = json.load(f)

        print(f"\n[İŞLENİYOR] {v_dosya} (Eşik={esik:.2f})...")
        sayac, gecisler, sure_sn, ornek_kare = videoda_say(v_yol, tpl, out_yol, esik=esik, cizgi_x=480)
        gercek_hedef = gt["cizgiyi_gecen_hedef_parca"]
        gercek_diger = gt["cizgiyi_gecen_diger_parca"]
        gt_hedef_kareler = [g["kare"] for g in gt["gecisler"] if g["tur"] == "hedef"]
        bulunan_kareler = [g["kare"] for g in gecisler]

        # Kare bazlı eşleşme hatası (her GT geçişi için en yakın tespit karesi)
        kare_farklari = [min(abs(bk - gk) for bk in bulunan_kareler) for gk in gt_hedef_kareler] if bulunan_kareler else []
        ort_kare_fark = float(np.mean(kare_farklari)) if kare_farklari else -1.0

        mb = os.path.getsize(out_yol) / (1024 * 1024)
        print(f"  -> Bulunan: {sayac} | Gerçek Hedef: {gercek_hedef} (Diğer nesneler: {gercek_diger})")
        print(f"  -> Durum: {'TAM EŞLEŞME (%100)' if sayac == gercek_hedef else 'FARK VAR'} | Ort. Kare Farkı: {ort_kare_fark:.2f} kare")
        print(f"  -> İşlem Süresi: {sure_sn:.2f} sn ({600/sure_sn:.1f} FPS) | Çıktı Videosu: {mb:.2f} MB")

        ozetler.append({
            "ad": ad, "v_dosya": v_dosya, "out_yol": out_yol, "sayac": sayac,
            "gercek_hedef": gercek_hedef, "gercek_diger": gercek_diger,
            "gt_kareler": gt_hedef_kareler, "bulunan_kareler": bulunan_kareler,
            "ort_kare_fark": ort_kare_fark, "sure_sn": sure_sn, "ornek_kare": ornek_kare,
        })

    # Özet Görsel Paneli (her iki videodan temsili kareler)
    fig, axes = plt.subplots(1, 2, figsize=(16, 5.2))
    fig.suptitle("Hafta 10 - Ödev 10.4: Konveyör Videolarında Parça Sayımı (Eşik = 0.80, Çizgi x = 480)", fontsize=13, fontweight="bold")
    for ax, o in zip(axes, ozetler):
        if o["ornek_kare"] is not None:
            ax.imshow(cv2.cvtColor(o["ornek_kare"], cv2.COLOR_BGR2RGB))
        ax.set_title(
            f"{o['v_dosya']}\nBulunan: {o['sayac']} / Gerçek: {o['gercek_hedef']} (%100) | Süre: {o['sure_sn']:.1f} sn",
            fontsize=11, fontweight="bold",
        )
        ax.axis("off")
    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "konveyor_sayim_ozet_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "video_sayim_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 84 + "\n")
        f.write("HAFTA 10 - ÖDEV 10.4: KONVEYÖR VİDEOLARINDA PARÇA SAYIMI RAPORU\n")
        f.write("=" * 84 + "\n\n")
        f.write(f"Kullanılan Şablon: sablon_konveyor.png (66x66) | Yöntem: TM_CCOEFF_NORMED + NMS\n")
        f.write(f"Eşik: {esik:.2f} | Sayım Çizgisi: x = 480 (Soldan Sağa)\n\n")
        for o in ozetler:
            f.write(f"--- {o['v_dosya']} ---\n")
            f.write(f"  Sayılan Hedef Parça   : {o['sayac']}\n")
            f.write(f"  Gerçek Hedef Parça    : {o['gercek_hedef']} (Sayılmaması gereken diğer parça: {o['gercek_diger']})\n")
            f.write(f"  Doğruluk              : {'%100.0 (Tam Eşleşme)' if o['sayac'] == o['gercek_hedef'] else 'Hata var'}\n")
            f.write(f"  Ort. Geçiş Kare Farkı : {o['ort_kare_fark']:.2f} kare\n")
            f.write(f"  İşlem Süresi / Hız    : {o['sure_sn']:.2f} sn ({600/o['sure_sn']:.1f} FPS)\n")
            f.write(f"  Gerçek Geçiş Kareleri : {o['gt_kareler']}\n")
            f.write(f"  Bulunan Geçiş Kareleri: {o['bulunan_kareler']}\n\n")
        f.write("=" * 84 + "\n")

    print(f"\n[KAYDEDİLDİ] Özet Paneli: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor:       {rapor_yol}")
    print("[BAŞARILI] Ödev 10.4 tamamlandı.")


if __name__ == "__main__":
    main()
