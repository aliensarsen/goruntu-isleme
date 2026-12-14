# Ödev 11.1: ROI (Region of Interest) Renk Histogramı Öznitelik Vektörü

## 🎯 Görev Tanımı
> *Resmin belli bir bölgesinde (ROI - Region of Interest) elde edilen renk histogramını bir öznitelik vektörü haline getiriniz.*

---

## ⚙️ Yöntem ve Uygulama
Girdi görüntüsü (`Hafta_11/girdi/ornek_resim.png`, $384 \times 288$) üzerinde 4 farklı renk/doku karakteristiğine sahip bölge (ROI) seçilmiş ve her bölgeden iki farklı sabit uzunluklu öznitelik vektörü çıkarılmıştır:

1. **1B Birleştirilmiş RGB Renk Histogram Vektörü (48 Boyut):**
   - R, G ve B kanallarının her biri 16 seleye ayrılıp uç uca eklenmiştir:
     $$\mathbf{f}_{\text{RGB}} = [h_R(0..15) \mid h_G(0..15) \mid h_B(0..15)] \in \mathbb{R}^{48}$$
   - Saf NumPy ile sıfırdan hesaplanmış ve `cv2.calcHist` çıktısıyla karşılaştırılarak **`0.00e+00`** mutlak hata ile doğrulanmıştır.
2. **3B Birleşik HSV Renk Histogram Vektörü (128 Boyut):**
   - Renk tonu (H: 8 sele), doygunluk (S: 4 sele) ve parlaklık (V: 4 sele) kanallarının $8 \times 4 \times 4$ ortak histogramı düzleştirilerek $\mathbf{f}_{\text{HSV}} \in \mathbb{R}^{128}$ vektörü oluşturulmuştur.
3. **Normalizasyon:**
   - Farklı piksel alanlarına sahip ROI'lerin (ör. $4{,}256\text{ px}$ vs $9{,}072\text{ px}$) ölçekten bağımsız karşılaştırılabilmesi için $L_1$ ($\sum f_i = 1$) ve $L_2$ ($\|\mathbf{f}\|_2 = 1$) normalizasyonları uygulanmıştır.

---

## 📊 Deneysel Sonuçlar

| ROI Bölgesi | Kutu `(x, y, w, h)` | Piksel Sayısı | Ortalama RGB | `cv2.calcHist` Farkı | Aktif 3B HSV Selesi |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **ROI-1: Turuncu Lamba** | `(215, 92, 88, 96)` | $8{,}448$ | `(128.2, 77.3, 49.2)` | `0.00e+00` | `61 / 128` |
| **ROI-2: Beyaz Büst** | `(136, 138, 84, 108)` | $9{,}072$ | `(163.9, 152.7, 138.9)` | `0.00e+00` | `52 / 128` |
| **ROI-3: Mavi Klasörler** | `(42, 48, 76, 56)` | $4{,}256$ | `(25.7, 33.4, 34.2)` | `0.00e+00` | `33 / 128` |
| **ROI-4: Arka Poster** | `(316, 38, 66, 84)` | $5{,}544$ | `(117.6, 104.5, 88.9)` | `0.00e+00` | `29 / 128` |

![ROI Renk Histogramı Öznitelik Vektörleri](cikti/roi_renk_histogram_paneli.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Üretilen Çıktılar:** `cikti/roi_secimi.png`, `cikti/roi_renk_histogram_paneli.png`, `cikti/roi_renk_vektorleri.npz`, `cikti/roi_renk_raporu.txt`.
