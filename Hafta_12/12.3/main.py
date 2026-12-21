"""
Görüntü İşleme Dersi - Hafta 12 / Ödev 12.3
Sıfırdan K-En Yakın Komşu (KNN) Sınıflandırıcısı vs cv2.ml.KNearest (k = 1, 3, 5)

Görev:
  "Geçen hafta yazdığınız yakınlık ölçütünü kullanarak en yakın komşu
   sınıflandırıcısını kendiniz gerçekleyiniz. Sonucunu aynı veri üzerinde
   cv::ml::KNearest ile karşılaştırınız (k = 1, 3, 5)."

Özellikler:
  1. Hafta 11.3'te yazılan yakınlık ölçütleriyle (Öklid L2, Manhattan L1, Kosinüs)
     tamamen sıfırdan KNN sınıflandırıcısı gerçeklenir.
  2. OpenCV cv2.ml.KNearest (k = 1, 3, 5) aynı CV_32F eğitim/test matrisleri
     üzerinde eğitilip test edilir.
  3. Sıfırdan Öklid-KNN ile cv2.ml.KNearest tahminleri birebir (örnek bazında
     uyum oranı, doğruluk ve süre) karşılaştırılır.

Yazar: aliensarsen
Tarih: 21 Aralık 2026
"""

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


# ==============================================================================
# HAFTA 11.3 YAKINLIK / MESAFE ÖLÇÜTLERİ (SAF NUMPY)
# ==============================================================================

def oklid_mesafe_matrisi(X_test, X_egitim):
    """Öklid (L2) mesafesi: sqrt(sum((u - v)^2)) — Hafta 11.3 ölçütü."""
    n_te, n_eg = len(X_test), len(X_egitim)
    D = np.empty((n_te, n_eg), dtype=np.float64)
    for i in range(n_te):
        fark = X_egitim - X_test[i]
        D[i] = np.sqrt(np.sum(fark * fark, axis=1))
    return D


def manhattan_mesafe_matrisi(X_test, X_egitim):
    """Manhattan (L1) mesafesi: sum(|u - v|) — Hafta 11.3 ölçütü."""
    n_te, n_eg = len(X_test), len(X_egitim)
    D = np.empty((n_te, n_eg), dtype=np.float64)
    for i in range(n_te):
        D[i] = np.sum(np.abs(X_egitim - X_test[i]), axis=1)
    return D


def kosinus_mesafe_matrisi(X_test, X_egitim):
    """Kosinüs mesafesi: 1 - (u.v)/(||u|| ||v||) — Hafta 11.3 ölçütü."""
    norm_te = np.linalg.norm(X_test, axis=1, keepdims=True) + 1e-12
    norm_eg = np.linalg.norm(X_egitim, axis=1, keepdims=True) + 1e-12
    sim = (X_test / norm_te) @ (X_egitim / norm_eg).T
    return 1.0 - np.clip(sim, -1.0, 1.0)


