"""
Görüntü İşleme Dersi - Hafta 8 / Ödev 8.4
Sıfırdan SGBM (Semi-Global Block Matching) Algoritması Gerçeklemesi ve Düzgünlük (Smoothness) Parametresi Analizi

Yazar: aliensarsen
Tarih: 23 Kasım 2026
"""

import os
import sys
import time
import cv2
import numpy as np
import matplotlib.pyplot as plt

def dosya_yollarini_bul():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    olasi_yollar = [
        os.path.join(mevcut_dizin, "..", "girdi"),
        os.path.join(mevcut_dizin, "girdi"),
        os.path.join(os.getcwd(), "Hafta_8", "girdi"),
        os.path.join(os.getcwd(), "girdi")
    ]
    for p in olasi_yollar:
        f1 = os.path.join(p, "scene1.row3.col1.ppm")
        f3 = os.path.join(p, "scene1.row3.col3.ppm")
        if os.path.exists(f1) and os.path.exists(f3):
            return f1, f3
    return None, None

def maliyet_hacmi_olustur(sol_gri, sag_gri, max_disp=32, win_size=3):
    """Piksel eşleştirme maliyeti hacmini (H x W x max_disp) oluşturur."""
    h, w = sol_gri.shape
    sol_f = sol_gri.astype(np.float32)
    sag_f = sag_gri.astype(np.float32)
    ksize = (win_size, win_size)

    C = np.zeros((h, w, max_disp), dtype=np.float32)
    for d in range(max_disp):
        sag_shift = np.zeros_like(sag_f)
        if d == 0:
            sag_shift = sag_f
        else:
            sag_shift[:, d:] = sag_f[:, :-d]

        diff = np.abs(sol_f - sag_shift)
        C[:, :, d] = cv2.boxFilter(diff, -1, ksize, normalize=False, borderType=cv2.BORDER_REFLECT)
        C[:, :d, d] = 1e5  # Sol sınır geçersiz alanı
    return C

def aggregate_1d_path(C, P1, P2, axis, reverse=False):
    """
    Hirschmüller'in 1 Boyutlu Yarı-Küresel Yol Dinamik Programlama Fonksiyonu:
    L_r(p, d) = C(p, d) + min(L_r(p-r, d),
                              L_r(p-r, d-1) + P1,
                              L_r(p-r, d+1) + P1,
                              min_k L_r(p-r, k) + P2) - min_k L_r(p-r, k)
    """
    L = np.zeros_like(C)
    n = C.shape[axis]
    indices = list(range(n))
    if reverse:
        indices.reverse()

    for idx, i in enumerate(indices):
        if idx == 0:
            if axis == 1:
                L[:, i, :] = C[:, i, :]
            else:
                L[i, :, :] = C[i, :, :]
        else:
            prev_i = indices[idx - 1]
            prev = L[:, prev_i, :] if axis == 1 else L[prev_i, :, :]

            min_prev = np.min(prev, axis=-1, keepdims=True)

            term1 = prev
            term2 = np.pad(prev[:, :-1] + P1, ((0, 0), (1, 0)), constant_values=1e6)
            term3 = np.pad(prev[:, 1:] + P1, ((0, 0), (0, 1)), constant_values=1e6)
            term4 = min_prev + P2

            min_all = np.minimum(np.minimum(term1, term2), np.minimum(term3, term4))
            cost_cur = C[:, i, :] if axis == 1 else C[i, :, :]
            L_cur = cost_cur + min_all - min_prev

            if axis == 1:
                L[:, i, :] = L_cur
            else:
                L[i, :, :] = L_cur
    return L

def kendi_sgbm(sol_gri, sag_gri, P1=10.0, P2=80.0, max_disp=32, win_size=3):
    """
    4 Yönlü (Sol->Sağ, Sağ->Sol, Yukarı->Aşağı, Aşağı->Yukarı) Sıfırdan SGBM Algoritması.
    """
    t0 = time.perf_counter()
    C = maliyet_hacmi_olustur(sol_gri, sag_gri, max_disp=max_disp, win_size=win_size)

    if P1 == 0 and P2 == 0:
        # Düzgünlük cezası yoksa doğrudan WTA
        disp = np.argmin(C, axis=2).astype(np.float32)
        t1 = time.perf_counter()
        return disp, (t1 - t0) * 1000.0

    # 4 Yönlü Maliyet Toplama
    L_lr = aggregate_1d_path(C, P1, P2, axis=1, reverse=False)
    L_rl = aggregate_1d_path(C, P1, P2, axis=1, reverse=True)
    L_tb = aggregate_1d_path(C, P1, P2, axis=0, reverse=False)
    L_bt = aggregate_1d_path(C, P1, P2, axis=0, reverse=True)

    S = L_lr + L_rl + L_tb + L_bt
    disp = np.argmin(S, axis=2).astype(np.float32)
    t1 = time.perf_counter()
    return disp, (t1 - t0) * 1000.0

