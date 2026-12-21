"""
Görüntü İşleme Dersi - Hafta 12 / Ödev 12.5
Model Değerlendirme, Karışıklık Matrisleri, Öznitelik Ablation Tablosu ve Hata Analizi

Görev:
  "Test kümesinde her model için doğruluk oranını ve karışıklık matrisini
   (confusion matrix) hesaplayınız. En iyi modeli yalnız renk, yalnız LBP,
   yalnız HoG ve hepsi birlikte olacak şekilde yeniden eğitip sonuçları bir
   tabloda veriniz. Yanlış sınıflandırılan en az 5 resmi gösterip hatanın
   olası nedenini yazınız."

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


def karisiklik_matrisi(y_gercek, y_tahmin, n_sinif):
    cm = np.zeros((n_sinif, n_sinif), dtype=np.int32)
    for g, t in zip(y_gercek, y_tahmin):
        cm[int(g), int(t)] += 1
    return cm


def metrikler_hesapla(y_gercek, y_tahmin, n_sinif):
    cm = karisiklik_matrisi(y_gercek, y_tahmin, n_sinif)
    acc = 100.0 * float(np.trace(cm)) / float(np.sum(cm))
    precs, recs, f1s = [], [], []
    for c in range(n_sinif):
        tp = float(cm[c, c])
        fp = float(np.sum(cm[:, c]) - tp)
        fn = float(np.sum(cm[c, :]) - tp)
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
        precs.append(p); recs.append(r); f1s.append(f1)
    return {
        "cm": cm,
        "acc": acc,
        "macro_p": 100.0 * float(np.mean(precs)),
        "macro_r": 100.0 * float(np.mean(recs)),
        "macro_f1": 100.0 * float(np.mean(f1s)),
        "sinif_acc": [100.0 * cm[c, c] / max(1, int(np.sum(cm[c, :]))) for c in range(n_sinif)],
    }


def hata_nedeni_yorumla(bgr, gercek_sinif, tahmin_sinif):
    """Yanlış sınıflandırılan görüntünün fiziksel/görsel özelliklerinden olası hata nedenini üretir."""
    h, w = bgr.shape[:2]
    en_boy = w / max(1, h)
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    ort_doy = float(hsv[:, :, 1].mean())
    ort_par = float(gri.mean())
    kenar_orani = float(np.mean(cv2.Canny(gri, 60, 140) > 0))
    renksiz_mi = float(np.mean(np.abs(bgr[:, :, 0].astype(np.float32) - bgr[:, :, 2].astype(np.float32)))) < 5.0

    nedenler = []
    if renksiz_mi or ort_doy < 35.0:
        nedenler.append("düşük renk doygunluğu/gri ton baskınlığı (renk histogramı ayırt ediciliği düşmüş)")
    if en_boy > 1.65 or en_boy < 0.65:
        nedenler.append(f"aşırı en-boy oranı ({en_boy:.2f}) 128×128'e zorlanırken HoG kontur geometrisini bozmuş")
    if kenar_orani > 0.22:
        nedenler.append(f"karmaşık/yüksek dokulu arka plan (kenar oranı %{kenar_orani*100:.1f}) LBP ve HoG'u gürültülemiş")
    elif kenar_orani < 0.08:
        nedenler.append(f"zayıf kenar kontrastı (%{kenar_orani*100:.1f}) nedeniyle nesne konturu belirginleşememiş")
    if ort_par > 195:
        nedenler.append("çok parlak/beyaz zemin baskınlığı")
    elif ort_par < 65:
        nedenler.append("karanlık aydınlatma ve düşük kontrast")

    cift_notlari = {
        ("butterfly", "bonsai"): "kelebeğin yaprak/dal üzerinde bulunması bonsai dokusuyla örtüşüyor",
        ("bonsai", "butterfly"): "bonsai yaprak/renk dağılımı doğal zeminli kelebek örneklerine benziyor",
        ("watch", "butterfly"): "saat kadranının dairesel/simetrik deseni kelebek kanat gradyanlarıyla karışmış",
        ("watch", "bonsai"): "saat arka plan dokusu/çerçevesi bonsai örnekleriyle benzeşmiş",
        ("watch", "Motorbikes"): "metalik/koyu dairesel kadran geometrisi motosiklet tekeri HoG örüntüsüne benziyor",
        ("Motorbikes", "watch"): "yakın çekim metalik gövde/teker detayı saat dokusuna benziyor",
        ("airplanes", "watch"): "olağandışı bakış açısı veya sade açık zemin tipik yatay uçak HoG silüetinden sapmış",
        ("butterfly", "watch"): "merkezde simetrik dairesel kanat/gövde yerleşimi saat kadranıyla örtüşmüş",
        ("bonsai", "watch"): "saksı ve tek merkezli nesne yerleşimi saat kadranıyla benzer blok enerjisi üretmiş",
    }
    if (gercek_sinif, tahmin_sinif) in cift_notlari:
        nedenler.insert(0, cift_notlari[(gercek_sinif, tahmin_sinif)])
    elif not nedenler:
        nedenler.append("alışılmadık nesne pozu/ölçeği nedeniyle HoG uzamsal blokları diğer sınıfla örtüşmüş")

    return "; ".join(nedenler[:2]).capitalize() + "."


def en_iyi_modeli_egit_ve_test_et(en_iyi_ad, X_eg, y_eg, X_te):
    """Ablation çalışması için en iyi model mimarisini sıfırdan yalnızca eğitim kümesiyle eğitir."""
    X_eg = np.ascontiguousarray(X_eg, dtype=np.float32)
    y_eg = np.ascontiguousarray(y_eg, dtype=np.int32)
    X_te = np.ascontiguousarray(X_te, dtype=np.float32)

    if "RBF" in en_iyi_ad:
        m = cv2.ml.SVM_create()
        m.setType(cv2.ml.SVM_C_SVC)
        m.setKernel(cv2.ml.SVM_RBF)
        m.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 2000, 1e-6))
        m.trainAuto(X_eg, cv2.ml.ROW_SAMPLE, y_eg, kFold=5)
        _, pred = m.predict(X_te)
        param = f"C={m.getC():.4g}, γ={m.getGamma():.4g}"
        return pred.ravel().astype(np.int32), param
    elif "Linear" in en_iyi_ad:
        m = cv2.ml.SVM_create()
        m.setType(cv2.ml.SVM_C_SVC)
        m.setKernel(cv2.ml.SVM_LINEAR)
        m.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 2000, 1e-6))
        m.trainAuto(X_eg, cv2.ml.ROW_SAMPLE, y_eg, kFold=5)
        _, pred = m.predict(X_te)
        param = f"C={m.getC():.4g}"
        return pred.ravel().astype(np.int32), param
    else:
        cv2.setRNGSeed(42)
        m = cv2.ml.RTrees_create()
        m.setMaxDepth(12)
        m.setMinSampleCount(2)
        m.setMaxCategories(5)
        m.setActiveVarCount(max(1, int(np.sqrt(X_eg.shape[1]))))
        m.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER + cv2.TERM_CRITERIA_EPS, 250, 1e-4))
        m.train(X_eg, cv2.ml.ROW_SAMPLE, y_eg)
        _, pred = m.predict(X_te)
        return pred.ravel().astype(np.int32), "ağaç=250"


def main():
    mevcut = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    veri_koku = os.path.abspath(os.path.join(mevcut, "..", "girdi", "caltech101"))
    oz_yol = os.path.join(mevcut, "..", "12.2", "cikti", "oznitelikler.npz")
    knn_yol = os.path.join(mevcut, "..", "12.3", "cikti", "knn_sonuclari.npz")
    mod_dizini = os.path.join(mevcut, "..", "12.4", "cikti", "modeller")

    oz = np.load(oz_yol, allow_pickle=False)
    knn_ver = np.load(knn_yol, allow_pickle=False)

    X_egitim = np.ascontiguousarray(oz["X_egitim"], dtype=np.float32)
    y_egitim = np.ascontiguousarray(oz["y_egitim"], dtype=np.int32)
    X_test = np.ascontiguousarray(oz["X_test"], dtype=np.float32)
    y_test = oz["y_test"].ravel().astype(np.int32)
    yol_test = [str(p) for p in oz["yol_test"]]
    siniflar = [str(s) for s in oz["siniflar"]]
    n_sinif = len(siniflar)

    d_renk = oz["dilim_renk"]
    d_lbp = oz["dilim_lbp"]
    d_hog = oz["dilim_hog"]

    # 12.4'te diske kaydedilen modelleri dosyadan yükle
    svm_lin = cv2.ml.SVM_load(os.path.join(mod_dizini, "svm_linear.xml"))
    svm_rbf = cv2.ml.SVM_load(os.path.join(mod_dizini, "svm_rbf.xml"))
    rtrees = cv2.ml.RTrees_load(os.path.join(mod_dizini, "rtrees.xml"))

    modeller_tahmin = [
        ("Kendi KNN (L2, k=1)", knn_ver["kendi_l2_k1"]),
        ("Kendi KNN (L2, k=3)", knn_ver["kendi_l2_k3"]),
        ("Kendi KNN (L2, k=5)", knn_ver["kendi_l2_k5"]),
        ("cv2.ml.KNearest (k=1)", knn_ver["opencv_k1"]),
        ("cv2.ml.KNearest (k=3)", knn_ver["opencv_k3"]),
        ("cv2.ml.KNearest (k=5)", knn_ver["opencv_k5"]),
        ("cv2.ml.SVM (Linear)", svm_lin.predict(X_test)[1].ravel().astype(np.int32)),
        ("cv2.ml.SVM (RBF)", svm_rbf.predict(X_test)[1].ravel().astype(np.int32)),
        ("cv2.ml.RTrees", rtrees.predict(X_test)[1].ravel().astype(np.int32)),
    ]

    print("=" * 90)
    print("  Ödev 12.5: Tüm Modellerin Değerlendirmesi, Confusion Matrix, Ablation & Hata Analizi")
    print("=" * 90)
    print(f"{'Model':<26} {'Doğruluk':>10} {'Macro-P':>10} {'Macro-R':>10} {'Macro-F1':>10} {'Hata Sayısı':>12}")
    print("-" * 90)

    degerlendirmeler = []
    for ad, pred in modeller_tahmin:
        m = metrikler_hesapla(y_test, pred, n_sinif)
        hata_n = int(np.sum(pred != y_test))
        degerlendirmeler.append({"ad": ad, "pred": pred, "hata_n": hata_n, **m})
        print(
            f"{ad:<26} {m['acc']:9.2f}% {m['macro_p']:9.2f}% {m['macro_r']:9.2f}% "
            f"{m['macro_f1']:9.2f}% {hata_n:8d}/{len(y_test)}"
        )

    # En iyi modeli seç (eşitlikte SVM RBF/Linear öncelikli)
    en_iyi = max(degerlendirmeler, key=lambda d: (d["acc"], d["macro_f1"], "SVM" in d["ad"]))
    print("-" * 90)
    print(f"[EN İYİ MODEL] {en_iyi['ad']} -> Test Doğruluğu: %{en_iyi['acc']:.2f} (Macro-F1: %{en_iyi['macro_f1']:.2f}, Hata: {en_iyi['hata_n']}/{len(y_test)})")

    # --------------------------------------------------------------------------
    # 2. ÖZNİTELİK ABLATION ÇALIŞMASI (Yalnız Renk, Yalnız LBP, Yalnız HoG, Hepsi)
    # --------------------------------------------------------------------------
    print("\n[ABLATION] En İyi Modelin Öznitelik Gruplarına Göre Yeniden Eğitimi:")
    gruplar = [
        ("Yalnız Renk (176-B)", slice(int(d_renk[0]), int(d_renk[1]))),
        ("Yalnız LBP (295-B)", slice(int(d_lbp[0]), int(d_lbp[1]))),
        ("Yalnız HoG (1.764-B)", slice(int(d_hog[0]), int(d_hog[1]))),
        ("Hepsi Birlikte (2.235-B)", slice(0, X_egitim.shape[1])),
    ]
    ablation_sonuclari = []
    print(f"{'Öznitelik Grubu':<26} {'Boyut':>7} {'Doğruluk':>10} {'Macro-F1':>10} {'Parametreler':<22} {'Süre(s)':>8}")
    print("-" * 90)
    for g_ad, dilim in gruplar:
        t0 = time.perf_counter()
        X_eg_sub = X_egitim[:, dilim]
        X_te_sub = X_test[:, dilim]
        pred_sub, param_sub = en_iyi_modeli_egit_ve_test_et(en_iyi["ad"], X_eg_sub, y_egitim, X_te_sub)
        sure_s = time.perf_counter() - t0
        m_sub = metrikler_hesapla(y_test, pred_sub, n_sinif)
        ablation_sonuclari.append({
            "grup": g_ad, "boyut": X_eg_sub.shape[1], "param": param_sub, "sure_s": sure_s, **m_sub
        })
        print(f"{g_ad:<26} {X_eg_sub.shape[1]:7d} {m_sub['acc']:9.2f}% {m_sub['macro_f1']:9.2f}% {param_sub:<22} {sure_s:7.2f}")

    # --------------------------------------------------------------------------
    # 3. GÖRSELLEŞTİRME 1: 5 Temel Modelin Confusion Matrix Paneli
    # --------------------------------------------------------------------------
    secili_modeller = [
        degerlendirmeler[0],  # Kendi KNN k=1 (veya en iyi KNN)
        degerlendirmeler[4],  # cv2.ml.KNearest k=3
        degerlendirmeler[6],  # SVM Linear
        degerlendirmeler[7],  # SVM RBF
        degerlendirmeler[8],  # RTrees
    ]
    # Kendi KNN içinden en iyi k'yi gösterelim
    en_iyi_kendi_knn = max(degerlendirmeler[:3], key=lambda d: d["acc"])
    en_iyi_cv_knn = max(degerlendirmeler[3:6], key=lambda d: d["acc"])
    secili_modeller = [en_iyi_kendi_knn, en_iyi_cv_knn, degerlendirmeler[6], degerlendirmeler[7], degerlendirmeler[8]]

    fig, axes = plt.subplots(2, 3, figsize=(16.5, 10.2))
    fig.suptitle(
        "Hafta 12 - Ödev 12.5: Test Kümesi Model Doğrulukları ve Karışıklık Matrisleri (Caltech-101, n=147)",
        fontsize=14,
        fontweight="bold",
    )

    # Üst sol: Tüm modellerin yatay doğruluk bar grafiği
    ax0 = axes[0, 0]
    y_pos = np.arange(len(degerlendirmeler))
    renk_bar = ["#d62728" if d["ad"] == en_iyi["ad"] else "#3b82f6" for d in degerlendirmeler]
    bars = ax0.barh(y_pos, [d["acc"] for d in degerlendirmeler], color=renk_bar, height=0.65)
    ax0.set_yticks(y_pos)
    ax0.set_yticklabels([d["ad"] for d in degerlendirmeler], fontsize=8.5, fontweight="bold")
    ax0.invert_yaxis()
    ax0.set_xlim(0, 112)
    ax0.set_xlabel("Test Doğruluğu (%)", fontsize=9)
    ax0.set_title("Tüm Modellerin Test Doğruluğu", fontsize=10.5, fontweight="bold")
    ax0.grid(axis="x", alpha=0.3)
    for bar, d in zip(bars, degerlendirmeler):
        ax0.text(bar.get_width() + 1.0, bar.get_y() + bar.get_height() / 2, f"%{d['acc']:.1f}", va="center", fontsize=8, fontweight="bold")

    kisa_etiket = ["airp.", "motor.", "watch", "bonsai", "buttf."]
    cm_axes = [axes[0, 1], axes[0, 2], axes[1, 0], axes[1, 1], axes[1, 2]]
    for ax, d in zip(cm_axes, secili_modeller):
        cm = d["cm"]
        im = ax.imshow(cm, cmap="Blues", vmin=0, vmax=max(1, int(cm.max())))
        ax.set_title(f"{d['ad']}\nAcc: %{d['acc']:.2f} | Macro-F1: %{d['macro_f1']:.2f}", fontsize=10, fontweight="bold")
        ax.set_xticks(range(n_sinif)); ax.set_yticks(range(n_sinif))
        ax.set_xticklabels(kisa_etiket, fontsize=8.5); ax.set_yticklabels(kisa_etiket, fontsize=8.5)
        ax.set_xlabel("Tahmin", fontsize=8.5); ax.set_ylabel("Gerçek", fontsize=8.5)
        esik = cm.max() / 2.0
        for i in range(n_sinif):
            for j in range(n_sinif):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        color="white" if cm[i, j] > esik else "black", fontsize=9, fontweight="bold")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    cm_panel_yol = os.path.join(cikti_dizini, "tum_modeller_confusion_matrisleri.png")
    plt.savefig(cm_panel_yol, dpi=130)
    plt.close()

    # --------------------------------------------------------------------------
    # 4. GÖRSELLEŞTİRME 2: Öznitelik Ablation Paneli
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    fig.suptitle(
        f"Hafta 12 - Ödev 12.5: Öznitelik Grubu Ablation Analizi ({en_iyi['ad']})",
        fontsize=13,
        fontweight="bold",
    )
    g_adlar = [a["grup"] for a in ablation_sonuclari]
    g_renk = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"]
    b_ab = axes[0].bar(g_adlar, [a["acc"] for a in ablation_sonuclari], color=g_renk, width=0.55)
    for bar, a in zip(b_ab, ablation_sonuclari):
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"%{h:.2f}\n(F1: %{a['macro_f1']:.1f})", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    axes[0].set_ylim(0, 114)
    axes[0].set_ylabel("Test Doğruluğu (%)", fontsize=10)
    axes[0].set_title("Genel Doğruluk ve Macro-F1 Karşılaştırması", fontsize=10.5, fontweight="bold")
    axes[0].tick_params(axis="x", labelsize=8.5)
    axes[0].grid(axis="y", alpha=0.3)

    # Sağ: Sınıf bazlı doğruluk kırılımı
    x_s = np.arange(n_sinif)
    bw = 0.2
    for idx_a, (a, col) in enumerate(zip(ablation_sonuclari, g_renk)):
        axes[1].bar(x_s + (idx_a - 1.5) * bw, a["sinif_acc"], bw, label=a["grup"].split(" (")[0], color=col)
    axes[1].set_xticks(x_s)
    axes[1].set_xticklabels(siniflar, fontsize=9.5, fontweight="bold")
    axes[1].set_ylim(0, 112)
    axes[1].set_ylabel("Sınıf Doğruluğu (%)", fontsize=10)
    axes[1].set_title("Sınıflara Göre Öznitelik Katkısı", fontsize=10.5, fontweight="bold")
    axes[1].legend(loc="lower right", fontsize=8.5)
    axes[1].grid(axis="y", alpha=0.3)

    plt.tight_layout()
    ablation_panel_yol = os.path.join(cikti_dizini, "oznitelik_ablation_paneli.png")
    plt.savefig(ablation_panel_yol, dpi=130)
    plt.close()

    # --------------------------------------------------------------------------
    # 5. YANLIŞ SINIFLANDIRILAN EN AZ 5 RESMİN GÖRSELLEŞTİRİLMESİ & ANALİZİ
    # --------------------------------------------------------------------------
    hatali_indeksler = [i for i in range(len(y_test)) if en_iyi["pred"][i] != y_test[i]]
    hata_kaynagi = en_iyi["ad"]
    # En iyi modelde 5'ten az hata varsa RTrees hatalarıyla tamamla
    ek_kaynak_notu = ""
    if len(hatali_indeksler) < 5:
        ek = [i for i in range(len(y_test)) if degerlendirmeler[8]["pred"][i] != y_test[i] and i not in hatali_indeksler]
        hatali_indeksler = hatali_indeksler + ek[: max(0, 6 - len(hatali_indeksler))]
        ek_kaynak_notu = " (ek örnekler RTrees'ten)"

    gosterilecek = hatali_indeksler[: min(8, max(5, len(hatali_indeksler)))]
    n_gost = len(gosterilecek)
    cols = min(4, n_gost)
    rows = int(np.ceil(n_gost / cols))

    fig, axes = plt.subplots(rows, cols, figsize=(16.0, 4.7 * rows))
    axes_flat = np.array(axes).ravel() if n_gost > 1 else [axes]
    fig.suptitle(
        f"Hafta 12 - Ödev 12.5: Yanlış Sınıflandırılan Test Örnekleri ({hata_kaynagi}{ek_kaynak_notu}, {n_gost} Örnek)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    hata_kayitlari = []
    for k_idx, test_idx in enumerate(gosterilecek):
        rel_yol = yol_test[test_idx]
        bgr = cv2.imread(os.path.join(veri_koku, rel_yol))
        gercek = siniflar[int(y_test[test_idx])]
        tahmin_id = int(en_iyi["pred"][test_idx]) if en_iyi["pred"][test_idx] != y_test[test_idx] else int(degerlendirmeler[8]["pred"][test_idx])
        tahmin = siniflar[tahmin_id]
        neden = hata_nedeni_yorumla(bgr, gercek, tahmin)
        hata_kayitlari.append((k_idx + 1, rel_yol, gercek, tahmin, neden))

        ax = axes_flat[k_idx]
        ax.imshow(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        ax.set_title(
            f"#{k_idx+1} {os.path.basename(rel_yol)}\nGerçek: {gercek}  ≠  Tahmin: {tahmin}",
            fontsize=9.2, fontweight="bold", color="#b91c1c",
        )
        ax.set_xticks([]); ax.set_yticks([])

    for k_idx in range(n_gost, len(axes_flat)):
        axes_flat[k_idx].axis("off")

    plt.tight_layout(rect=[0, 0, 1, 0.93], h_pad=2.5, w_pad=1.5)
    hatali_panel_yol = os.path.join(cikti_dizini, "hatali_ornekler_analizi.png")
    plt.savefig(hatali_panel_yol, dpi=130)
    plt.close()

    # --------------------------------------------------------------------------
    # 6. KAPSAMLI DEĞERLENDİRME RAPORU
    # --------------------------------------------------------------------------
    rapor_yol = os.path.join(cikti_dizini, "kapsamli_degerlendirme_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 94 + "\n")
        f.write("HAFTA 12 - ÖDEV 12.5: KAPSAMLI DEĞERLENDİRME, ABLATION VE HATA ANALİZİ RAPORU\n")
        f.write("=" * 94 + "\n\n")
        f.write("1. TÜM MODELLERİN TEST KÜMESİ PERFORMANSI (n = 147):\n")
        f.write(f"{'Model':<26} {'Doğruluk':>10} {'Macro-P':>10} {'Macro-R':>10} {'Macro-F1':>10} {'Hata':>10}\n")
        f.write("-" * 94 + "\n")
        for d in degerlendirmeler:
            f.write(
                f"{d['ad']:<26} {d['acc']:9.2f}% {d['macro_p']:9.2f}% {d['macro_r']:9.2f}% "
                f"{d['macro_f1']:9.2f}% {d['hata_n']:5d}/{len(y_test)}\n"
            )

        f.write(f"\n2. EN İYİ MODEL ({en_iyi['ad']}) KARIŞIKLIK MATRİSİ (Satır=Gerçek, Sütun=Tahmin):\n")
        f.write("             " + "".join(f"{s:>12}" for s in siniflar) + "\n")
        for i, s in enumerate(siniflar):
            f.write(f"{s:<13}" + "".join(f"{en_iyi['cm'][i, j]:12d}" for j in range(n_sinif)) + "\n")

        f.write(f"\n3. ÖZNİTELİK GRUBU ABLATION TABLOSU ({en_iyi['ad']}):\n")
        f.write(f"{'Öznitelik Grubu':<26} {'Boyut':>7} {'Doğruluk':>10} {'Macro-F1':>10} {'Parametreler':<22}\n")
        f.write("-" * 94 + "\n")
        for a in ablation_sonuclari:
            f.write(f"{a['grup']:<26} {a['boyut']:7d} {a['acc']:9.2f}% {a['macro_f1']:9.2f}% {a['param']:<22}\n")

        f.write(f"\n4. YANLIŞ SINIFLANDIRILAN ÖRNEKLERİN HATA ANALİZİ ({len(hata_kayitlari)} Örnek):\n")
        f.write("-" * 94 + "\n")
        for no, yol, ger, tah, neden in hata_kayitlari:
            f.write(f"  #{no} [{yol}]  Gerçek: {ger}  ->  Tahmin: {tah}\n")
            f.write(f"     Olası Neden: {neden}\n")
        f.write("=" * 94 + "\n")

    print(f"\n[KAYDEDİLDİ] Confusion Panelleri : {cm_panel_yol}")
    print(f"[KAYDEDİLDİ] Ablation Paneli     : {ablation_panel_yol}")
    print(f"[KAYDEDİLDİ] Hatalı Örnekler     : {hatali_panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor               : {rapor_yol}")
    print("[BAŞARILI] Ödev 12.5 tamamlandı.")


if __name__ == "__main__":
    main()
