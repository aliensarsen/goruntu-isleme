"""
Görüntü İşleme Dersi - Hafta 9 / Ödev 9.2
LBP (Local Binary Patterns - Yerel İkili Örüntüler) Öznitelik Çıkarımı ve Görselleştirme

Sıfırdan 8-komşulu temel LBP (P=8, R=1) ve Tekdüze (Uniform) LBP^{u2}_{8,1} (59 sele)
özniteliklerini çıkarır, öznitelik resmini ve uzamsal histogramını görselleştirir.

Yazar: aliensarsen
Tarih: 30 Kasım 2026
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
        os.path.join(os.getcwd(), "Hafta_9", "girdi", "ornek_resim.png"),
        os.path.join(os.getcwd(), "girdi", "ornek_resim.png"),
    ]
    for p in olasi:
        if os.path.exists(p):
            return p
    return None


def lbp_temel_hesapla(gri):
    """
    8-komşulu (P=8, R=1) Temel Local Binary Patterns (LBP) hesabı.
    Saat yönünde 8 komşu (sol-üstten başlayarak) merkez piksel ile kıyaslanır:
        LBP(x_c, y_c) = sum_{p=0}^{7} s(g_p - g_c) * 2^p
    """
    t0 = time.perf_counter()
    h, w = gri.shape
    padded = cv2.copyMakeBorder(gri, 1, 1, 1, 1, cv2.BORDER_REFLECT_101)
    merkez = padded[1 : h + 1, 1 : w + 1]

    # Saat yönünde 8 komşunun (dy, dx) ofsetleri
    ofsetler = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, 1), (1, 1), (1, 0),
        (1, -1), (0, -1),
    ]

    lbp_haritasi = np.zeros((h, w), dtype=np.uint8)
    for bit_idx, (dy, dx) in enumerate(ofsetler):
        komsu = padded[1 + dy : h + 1 + dy, 1 + dx : w + 1 + dx]
        lbp_haritasi |= ((komsu >= merkez).astype(np.uint8) << bit_idx)

    sure_ms = (time.perf_counter() - t0) * 1000.0
    return lbp_haritasi, sure_ms


def uniform_lbp_lut_olustur():
    """
    256 olası 8-bit LBP deseninden dairesel bit geçiş sayısı U <= 2 olanları
    (58 adet uniform örüntü) ayrı selelere (0..57), diğer tüm desenleri (non-uniform)
    58. seleye eşleyen arama tablosu (LUT) üretir. Toplam: 59 sele.
    """
    lut = np.zeros(256, dtype=np.uint8)
    uniform_sayac = 0
    for val in range(256):
        gecis = 0
        for b in range(8):
            bit1 = (val >> b) & 1
            bit2 = (val >> ((b + 1) % 8)) & 1
            if bit1 != bit2:
                gecis += 1
        if gecis <= 2:
            lut[val] = uniform_sayac
            uniform_sayac += 1
        else:
            lut[val] = 58
    return lut


def uzamsal_lbp_vektoru(uniform_harita, grid=(4, 4), num_bins=59):
    """Görüntüyü grid (ör. 4x4) hücrelere bölüp normalize LBP histogramlarını birleştirir."""
    h, w = uniform_harita.shape
    gh, gw = grid
    hucre_h, hucre_w = h // gh, w // gw
    parcalar = []
    for r in range(gh):
        for c in range(gw):
            hucre = uniform_harita[r * hucre_h : (r + 1) * hucre_h, c * hucre_w : (c + 1) * hucre_w]
            hist = np.bincount(hucre.ravel(), minlength=num_bins).astype(np.float32)
            hist /= (hist.sum() + 1e-7)
            parcalar.append(hist)
    return np.concatenate(parcalar)


def main():
    mevcut_dizin = os.path.dirname(os.path.abspath(__file__))
    cikti_dizini = os.path.join(mevcut_dizin, "cikti")
    os.makedirs(cikti_dizini, exist_ok=True)

    girdi_yol = girdi_yolunu_bul()
    if girdi_yol is None:
        print("[HATA] Girdi resmi bulunamadı!")
        sys.exit(1)

    bgr = cv2.imread(girdi_yol)
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gri.shape

    print("=" * 72)
    print("  Ödev 9.2: LBP (Local Binary Patterns) Öznitelik Çıkarımı")
    print("=" * 72)

    # 1. Temel LBP (256 seviye)
    lbp_haritasi, sure_ms = lbp_temel_hesapla(gri)
    hist_256 = np.bincount(lbp_haritasi.ravel(), minlength=256)

    # 2. Uniform LBP (59 seviye)
    t_u0 = time.perf_counter()
    lut = uniform_lbp_lut_olustur()
    lbp_uniform = lut[lbp_haritasi]
    uniform_sure_ms = (time.perf_counter() - t_u0) * 1000.0
    hist_59 = np.bincount(lbp_uniform.ravel(), minlength=59)
    uniform_oran = (np.sum(lbp_uniform < 58) / (h * w)) * 100.0

    # 3. 4x4 Uzamsal LBP Öznitelik Vektörü (16 * 59 = 944 boyutlu)
    oznitelik_vektoru = uzamsal_lbp_vektoru(lbp_uniform, grid=(4, 4), num_bins=59)

    # 4. Monotonik Aydınlatma Değişmezliği Testi (g_yeni = g * 0.7 + 30)
    gri_parlak = np.clip(gri.astype(np.float32) * 0.7 + 30.0, 0, 255).astype(np.uint8)
    lbp_parlak, _ = lbp_temel_hesapla(gri_parlak)
    aydinlatma_uyum = (np.sum(lbp_haritasi == lbp_parlak) / (h * w)) * 100.0

    print(f"[BİLGİ] Görüntü Boyutu: {w}x{h}")
    print(f"[1/3] Temel LBP (P=8, R=1) Süresi: {sure_ms:.2f} ms")
    print(f"[2/3] Uniform LBP (59 sele) Süresi: +{uniform_sure_ms:.2f} ms | Uniform Piksel Oranı: %{uniform_oran:.2f}")
    print(f"[3/3] 4x4 Izgara LBP Öznitelik Vektörü Boyutu: {len(oznitelik_vektoru)}")
    print(f"[TEST] Monotonik Parlaklık Değişimi (0.7*I + 30) LBP Uyum Oranı: %{aydinlatma_uyum:.2f}")

    # Görselleri kaydet
    cv2.imwrite(os.path.join(cikti_dizini, "lbp_oznitelik_resmi.png"), lbp_haritasi)
    lbp_uniform_gorsel = ((lbp_uniform.astype(np.float32) / 58.0) * 255.0).astype(np.uint8)
    lbp_uniform_renkli = cv2.applyColorMap(lbp_uniform_gorsel, cv2.COLORMAP_INFERNO)
    cv2.imwrite(os.path.join(cikti_dizini, "lbp_uniform_renkli.png"), lbp_uniform_renkli)

    # 2x2 Analiz Paneli
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hafta 9 - Ödev 9.2: LBP (Local Binary Patterns) Öznitelik Analizi", fontsize=14, fontweight="bold")

    axes[0, 0].imshow(gri, cmap="gray")
    axes[0, 0].set_title(f"Orijinal Gri Görüntü ({w}×{h})", fontsize=11, fontweight="bold")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(lbp_haritasi, cmap="gray")
    axes[0, 1].set_title(f"Temel LBP Öznitelik Resmi (P=8, R=1)\nSüre: {sure_ms:.2f} ms | 256 Desen", fontsize=11, fontweight="bold")
    axes[0, 1].axis("off")

    axes[1, 0].imshow(cv2.cvtColor(lbp_uniform_renkli, cv2.COLOR_BGR2RGB))
    axes[1, 0].set_title(f"Uniform LBP Haritası (59 Sele)\nUniform Oranı: %{uniform_oran:.1f} | Aydınlık Uyumu: %{aydinlatma_uyum:.1f}", fontsize=11, fontweight="bold")
    axes[1, 0].axis("off")

    axes[1, 1].bar(np.arange(59), hist_59, color="#2b6cb0", width=0.8)
    axes[1, 1].set_title("Uniform LBP 59-Seleli Öznitelik Histogramı\n(Sele 58: Non-Uniform Desenler)", fontsize=11, fontweight="bold")
    axes[1, 1].set_xlabel("Uniform LBP Sele ID (0..58)")
    axes[1, 1].set_ylabel("Piksel Sayısı")
    axes[1, 1].grid(axis="y", alpha=0.3)

    plt.tight_layout()
    panel_yol = os.path.join(cikti_dizini, "lbp_analiz_paneli.png")
    plt.savefig(panel_yol, dpi=120)
    plt.close()

    # Rapor Dosyası
    rapor_yol = os.path.join(cikti_dizini, "lbp_raporu.txt")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("HAFTA 9 - ÖDEV 9.2: LBP (LOCAL BINARY PATTERNS) ÖZNİTELİK RAPORU\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Girdi Görüntüsü: {os.path.basename(girdi_yol)} ({w}x{h} piksel)\n")
        f.write(f"Temel LBP (P=8, R=1) Süresi: {sure_ms:.2f} ms\n")
        f.write(f"Uniform LBP (59 sele) Dönüşüm Süresi: {uniform_sure_ms:.2f} ms\n")
        f.write(f"Uniform Desen Kapsama Oranı (U <= 2): %{uniform_oran:.2f}\n")
        f.write(f"4x4 Uzamsal Izgara LBP Öznitelik Vektörü Boyutu: {len(oznitelik_vektoru)} (16 x 59)\n")
        f.write(f"Monotonik Işık Değişimi (0.7*I + 30) Uyum Oranı: %{aydinlatma_uyum:.2f}\n")
        f.write(f"En Sık Görülen Temel LBP Kodu: {int(np.argmax(hist_256))} (Frekans: {int(np.max(hist_256))})\n")
        f.write("=" * 80 + "\n")

    print(f"[KAYDEDİLDİ] Panel: {panel_yol}")
    print(f"[KAYDEDİLDİ] Rapor: {rapor_yol}")
    print("[BAŞARILI] Ödev 9.2 tamamlandı.")


if __name__ == "__main__":
    main()
