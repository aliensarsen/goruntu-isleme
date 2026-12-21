"""
Görüntü İşleme Dersi - Hafta 12 / Ödev 12.1
Caltech-101 Veri Kümesi Hazırlama ve Katmanlı (Stratified) Eğitim/Test Ayrımı

Görev:
  "Veri kümesi: Caltech-101 (https://data.caltech.edu/records/mzrjq-6wc02)
   Sınıflar: airplanes, Motorbikes, watch, bonsai, butterfly
   Her sınıftan en fazla 100 resim alınız. Resimleri sınıf oranlarını koruyarak
   %70 eğitim, %30 test olacak şekilde rastgele ayırınız. Rastgelelik tohumunu
   (seed) sabitleyiniz ve test resimlerini eğitimin hiçbir aşamasında kullanmayınız."

Yazar: aliensarsen
Tarih: 21 Aralık 2026
"""

import json
import os
import random
import sys

# Homebrew OpenCV (cv2.ml) + venv matplotlib uyumluluğu
for p in [
    "/opt/homebrew/lib/python3.14/site-packages",
    "/Users/aliensarsen/.gemini/antigravity/scratch/image_processing/.venv/lib/python3.14/site-packages",
]:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.append(p)

import cv2
import numpy as np
import matplotlib.pyplot as plt


SINIFLAR = ["airplanes", "Motorbikes", "watch", "bonsai", "butterfly"]
MAX_RESIM_SINIF = 100
EGITIM_ORANI = 0.70
SEED = 42