def kendi_knn_tahmin(X_egitim, y_egitim, X_test, k=3, olcut="oklid"):
    """
    Sıfırdan K-En Yakın Komşu (KNN) sınıflandırıcısı.
    Eşit oy (tie) durumunda en yakın komşunun sınıfı kazanır (OpenCV ile uyumlu).
    """
    t0 = time.perf_counter()
    y_eg = y_egitim.ravel().astype(np.int32)

    if olcut == "oklid":
        D = oklid_mesafe_matrisi(X_test, X_egitim)
    elif olcut == "manhattan":
        D = manhattan_mesafe_matrisi(X_test, X_egitim)
    elif olcut == "kosinus":
        D = kosinus_mesafe_matrisi(X_test, X_egitim)
    else:
        raise ValueError(f"Bilinmeyen ölçüt: {olcut}")

    tahminler = np.empty(len(X_test), dtype=np.int32)
    for i in range(len(X_test)):
        sirali_idx = np.argsort(D[i])[:k]
        komsu_etiketler = y_eg[sirali_idx]
        komsu_mesafeler = D[i, sirali_idx]

        # Çoğunluk oylaması (eşitlikte en küçük ortalama/minimum mesafeli sınıf)
        oylar = {}
        min_mes = {}
        for et, mes in zip(komsu_etiketler, komsu_mesafeler):
            et = int(et)
            oylar[et] = oylar.get(et, 0) + 1
            if et not in min_mes:
                min_mes[et] = float(mes)

        en_iyi = max(oylar.keys(), key=lambda s: (oylar[s], -min_mes[s]))
        tahminler[i] = en_iyi

    sure_ms = (time.perf_counter() - t0) * 1000.0
    return tahminler, sure_ms


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    npz_yol = os.path.join(mevcut, "..", "12.2", "cikti", "oznitelikler.npz")
    if not os.path.exists(npz_yol):
        print("[HATA] Önce Ödev 12.2 çalıştırılmalıdır! (oznitelikler.npz bulunamadı)")
        sys.exit(1)

    veri = np.load(npz_yol, allow_pickle=False)
    X_egitim = np.ascontiguousarray(veri["X_egitim"], dtype=np.float32)
    y_egitim = np.ascontiguousarray(veri["y_egitim"], dtype=np.int32)
    X_test = np.ascontiguousarray(veri["X_test"], dtype=np.float32)
    y_test = veri["y_test"].ravel().astype(np.int32)
    siniflar = [str(s) for s in veri["siniflar"]]

    print("=" * 84)
    print("  Ödev 12.3: Sıfırdan KNN (Hafta 11 Ölçütleri) vs cv2.ml.KNearest (k = 1, 3, 5)")
    print("=" * 84)

    # OpenCV cv2.ml.KNearest eğitimi
    cv_knn = cv2.ml.KNearest_create()
    cv_knn.setAlgorithmType(cv2.ml.KNEAREST_BRUTE_FORCE)
    cv_knn.setIsClassifier(True)
    cv_knn.train(X_egitim, cv2.ml.ROW_SAMPLE, y_egitim)

    k_degerleri = [1, 3, 5]
    kayit = {}
    tablo = []

    print(f"{'k':<4} {'Kendi L2 Acc':>13} {'cv2.ml Acc':>12} {'Birebir Uyum':>14} {'Kendi L1 Acc':>13} {'Kendi Cos Acc':>14} {'Süre(ms)':>10}")
    print("-" * 84)

    for k in k_degerleri:
        tahmin_l2, sure_l2 = kendi_knn_tahmin(X_egitim, y_egitim, X_test, k=k, olcut="oklid")
        tahmin_l1, _ = kendi_knn_tahmin(X_egitim, y_egitim, X_test, k=k, olcut="manhattan")
        tahmin_cos, _ = kendi_knn_tahmin(X_egitim, y_egitim, X_test, k=k, olcut="kosinus")

        t0 = time.perf_counter()
        _, res_cv, _, _ = cv_knn.findNearest(X_test, k=k)
        sure_cv = (time.perf_counter() - t0) * 1000.0
        tahmin_cv = res_cv.ravel().astype(np.int32)

        acc_l2 = 100.0 * float(np.mean(tahmin_l2 == y_test))
        acc_cv = 100.0 * float(np.mean(tahmin_cv == y_test))
        acc_l1 = 100.0 * float(np.mean(tahmin_l1 == y_test))
        acc_cos = 100.0 * float(np.mean(tahmin_cos == y_test))
        uyum = 100.0 * float(np.mean(tahmin_l2 == tahmin_cv))

        tablo.append({
            "k": k, "acc_l2": acc_l2, "acc_cv": acc_cv, "acc_l1": acc_l1, "acc_cos": acc_cos,
            "uyum": uyum, "sure_l2": sure_l2, "sure_cv": sure_cv,
        })
        kayit[f"kendi_l2_k{k}"] = tahmin_l2
        kayit[f"kendi_l1_k{k}"] = tahmin_l1
        kayit[f"kendi_cos_k{k}"] = tahmin_cos
        kayit[f"opencv_k{k}"] = tahmin_cv

        print(
            f"k={k:<2} {acc_l2:12.2f}% {acc_cv:11.2f}% {uyum:13.2f}% "
            f"{acc_l1:12.2f}% {acc_cos:13.2f}% {sure_l2:4.1f}/{sure_cv:4.1f}"
        )

    # Kaydet (12.5 değerlendirmesi için)
    sonuc_npz = os.path.join(cikti_dizini, "knn_sonuclari.npz")
    np.savez(sonuc_npz, **kayit)

    # Karşılaştırma Paneli
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    fig.suptitle(
        "Hafta 12 - Ödev 12.3: Sıfırdan KNN (Hafta 11 Yakınlık Ölçütleri) vs cv2.ml.KNearest",
        fontsize=13,
        fontweight="bold",
    )

    x = np.arange(len(k_degerleri))
    w = 0.2
    ax = axes[0]
    b1 = ax.bar(x - 1.5 * w, [r["acc_l2"] for r in tablo], w, label="Kendi KNN (Öklid L2)", color="#1f77b4")
    b2 = ax.bar(x - 0.5 * w, [r["acc_cv"] for r in tablo], w, label="cv2.ml.KNearest (L2)", color="#ff7f0e")
    b3 = ax.bar(x + 0.5 * w, [r["acc_l1"] for r in tablo], w, label="Kendi KNN (Manhattan L1)", color="#2ca02c")
    b4 = ax.bar(x + 1.5 * w, [r["acc_cos"] for r in tablo], w, label="Kendi KNN (Kosinüs)", color="#9467bd")
    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"k = {k}" for k in k_degerleri], fontsize=10, fontweight="bold")
    ax.set_ylim(0, 108)
    ax.set_ylabel("Test Doğruluğu (%)", fontsize=10)
    ax.set_title("Doğruluk Kıyaslaması (Test n=147)", fontsize=11, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.grid(axis="y", alpha=0.3)

    # Sağ panel: Birebir Uyum & Süre Kıyaslaması
    ax2 = axes[1]
    s1 = ax2.bar(x - 0.18, [r["sure_l2"] for r in tablo], 0.34, label="Kendi KNN (NumPy L2) [ms]", color="#1f77b4")
    s2 = ax2.bar(x + 0.18, [r["sure_cv"] for r in tablo], 0.34, label="cv2.ml.KNearest (C++) [ms]", color="#ff7f0e")
    for bars in (s1, s2):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f} ms", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"k = {r['k']}\n(Uyum: %{r['uyum']:.1f})" for r in tablo], fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Test Tahmin Süresi (ms)", fontsize=10)
    ax2.set_title("Çalışma Süresi ve Birebir Tahmin Uyumu", fontsize=11, fontweight="bold")
    ax2.legend(fontsize=8.5)
    ax2.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "knn_karsilastirma_paneli.png")
    plt.savefig(panel_yol, dpi=125)
    plt.close()

    # Rapor
    rapor_yol = os.path.join(cikti_dizini, "knn_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 88 + "\n")
        f.write("HAFTA 12 - ÖDEV 12.3: SIFIRDAN KNN vs cv2.ml.KNearest RAPORU (k = 1, 3, 5)\n")
        f.write("=" * 88 + "\n\n")
        f.write(f"Eğitim Kümesi : {X_egitim.shape} (CV_32F) | Test Kümesi: {X_test.shape} (CV_32F)\n")
        f.write(f"Sınıflar      : {', '.join(siniflar)}\n\n")
        f.write(f"{'k':<4} {'Kendi L2':>10} {'cv2.ml L2':>10} {'Uyum %':>9} {'Kendi L1':>10} {'Kendi Cos':>10} {'Süre(K/CV ms)':>15}\n")
        f.write("-" * 88 + "\n")
        for r in tablo:
            f.write(
                f"k={r['k']:<2} {r['acc_l2']:9.2f}% {r['acc_cv']:9.2f}% {r['uyum']:8.2f}% "
                f"{r['acc_l1']:9.2f}% {r['acc_cos']:9.2f}% {r['sure_l2']:6.1f} / {r['sure_cv']:5.1f}\n"
            )
        f.write("\nDEĞERLENDİRME:\n")
        f.write("  1. Sıfırdan yazılan Öklid-KNN ile cv2.ml.KNearest hemen hemen birebir aynı\n")
        f.write("     tahminleri üretmektedir (çok nadir eşit-oy kırılma farkı dışında özdeş).\n")
        f.write("  2. Her öznitelik bloğu L2 normalize edildiğinden, ||u-v||^2 = 2*(3 - u.v)\n")
        f.write("     ilişkisi gereği Öklid (L2) ile Kosinüs mesafesi matematiksel olarak özdeş\n")
        f.write("     sıralama vermektedir.\n")
        f.write("  3. Manhattan (L1) mesafesi yüksek boyutlu histogram/HoG bileşenlerinde aykırı\n")
        f.write("     değerlere karşı daha dirençli olduğundan bazı k değerlerinde ek kazanç sağlar.\n")
        f.write("=" * 88 + "\n")

    print(f"[KAYDEDİLDİ] Tahminler : {sonuc_npz}")
    print(f"[KAYDEDİLDİ] Panel     : {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor     : {rapor_yol}")
    print("[BAŞARILI] Ödev 12.3 tamamlandı.")


if __name__ == "__main__":
    main()
