# Ödev 12.2: 128×128 ROI Öznitelik Matrisi (`CV_32F`) ve Etiket Vektörü (`CV_32S`)

## 🎯 Görev Tanımı
> *Her resmi (ROI) sabit bir boyuta getiriniz (örneğin 128×128). Geçen hafta yazdığınız renk histogramı, LBP ve HoG özniteliklerini çıkarıp normalize ediniz ve uç uca ekleyiniz. Her satırı bir resme karşılık gelen `CV_32F` türünde bir öznitelik matrisi ve `CV_32S` türünde bir etiket vektörü oluşturunuz.*

---

## ⚙️ Öznitelik Vektörü Mimarisi (`128 × 128 px`)

Her görüntü `cv2.INTER_AREA` ile $128 \times 128$ boyutuna getirilir ve Hafta 11'de geliştirilen üç öznitelik bloğu **ayrı ayrı $L_2$-normalize** edilerek uç uca eklenir:

| Öznitelik Bloğu | Dilim İndeksi | Yöntem Özeti | Boyut | Normalizasyon |
| :--- | :---: | :--- | :---: | :---: |
| **1. Renk Histogramı** | `[0 : 176]` | 1B RGB ($16\times 3 = 48$) + 3B HSV ($8\times 4\times 4 = 128$) | `176` | Blok $L_2$ |
| **2. Uniform LBP** | `[176 : 471]` | $P=8, R=1$, Global (59) + $2\times 2$ uzamsal ızgara ($4\times 59 = 236$) | `295` | Blok $L_2$ |
| **3. HoG (Sıfırdan)** | `[471 : 2235]` | $16\times 16$ hücre ($8\times 8$), $2\times 2$ blok ($7\times 7$, L2-Hys), 9 yön | `1.764` | L2-Hys + Blok $L_2$ |
| **Birleşik Vektör** | `[0 : 2235]` | `[Renk | LBP | HoG]` | **`2.235`** | Satır normu = $\sqrt{3}$ |

### Matris Tür ve Boyut Doğrulaması
- **`X_egitim`:** `(344, 2235)`, `dtype = float32` (**OpenCV `CV_32F`**) — çıkarım süresi: `0.83 sn`
- **`y_egitim`:** `(344, 1)`, `dtype = int32` (**OpenCV `CV_32S`**)
- **`X_test`:** `(147, 2235)`, `dtype = float32` (**OpenCV `CV_32F`**) — çıkarım süresi: `0.35 sn`
- **`y_test`:** `(147, 1)`, `dtype = int32` (**OpenCV `CV_32S`**)
- **Ortalama hız:** `2.40 ms / resim` | **Veri sızıntısı:** Tüm normalizasyonlar görüntü-içi (satır bazlı) olduğundan test kümesi hiçbir aşamada eğitime karışmaz.

![128x128 Öznitelik Matrisi Paneli](cikti/oznitelik_matrisi_paneli.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Çıktılar:** `cikti/oznitelikler.npz`, `cikti/oznitelik_matrisi_paneli.png`, `cikti/oznitelik_matrisi_raporu.txt`.
