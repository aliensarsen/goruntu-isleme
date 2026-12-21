"""
Görüntü İşleme Dersi - Hafta 12 / Ödev 12.4
cv2.ml.SVM (Linear & RBF — trainAuto) ve cv2.ml.RTrees Eğitimi, Kayıt ve Yükleme

Görev:
  "Aynı özniteliklerle cv::ml::SVM ve cv::ml::RTrees modellerini eğitiniz.
   SVM için doğrusal ve RBF çekirdeklerini deneyiniz, parametreleri trainAuto
   ile seçiniz. Eğitilen modelleri dosyaya kaydedip test aşamasında dosyadan
   yükleyiniz."

Özellikler:
  1. cv2.ml.SVM (SVM_LINEAR) -> trainAuto (kFold=5) ile C hiperparametresi seçilir.
  2. cv2.ml.SVM (SVM_RBF)    -> trainAuto (kFold=5) ile (C, gamma) çifti seçilir.
  3. cv2.ml.RTrees           -> 250 ağaçlı Rastgele Orman eğitilir.
  4. Tüm modeller XML dosyasına kaydedilir (cikti/modeller/*.xml), bellekten silinir,
     test aşamasında diskten yeniden yüklenir (SVM_load / RTrees_load) ve kayıt
     öncesi/sonrası tahmin özdeşliği (%100) doğrulanır.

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


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    model_dizini = os.path.join(cikti_dizini, "modeller")
    os.makedirs(model_dizini, exist_ok=True)

    npz_yol = os.path.join(mevcut, "..", "12.2", "cikti", "oznitelikler.npz")
    if not os.path.exists(npz_yol):
        print("[HATA] Önce Ödev 12.2 çalıştırılmalıdır!")
        sys.exit(1)

    veri = np.load(npz_yol, allow_pickle=False)
    X_egitim = np.ascontiguousarray(veri["X_egitim"], dtype=np.float32)
    y_egitim = np.ascontiguousarray(veri["y_egitim"], dtype=np.int32)
    X_test = np.ascontiguousarray(veri["X_test"], dtype=np.float32)
    y_test = veri["y_test"].ravel().astype(np.int32)
    siniflar = [str(s) for s in veri["siniflar"]]

    print("=" * 86)
    print("  Ödev 12.4: cv2.ml.SVM (Linear & RBF — trainAuto) ve cv2.ml.RTrees (Kaydet/Yükle)")
    print("=" * 86)

    sonuclar = []
    tahmin_kayit = {}

    # --------------------------------------------------------------------------
    # 1. cv2.ml.SVM — Doğrusal Çekirdek (SVM_LINEAR) + trainAuto
    # --------------------------------------------------------------------------
    t0 = time.perf_counter()
    svm_lin = cv2.ml.SVM_create()
    svm_lin.setType(cv2.ml.SVM_C_SVC)
    svm_lin.setKernel(cv2.ml.SVM_LINEAR)
    svm_lin.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 2000, 1e-6))
    svm_lin.trainAuto(X_egitim, cv2.ml.ROW_SAMPLE, y_egitim, kFold=5)
    t_eg_lin = time.perf_counter() - t0

    _, pred_lin_once = svm_lin.predict(X_test)
    pred_lin_once = pred_lin_once.ravel().astype(np.int32)

    lin_dosya = os.path.join(model_dizini, "svm_linear.xml")
    svm_lin.save(lin_dosya)
    del svm_lin

    # Diskten yükle ve test et
    t1 = time.perf_counter()
    svm_lin_yuklu = cv2.ml.SVM_load(lin_dosya)
    _, pred_lin = svm_lin_yuklu.predict(X_test)
    t_te_lin = (time.perf_counter() - t1) * 1000.0
    pred_lin = pred_lin.ravel().astype(np.int32)
    assert np.array_equal(pred_lin_once, pred_lin), "SVM Linear kayıt/yükleme uyuşmazlığı!"

    acc_lin = 100.0 * float(np.mean(pred_lin == y_test))
    boyut_lin = os.path.getsize(lin_dosya) / 1024.0
    sonuclar.append({
        "model": "SVM (Linear, trainAuto)",
        "dosya": "modeller/svm_linear.xml",
        "boyut_kb": boyut_lin,
        "parametreler": f"C={svm_lin_yuklu.getC():.4g}",
        "egitim_sn": t_eg_lin,
        "test_ms": t_te_lin,
        "dogruluk": acc_lin,
        "yukleme_dogrulama": "100% Eşleşti",
    })
    tahmin_kayit["svm_linear"] = pred_lin
    print(f"  [1] SVM (Linear) | C={svm_lin_yuklu.getC():.4g} | Acc: {acc_lin:6.2f}% | Eğitim: {t_eg_lin:5.2f} sn | Dosya: {boyut_lin:6.1f} KB (Diskten Yüklendi ✓)")

    # --------------------------------------------------------------------------
    # 2. cv2.ml.SVM — RBF Çekirdek (SVM_RBF) + trainAuto
    # --------------------------------------------------------------------------
    t0 = time.perf_counter()
    svm_rbf = cv2.ml.SVM_create()
    svm_rbf.setType(cv2.ml.SVM_C_SVC)
    svm_rbf.setKernel(cv2.ml.SVM_RBF)
    svm_rbf.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 2000, 1e-6))
    svm_rbf.trainAuto(X_egitim, cv2.ml.ROW_SAMPLE, y_egitim, kFold=5)
    t_eg_rbf = time.perf_counter() - t0

    _, pred_rbf_once = svm_rbf.predict(X_test)
    pred_rbf_once = pred_rbf_once.ravel().astype(np.int32)

    rbf_dosya = os.path.join(model_dizini, "svm_rbf.xml")
    svm_rbf.save(rbf_dosya)
    del svm_rbf

    t1 = time.perf_counter()
    svm_rbf_yuklu = cv2.ml.SVM_load(rbf_dosya)
    _, pred_rbf = svm_rbf_yuklu.predict(X_test)
    t_te_rbf = (time.perf_counter() - t1) * 1000.0
    pred_rbf = pred_rbf.ravel().astype(np.int32)
    assert np.array_equal(pred_rbf_once, pred_rbf), "SVM RBF kayıt/yükleme uyuşmazlığı!"

    acc_rbf = 100.0 * float(np.mean(pred_rbf == y_test))
    boyut_rbf = os.path.getsize(rbf_dosya) / 1024.0
    sonuclar.append({
        "model": "SVM (RBF, trainAuto)",
        "dosya": "modeller/svm_rbf.xml",
        "boyut_kb": boyut_rbf,
        "parametreler": f"C={svm_rbf_yuklu.getC():.4g}, gamma={svm_rbf_yuklu.getGamma():.4g}",
        "egitim_sn": t_eg_rbf,
        "test_ms": t_te_rbf,
        "dogruluk": acc_rbf,
        "yukleme_dogrulama": "100% Eşleşti",
    })
    tahmin_kayit["svm_rbf"] = pred_rbf
    print(f"  [2] SVM (RBF)    | C={svm_rbf_yuklu.getC():.4g}, gamma={svm_rbf_yuklu.getGamma():.4g} | Acc: {acc_rbf:6.2f}% | Eğitim: {t_eg_rbf:5.2f} sn | Dosya: {boyut_rbf:6.1f} KB (Diskten Yüklendi ✓)")

    # --------------------------------------------------------------------------
    # 3. cv2.ml.RTrees (Random Forest)
    # --------------------------------------------------------------------------
    cv2.setRNGSeed(42)
    t0 = time.perf_counter()
    rt = cv2.ml.RTrees_create()
    rt.setMaxDepth(12)
    rt.setMinSampleCount(2)
    rt.setMaxCategories(len(siniflar))
    rt.setActiveVarCount(int(np.sqrt(X_egitim.shape[1])))  # ~47 öznitelik / bölünme
    rt.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 250, 1e-4))
    rt.train(X_egitim, cv2.ml.ROW_SAMPLE, y_egitim)
    t_eg_rt = time.perf_counter() - t0

    _, pred_rt_once = rt.predict(X_test)
    pred_rt_once = pred_rt_once.ravel().astype(np.int32)

    rt_dosya = os.path.join(model_dizini, "rtrees.xml")
    rt.save(rt_dosya)
    del rt

    t1 = time.perf_counter()
    rt_yuklu = cv2.ml.RTrees_load(rt_dosya)
    _, pred_rt = rt_yuklu.predict(X_test)
    t_te_rt = (time.perf_counter() - t1) * 1000.0
    pred_rt = pred_rt.ravel().astype(np.int32)
    assert np.array_equal(pred_rt_once, pred_rt), "RTrees kayıt/yükleme uyuşmazlığı!"

    acc_rt = 100.0 * float(np.mean(pred_rt == y_test))
    boyut_rt = os.path.getsize(rt_dosya) / 1024.0
    sonuclar.append({
        "model": "RTrees (Random Forest)",
        "dosya": "modeller/rtrees.xml",
        "boyut_kb": boyut_rt,
        "parametreler": f"ağaç=250, maxDepth=12, activeVar={int(np.sqrt(X_egitim.shape[1]))}",
        "egitim_sn": t_eg_rt,
        "test_ms": t_te_rt,
        "dogruluk": acc_rt,
        "yukleme_dogrulama": "100% Eşleşti",
    })
    tahmin_kayit["rtrees"] = pred_rt
    print(f"  [3] RTrees       | ağaç=250, maxDepth=12 | Acc: {acc_rt:6.2f}% | Eğitim: {t_eg_rt:5.2f} sn | Dosya: {boyut_rt:6.1f} KB (Diskten Yüklendi ✓)")

    # Sonuçları kaydet
    np.savez(os.path.join(cikti_dizini, "model_sonuclari.npz"), **tahmin_kayit)
    with open(os.path.join(cikti_dizini, "model_ozeti.json"), "w", encoding="utf-8") as f:
        json.dump(sonuclar, f, ensure_ascii=False, indent=2)

    # Karşılaştırma Paneli
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    fig.suptitle(
        "Hafta 12 - Ödev 12.4: cv2.ml.SVM (Linear & RBF — trainAuto) ve cv2.ml.RTrees Sonuçları",
        fontsize=13,
        fontweight="bold",
    )
    adlar = [s["model"] for s in sonuclar]
    renkler = ["#1f77b4", "#d62728", "#2ca02c"]

    b1 = axes[0].bar(adlar, [s["dogruluk"] for s in sonuclar], color=renkler, width=0.52)
    for bar, s in zip(b1, sonuclar):
        h = bar.get_height()
        axes[0].text(
            bar.get_x() + bar.get_width() / 2, h + 1.0,
            f"%{h:.2f}\n({s['parametreler']})",
            ha="center", va="bottom", fontsize=8, fontweight="bold",
        )
    axes[0].set_ylim(0, 112)
    axes[0].set_ylabel("Test Doğruluğu (%)", fontsize=10)
    axes[0].set_title("Diskten Yüklenen Modellerin Test Doğruluğu", fontsize=11, fontweight="bold")
    axes[0].grid(axis="y", alpha=0.3)

    b2 = axes[1].bar(adlar, [s["egitim_sn"] for s in sonuclar], color=renkler, width=0.52)
    for bar, s in zip(b2, sonuclar):
        h = bar.get_height()
        axes[1].text(
            bar.get_x() + bar.get_width() / 2, h + 0.08,
            f"{h:.2f} sn\n({s['boyut_kb']:.0f} KB XML)",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold",
        )
    axes[1].set_ylabel("Eğitim / trainAuto Süresi (saniye)", fontsize=10)
    axes[1].set_title("Eğitim Süresi ve Kaydedilen XML Model Boyutu", fontsize=11, fontweight="bold")
    axes[1].grid(axis="y", alpha=0.3)

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "svm_rtrees_paneli.png")
    plt.savefig(panel_yol, dpi=125)
    plt.close()

    # Rapor
    rapor_yol = os.path.join(cikti_dizini, "svm_rtrees_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 94 + "\n")
        f.write("HAFTA 12 - ÖDEV 12.4: cv2.ml.SVM (trainAuto) VE cv2.ml.RTrees EĞİTİM/YÜKLEME RAPORU\n")
        f.write("=" * 94 + "\n\n")
        f.write(f"Eğitim Matrisi: {X_egitim.shape} (CV_32F) | Test Matrisi: {X_test.shape} (CV_32F)\n\n")
        f.write(f"{'Model':<25} {'Test Acc':>9} {'Eğitim(s)':>10} {'Test(ms)':>10} {'XML(KB)':>9}  {'Seçilen Parametreler'}\n")
        f.write("-" * 94 + "\n")
        for s in sonuclar:
            f.write(
                f"{s['model']:<25} {s['dogruluk']:8.2f}% {s['egitim_sn']:10.2f} "
                f"{s['test_ms']:10.2f} {s['boyut_kb']:9.1f}  {s['parametreler']}\n"
            )
        f.write("\nMODEL KAYIT / YÜKLEME DOĞRULAMASI:\n")
        f.write("  - Tüm modeller XML olarak diske kaydedilmiş, bellekten silinmiş ve test aşamasında\n")
        f.write("    cv2.ml.SVM_load / cv2.ml.RTrees_load ile yüklenerek %100 özdeş tahmin doğrulaması yapılmıştır.\n")
        f.write("=" * 94 + "\n")

    print(f"[KAYDEDİLDİ] Panel : {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor : {rapor_yol}")
    print("[BAŞARILI] Ödev 12.4 tamamlandı.")


if __name__ == "__main__":
    main()
