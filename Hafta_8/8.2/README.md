# Ödev 8.2: Sıfırdan Blok Eşleştirme (Custom Block Matching) Algoritması

Bu çalışmada, OpenCV'nin `StereoBM` veya başka herhangi bir hazır stereo kütüphane fonksiyonu **kullanılmadan**, stereo fark haritası (disparity map) üreten yerel blok eşleştirme algoritması sıfırdan geliştirilmiştir.

---

## 1. Algoritma Mimarisi ve Matematiksel Modeli

Klasik yerel blok eşleştirme (Local Block Matching), epipolar hatta bulunan her $d \in [0, d_{max}-1]$ disparite adımı için sol blok ile sağ blok arasındaki benzerlik maliyetini toplar ve en küçük maliyete sahip dispariteyi seçer.

```mermaid
flowchart TD
    A["Sol Görüntü I_L ve Sağ Görüntü I_R"] --> B["Epipolar Öteleme: I_R(x - d, y)"]
    B --> C["Mutlak Piksel Farkı: |I_L(x, y) - I_R(x-d, y)|"]
    C --> D["Pencere Boyunca Toplama (Kutu Filtresi / Box Filter)"]
    D --> E["3B Maliyet Hacmi: C(x, y, d)"]
    E --> F["Winner-Takes-All (WTA): d* = argmin C(x, y, d)"]
    F --> G["Parabolik Alt-Piksel Enterpolasyonu"]
    G --> H["Nihai Yüksek Kaliteli Disparite Haritası"]
```

### 1.1. 3 Boyutlu Maliyet Hacmi (Cost Volume)
Sol referans piksel $(x, y)$ ve olası bir $d$ disparite kayması için temel piksel eşleştirme maliyeti:
$$e(x, y, d) = |I_L(x, y) - I_R(x - d, y)|$$

$(2k+1) \times (2k+1)$ boyutundaki $W$ penceresi içindeki toplam blok maliyeti (SAD):
$$C(x, y, d) = \sum_{j=-k}^{k} \sum_{i=-k}^{k} e(x+i, y+j, d)$$

Bu işlem $H \times W \times d_{max}$ boyutlarında üç boyutlu bir tensör (Cost Volume) üretir.

### 1.2. Disparite Seçimi (Winner-Takes-All: WTA)
Her piksel bağımsız olarak değerlendirilir:
$$d^*(x, y) = \arg\min_{0 \le d < d_{max}} C(x, y, d)$$

### 1.3. Parabolik Alt-Piksel Hassasiyeti (Sub-pixel Refinement)
Ayrık tamsayı disparitelerdeki basamaklanma etkisini (staircasing artifact) önlemek için kazanan $d^*$ noktasının komşuları $C(d^*-1)$, $C(d^*)$ ve $C(d^*+1)$ kullanılarak yerel bir parabol uydurulur:
$$\Delta d = \frac{C(d^*-1) - C(d^*+1)}{2 \cdot [C(d^*-1) - 2C(d^*) + C(d^*+1)]}$$
$$d_{\text{sub}} = d^* + \Delta d \quad (\Delta d \in [-1, 1])$$

---

## 2. Sayısal Deney ve Karşılaştırma Sonuçları

| Parametre / Metrik | Sıfırdan Blok Eşleştirme (Custom BM) | OpenCV StereoBM |
| :--- | :---: | :---: |
| **Pencere Boyutu** | $9 \times 9$ | $9 \times 9$ |
| **Maksimum Disparite** | $32\text{ piksel}$ | $32\text{ piksel}$ |
| **Alt-Piksel Desteği** | ✅ Parabolik Enterpolasyon | ✅ Fixed-point 16x |
| **Çalışma Süresi** | **~25 - 35 ms** (Vektörize) | **~2.3 ms** (SSE/AVX C++) |
| **Doğruluk Doğrulaması** | Merkez ROI klasik döngü farkı: **0.0000 px** | Referans C++ İmplemantasyonu |

---

## 3. Çıktılar

* `cikti/kendi_blok_eslestirme_renkli.png`: Sıfırdan yazılan algoritmanın renkli disparite haritası.
* `cikti/kendi_blok_eslestirme_gri.png`: Ham gri seviye disparite matrisi.
* `cikti/karsilastirma_kendi_vs_opencv.png`: Sıfırdan algoritma ile OpenCV StereoBM karşılaştırma paneli.
* `cikti/blok_eslestirme_raporu.txt`: Süre ve doğrulama metrikleri raporu.
