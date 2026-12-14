# Ödev 11.3: İki Öznitelik Vektörü Yakınlık ve Benzerlik Ölçütleri

## 🎯 Görev Tanımı
> *İki öznitelik vektörünün birbirlerine yakınlığını ölçecek bir ölçütü yazıp gerçekleyiniz.*

---

## ⚙️ Sıfırdan Gerçeklenen 6 Yakınlık / Mesafe Ölçütü
Tüm ölçütler saf NumPy ile sıfırdan gerçeklenmiş ve histogram tabanlı olanlar OpenCV `cv2.compareHist` ile doğrulanmıştır:

| Ölçüt | Formül | Aralık & Yön | En Uygun Kullanım | Hız (128-B) |
| :--- | :--- | :---: | :--- | :---: |
| **Öklid ($L_2$)** | $\sqrt{\sum (u_i - v_i)^2}$ | $[0, \infty)$, **küçük = yakın** | Sürekli $L_2$-normalize vektörler (HOG, CNN) | `1.90 µs` |
| **Manhattan ($L_1$)** | $\sum \|u_i - v_i\|$ | $[0, \infty)$, **küçük = yakın** | Aykırı değerlere (outlier) dayanıklı ölçüm | `1.73 µs` |
| **Kosinüs Benzerliği** | $\frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$ | $[-1, 1]$, **büyük = yakın** | Yüksek boyutlu HOG ve birleşik vektörler | `3.43 µs` |
| **Ki-Kare ($\chi^2$)** | $\frac{1}{2}\sum \frac{(u_i - v_i)^2}{u_i + v_i}$ | $[0, \infty)$, **küçük = yakın** | LBP ve renk histogramları (ince doku ayrımı) | `3.66 µs` |
| **Histogram Kesişimi** | $\sum \min(u_i, v_i)$ | $[0, 1]$, **büyük = yakın** | Hızlı ve kısmi örtüşmeye dayanıklı eşleştirme | `1.47 µs` |
| **Bhattacharyya** | $\sqrt{1 - \sum \sqrt{p_i q_i}}$ | $[0, 1]$, **küçük = yakın** | İstatistiksel dağılım kıyası (MeanShift/CamShift) | `6.64 µs` |

### OpenCV `cv2.compareHist` Doğrulaması
- **Histogram Kesişimi** mutlak farkı: `0.000e+00`
- **Ki-Kare ($4 \times \chi^2_{\text{sim}}$ vs `HISTCMP_CHISQR_ALT`)** mutlak farkı: `0.000e+00`
- **Bhattacharyya** mutlak farkı: `5.650e-13`

---

## 📊 6 ROI Üzerinde Deneysel Sonuçlar

6 test ROI'si (**Lamba-1**, **Lamba-2 (5 px kayık)**, **Büst-1**, **Büst-2 (4 px kayık + %15 parlaklık artışı)**, **Klasörler**, **Poster**) üzerinde tüm ölçütler test edilmiştir:

| ROI Çifti (48-B RGB Histogramı) | Öklid ↓ | Manhattan ↓ | Kosinüs ↑ | Ki-Kare ↓ | Kesişim ↑ | Bhattacharyya ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aynı Nesne** (`Lamba-1` vs `Lamba-2`) | `0.0153` | `0.0715` | `0.9982` | `0.0031` | `0.9643` | `0.0396` |
| **Aynı Nesne + Işık** (`Büst-1` vs `Büst-2`) | `0.2159` | `0.8253` | `0.5896` | `0.2456` | `0.5873` | `0.3998` |
| **Farklı Nesne** (`Lamba-1` vs `Büst-1`) | `0.2536` | `1.2112` | `0.3407` | `0.4657` | `0.3944` | `0.5836` |
| **Farklı Nesne** (`Lamba-1` vs `Klasörler`) | `0.3530` | `1.1609` | `0.3773` | `0.4485` | `0.4196` | `0.5517` |
| **Farklı Nesne** (`Büst-1` vs `Poster`) | `0.3556` | `1.6444` | `0.1624` | `0.7239` | `0.1778` | `0.7680` |

### Top-1 En Yakın Komşu Eşleştirme Başarısı
- **Renk (Bhattacharyya ↓):** **4 / 4 (%100)**
- **Uniform LBP (Ki-Kare ↓):** **4 / 4 (%100)** — *parlaklığı artırılmış `Büst-2` çiftinde mesafe yalnızca `0.0599` kalmıştır!*
- **HOG (Kosinüs ↑):** **4 / 4 (%100)** — *parlaklık değişiminde dahi `0.8118` benzerlik!*
- **Birleşik Vektör (Kosinüs ↑):** **4 / 4 (%100)** — *`Lamba-1/2` için `0.9359`, `Büst-1/2` için `0.7394`!*

![6x6 Öznitelik Vektörü Yakınlık Matrisleri](cikti/vektor_yakinlik_matrisleri.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Üretilen Çıktılar:** `cikti/vektor_yakinlik_matrisleri.png`, `cikti/yakinlik_olcutleri_raporu.txt`.