def disparite_gorsellestir(disp, max_disp=32):
    kirpilmis = np.clip(disp, 0, max_disp)
    disp_norm = ((kirpilmis / max_disp) * 255.0).astype(np.uint8)
    renkli = cv2.applyColorMap(disp_norm, cv2.COLORMAP_JET)
    return disp_norm, renkli

def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    f_sol, f_sag = dosya_yollarini_bul()
    if f_sol is None or f_sag is None:
        print("[HATA] Tsukuba resimleri bulunamadı!")
        sys.exit(1)

    print("=" * 70)
    print("  Ödev 8.4: Sıfırdan SGBM ve Düzgünlük (Smoothness) Analizi")
    print("=" * 70)

    sol_bgr = cv2.imread(f_sol)
    sag_bgr = cv2.imread(f_sag)
    sol_gri = cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2GRAY)
    sag_gri = cv2.cvtColor(sag_bgr, cv2.COLOR_BGR2GRAY)
    h, w = sol_gri.shape

    max_disp = 32

    # 1. Deney A: Düzgünlük Cezası Yok (P1 = 0, P2 = 0)
    print("\n[1/3] Deney A: Düzgünlük Cezası Yok (P1=0, P2=0) çalıştırılıyor...")
    disp_p0, sure_p0 = kendi_sgbm(sol_gri, sag_gri, P1=0.0, P2=0.0, max_disp=max_disp)
    _, renk_p0 = disparite_gorsellestir(disp_p0, max_disp)
    print(f"      -> Tamamlandı: {sure_p0:.2f} ms")

    # 2. Deney B: Dengeli / Optimal Düzgünlük (P1 = 10, P2 = 80)
    print("\n[2/3] Deney B: Optimal Düzgünlük (P1=10, P2=80) çalıştırılıyor...")
    disp_p_opt, sure_p_opt = kendi_sgbm(sol_gri, sag_gri, P1=10.0, P2=80.0, max_disp=max_disp)
    _, renk_p_opt = disparite_gorsellestir(disp_p_opt, max_disp)
    print(f"      -> Tamamlandı: {sure_p_opt:.2f} ms")

    # 3. Deney C: Aşırı Düzgünlük (P1 = 50, P2 = 400)
    print("\n[3/3] Deney C: Aşırı Düzgünlük (P1=50, P2=400) çalıştırılıyor...")
    disp_p_high, sure_p_high = kendi_sgbm(sol_gri, sag_gri, P1=50.0, P2=400.0, max_disp=max_disp)
    _, renk_p_high = disparite_gorsellestir(disp_p_high, max_disp)
    print(f"      -> Tamamlandı: {sure_p_high:.2f} ms")

    # Görselleri kaydet
    cv2.imwrite(os.path.join(cikti_dizini, "sgbm_p0_renkli.png"), renk_p0)
    cv2.imwrite(os.path.join(cikti_dizini, "sgbm_optimal_renkli.png"), renk_p_opt)
    cv2.imwrite(os.path.join(cikti_dizini, "sgbm_asiri_duzgun_renkli.png"), renk_p_high)

    # Karşılaştırma Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 8 - Ödev 8.4: Sıfırdan SGBM ve Düzgünlük (Smoothness) Parametreleri Analizi", fontsize=14, fontweight='bold')

    axes[0, 0].imshow(cv2.cvtColor(sol_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title("Sol Referans Görüntü (Tsukuba 1)", fontsize=11, fontweight='bold')
    axes[0, 0].axis('off')

    axes[0, 1].imshow(cv2.cvtColor(renk_p0, cv2.COLOR_BGR2RGB))
    axes[0, 1].set_title(f"A) Düzgünlük Yok (P1=0, P2=0)\nTuz-Biber Gürültüsü ve Düzlem Boşlukları ({sure_p0:.1f} ms)", fontsize=11, fontweight='bold')
    axes[0, 1].axis('off')

    axes[1, 0].imshow(cv2.cvtColor(renk_p_opt, cv2.COLOR_BGR2RGB))
    axes[1, 0].set_title(f"B) Optimal SGBM (P1=10, P2=80)\nPürüzsüz Yüzeyler & Keskin Nesne Sınırları ({sure_p_opt:.1f} ms)", fontsize=11, fontweight='bold')
    axes[1, 0].axis('off')

    axes[1, 1].imshow(cv2.cvtColor(renk_p_high, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title(f"C) Aşırı Düzgünlük (P1=50, P2=400)\nKenar Yuvarlanması ve Detay Kaybı ({sure_p_high:.1f} ms)", fontsize=11, fontweight='bold')
    axes[1, 1].axis('off')

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "sgbm_duzgunluk_karsilastirma.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()
    print(f"[KAYDEDİLDİ] Karşılaştırma Paneli: {panel_yol}")

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "sgbm_analiz_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 8 - ÖDEV 8.4: SIFIRDAN SGBM VE DÜZGÜNLÜK (SMOOTHNESS) ANALİZ RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write("1. HOCANIN SORUSUNUN CEVABI:\n")
        f.write("Soru: Smoothness (yumuşak geçiş) parametresi ne işe yarar?\n\n")
        f.write("Cevap:\n")
        f.write("Stereo blok eşleştirmede yalnızca yerel piksel benzerliğine bakıldığında dokusuz düz alanlarda\n")
        f.write("(tek renkli masa, duvar, gölge) eşleşme ayırt edilemez ve haritada yoğun 'tuz-biber gürültüsü'\n")
        f.write("(salt-and-pepper noise) oluşur. Gerçek fiziksel dünyada ise nesneler uzayda süreklidir\n")
        f.write("(komşu pikseller neredeyse her zaman benzer derinliğe sahiptir).\n\n")
        f.write("SGBM (Semi-Global Block Matching) algoritmasındaki Smoothness parametreleri (P1 ve P2),\n")
        f.write("bu uzamsal sürekliliği (spatial coherence) matematiksel bir ceza fonksiyonu olarak modele dahil eder:\n\n")
        f.write("1) P1 PARAMETRESİ (Küçük Değişim Cezası):\n")
        f.write("   - Komşu pikseller arasındaki disparite farkı tam 1 piksel olduğunda (|d_p - d_{p-1}| = 1) uygulanır.\n")
        f.write("   - Eğimli (slanted) ve kavisli (curved) yüzeylerde (örneğin küre, silindir, heykelciğin yüz hatları)\n")
        f.write("     derinliğin yumuşak bir rampa şeklinde değişmesine izin verir.\n\n")
        f.write("2) P2 PARAMETRESİ (Büyük Değişim Cezası - P2 > P1):\n")
        f.write("   - Komşu pikseller arasındaki disparite farkı 1'den büyük olduğunda (|d_p - d_{p-1}| > 1) uygulanır.\n")
        f.write("   - Bir nesnenin kenarından arka plana geçerken meydana gelen ani derinlik sıçramalarını\n")
        f.write("     (depth discontinuities) kontrol eder. Yanlış ve gereksiz sıçramaları sert bir şekilde cezalandırır.\n\n")
        f.write("3) PARAMETRE SEÇİMİNİN ETKİSİ:\n")
        f.write("   - P1 ve P2 = 0 olursa: Yarı-küresel optimizasyon devre dışı kalır, harita gürültüye boğulur (Panel A).\n")
        f.write("   - P1 ve P2 Optimal (P1=10, P2=80): Düz yüzeyler pürüzsüzleşir, nesne kenarları jilet gibi korunur (Panel B).\n")
        f.write("   - P1 ve P2 Çok Yüksek (P1=50, P2=400): Model nesne kenarlarındaki gerçek derinlik sıçramalarını bile\n")
        f.write("     cezalandırır; ön plan nesneleri arka plana 'akmaya' ve kenarlar yuvarlanmaya başlar (Panel C).\n\n")
        f.write("2. DENEYSEL SÜRE ÖLÇÜMLERİ:\n")
        f.write(f"- Çözünürlük: {w} x {h} piksel | 4 Yönlü Dinamik Programlama\n")
        f.write(f"- P1=0, P2=0 Süresi:       {sure_p0:.2f} ms\n")
        f.write(f"- P1=10, P2=80 Süresi:     {sure_p_opt:.2f} ms\n")
        f.write(f"- P1=50, P2=400 Süresi:    {sure_p_high:.2f} ms\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 8.4 tamamlandı.")

if __name__ == "__main__":
    main()