def veri_kokunu_bul():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    olasi = [
        os.path.join(mevcut, "..", "girdi", "caltech101"),
        os.path.join(os.getcwd(), "Hafta_12", "girdi", "caltech101"),
        os.path.join(os.getcwd(), "girdi", "caltech101"),
    ]
    for p in olasi:
        if os.path.isdir(p):
            return os.path.abspath(p)
    return None


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    veri_koku = veri_kokunu_bul()
    if veri_koku is None:
        print("[HATA] Caltech-101 girdi dizini bulunamadı!")
        sys.exit(1)

    print("=" * 78)
    print("  Ödev 12.1: Caltech-101 Katmanlı (Stratified) %70/%30 Eğitim-Test Ayrımı")
    print("=" * 78)
    print(f"[BİLGİ] Veri Kökü : {veri_koku}")
    print(f"[BİLGİ] Seed      : {SEED} | Sınıf Başı Maksimum: {MAX_RESIM_SINIF} | Oran: %70 / %30")

    rng = random.Random(SEED)
    egitim_listesi = []
    test_listesi = []
    sinif_ozet = []

    for etiket_id, sinif_adi in enumerate(SINIFLAR):
        sinif_dizini = os.path.join(veri_koku, sinif_adi)
        dosyalar = sorted(
            f for f in os.listdir(sinif_dizini)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".bmp"))
        )
        # Bozuk resim kontrolü
        gecerli = []
        for f in dosyalar:
            tam_yol = os.path.join(sinif_dizini, f)
            img = cv2.imread(tam_yol)
            if img is not None and img.size > 0:
                gecerli.append(os.path.join(sinif_adi, f))

        # Sabit seed ile karıştır ve en fazla 100 örnek al
        rng.shuffle(gecerli)
        secilen = gecerli[:MAX_RESIM_SINIF]

        n_toplam = len(secilen)
        n_egitim = int(round(n_toplam * EGITIM_ORANI))
        n_test = n_toplam - n_egitim

        egitim_ornekleri = secilen[:n_egitim]
        test_ornekleri = secilen[n_egitim:]

        for rel in egitim_ornekleri:
            egitim_listesi.append({"yol": rel, "etiket": etiket_id, "sinif": sinif_adi})
        for rel in test_ornekleri:
            test_listesi.append({"yol": rel, "etiket": etiket_id, "sinif": sinif_adi})

        sinif_ozet.append({
            "etiket": etiket_id,
            "sinif": sinif_adi,
            "mevcut": len(gecerli),
            "secilen": n_toplam,
            "egitim": n_egitim,
            "test": n_test,
            "egitim_yuzde": 100.0 * n_egitim / n_toplam,
            "test_yuzde": 100.0 * n_test / n_toplam,
        })
        print(
            f"  [{etiket_id}] {sinif_adi:<12} | Toplam: {n_toplam:3d} | "
            f"Eğitim: {n_egitim:3d} (%{100.0*n_egitim/n_toplam:4.1f}) | "
            f"Test: {n_test:2d} (%{100.0*n_test/n_toplam:4.1f})"
        )

    # Eğitim ve test kümelerinin kendi içinde karıştırılması (sabit seed)
    rng.shuffle(egitim_listesi)
    rng.shuffle(test_listesi)

    # Veri sızıntısı (data leakage) doğrulaması
    egitim_yollari = {x["yol"] for x in egitim_listesi}
    test_yollari = {x["yol"] for x in test_listesi}
    kesisim = egitim_yollari & test_yollari
    assert len(kesisim) == 0, f"HATA: Eğitim ve test arasında {len(kesisim)} ortak resim var!"

    n_eg_top = len(egitim_listesi)
    n_te_top = len(test_listesi)
    n_genel = n_eg_top + n_te_top
    print("-" * 78)
    print(
        f"  TOPLAM           | Toplam: {n_genel:3d} | "
        f"Eğitim: {n_eg_top:3d} (%{100.0*n_eg_top/n_genel:4.1f}) | "
        f"Test: {n_te_top:3d} (%{100.0*n_te_top/n_genel:4.1f}) | Kesişim: 0"
    )

    # JSON olarak kaydet (12.2, 12.3, 12.4 ve 12.5 tarafından aynen kullanılacak)
    ayrim_verisi = {
        "veri_kumesi": "Caltech-101 (https://data.caltech.edu/records/mzrjq-6wc02)",
        "seed": SEED,
        "egitim_orani": EGITIM_ORANI,
        "max_resim_sinif": MAX_RESIM_SINIF,
        "siniflar": SINIFLAR,
        "ozet": sinif_ozet,
        "egitim": egitim_listesi,
        "test": test_listesi,
    }
    json_yol = os.path.join(cikti_dizini, "veri_ayrimi.json")
    with open(json_yol, "w", encoding="utf-8") as f:
        json.dump(ayrim_verisi, f, ensure_ascii=False, indent=2)

    # Görselleştirme 1: 5x5 Sınıf Örnekleri Paneli (Eğitim setinden her sınıftan 5 örnek)
    fig, axes = plt.subplots(5, 5, figsize=(13, 11.5))
    fig.suptitle(
        "Hafta 12 - Ödev 12.1: Caltech-101 5 Hedef Sınıf Örnek Görüntüleri (Eğitim Kümesinden)",
        fontsize=13.5,
        fontweight="bold",
    )
    for row, sinif_adi in enumerate(SINIFLAR):
        ornekler = [x for x in egitim_listesi if x["sinif"] == sinif_adi][:5]
        for col, item in enumerate(ornekler):
            bgr = cv2.imread(os.path.join(veri_koku, item["yol"]))
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            axes[row, col].imshow(rgb)
            if col == 0:
                axes[row, col].set_ylabel(
                    f"[{row}] {sinif_adi}\n({sinif_ozet[row]['egitim']} eğ / {sinif_ozet[row]['test']} test)",
                    fontsize=9.5,
                    fontweight="bold",
                )
            axes[row, col].set_title(os.path.basename(item["yol"]), fontsize=8)
            axes[row, col].set_xticks([])
            axes[row, col].set_yticks([])

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    ornek_panel = os.path.join(cikti_dizini, "sinif_ornekleri_paneli.png")
    plt.savefig(ornek_panel, dpi=125)
    plt.close()

    # Görselleştirme 2: Katmanlı Dağılım Grafiği
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = np.arange(len(SINIFLAR))
    w = 0.36
    eg_say = [s["egitim"] for s in sinif_ozet]
    te_say = [s["test"] for s in sinif_ozet]
    b1 = ax.bar(x - w / 2, eg_say, w, label=f"Eğitim (%70, n={n_eg_top})", color="#1f77b4")
    b2 = ax.bar(x + w / 2, te_say, w, label=f"Test (%30, n={n_te_top})", color="#ff7f0e")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{int(h)}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(SINIFLAR, fontsize=10, fontweight="bold")
    ax.set_ylabel("Resim Sayısı", fontsize=10)
    ax.set_ylim(0, 84)
    ax.set_title(f"Katmanlı (Stratified) Eğitim / Test Sınıf Dağılımı (seed={SEED}, Kesişim=0)", fontsize=12, fontweight="bold")
    ax.legend(fontsize=9.5)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    dagilim_yol = os.path.join(cikti_dizini, "egitim_test_dagilimi.png")
    plt.savefig(dagilim_yol, dpi=125)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "veri_ayrimi_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 82 + "\n")
        f.write("HAFTA 12 - ÖDEV 12.1: CALTECH-101 VERİ KÜMESİ HAZIRLAMA VE AYRIM RAPORU\n")
        f.write("=" * 82 + "\n\n")
        f.write("Veri Kümesi       : Caltech-101 (https://data.caltech.edu/records/mzrjq-6wc02)\n")
        f.write(f"Rastgelelik Tohumu: SEED = {SEED}\n")
        f.write(f"Sınıf Başı Üst Sn.: {MAX_RESIM_SINIF} resim\n")
        f.write(f"Katmanlı Ayrım    : %70 Eğitim / %30 Test (sınıf oranları korunmuştur)\n")
        f.write("Veri Sızıntısı    : Eğitim ∩ Test = ∅ (0 ortak dosya doğrulandı)\n\n")
        f.write(f"{'ID':<4} {'Sınıf':<14} {'Seçilen':>8} {'Eğitim':>8} {'Test':>8} {'Eğitim %':>10} {'Test %':>9}\n")
        f.write("-" * 82 + "\n")
        for s in sinif_ozet:
            f.write(
                f"{s['etiket']:<4} {s['sinif']:<14} {s['secilen']:8d} {s['egitim']:8d} "
                f"{s['test']:8d} {s['egitim_yuzde']:9.1f}% {s['test_yuzde']:8.1f}%\n"
            )
        f.write("-" * 82 + "\n")
        f.write(
            f"{'TOP':<4} {'5 Sınıf':<14} {n_genel:8d} {n_eg_top:8d} {n_te_top:8d} "
            f"{100.0*n_eg_top/n_genel:9.1f}% {100.0*n_te_top/n_genel:8.1f}%\n"
        )
        f.write("=" * 82 + "\n")

    print(f"[KAYDEDİLDİ] Ayrım JSON : {json_yol}")
    print(f"[KAYDEDİLDİ] Örnekler   : {ornek_panel}")
    print(f"[KAYDEDİLDİ] Dağılım    : {dagilim_yol}")
    print(f"[KAYDEDİLDİ] Rapor      : {rapor_yol}")
    print("[BAŞARILI] Ödev 12.1 tamamlandı.")


if __name__ == "__main__":
    main()
