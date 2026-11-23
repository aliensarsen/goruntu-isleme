# Ödev 8.3: Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) ve C++ Fonksiyon Göstericileri

Bu çalışmada stereo blok eşleştirmede kullanılan 3 temel benzerlik metriği (**SAD**, **SSD** ve **ZNCC**) hem Python hem de modern C++ (C++17) üzerinde **fonksiyon göstericileri (Function Pointers / Dispatch Table)** mimarisiyle gerçeklenmiş, hız, ışık dayanımı ve aykırı değer hassasiyeti yönünden karşılaştırılmıştır.

---

## 1. Benzerlik Metriklerinin Matematiksel Modelleri

$(2k+1) \times (2k+1)$ boyutundaki bir $W$ penceresi için:

### 1.1. SAD (Sum of Absolute Differences - Mutlak Farklar Toplamı)
$$C_{\text{SAD}}(x, y, d) = \sum_{j=-k}^{k} \sum_{i=-k}^{k} |I_L(x+i, y+j) - I_R(x+i-d, y+j)|$$
- Hedef: $\arg\min_d C_{\text{SAD}}(d)$
- Özellik: Yalnızca toplama ve mutlak çıkarma içerir; donanım üzerinde en az güç harcayan metriktir.

### 1.2. SSD (Sum of Squared Differences - Kareler Farkı Toplamı)
$$C_{\text{SSD}}(x, y, d) = \sum_{j=-k}^{k} \sum_{i=-k}^{k} (I_L(x+i, y+j) - I_R(x+i-d, y+j))^2$$
- Hedef: $\arg\min_d C_{\text{SSD}}(d)$
- Özellik: Gaussian gürültü modelinde istatistiksel olarak optimaldir. Ancak büyük hataları karesel cezalandırdığından oklüzyon ve speküler yansımalarda çok hassastır.

### 1.3. ZNCC (Zero-mean Normalized Cross-Correlation - Sıfır Ortalamalı Normalize Çapraz Korelasyon)
$$ZNCC(x, y, d) = \frac{\sum_{(i,j) \in W} (I_L(x+i, y+j) - \mu_L) \cdot (I_R(x+i-d, y+j) - \mu_R)}{\sqrt{\sum_{(i,j) \in W} (I_L(x+i, y+j) - \mu_L)^2 \cdot \sum_{(i,j) \in W} (I_R(x+i-d, y+j) - \mu_R)^2 + \epsilon}}$$
- Hedef: $\arg\max_d ZNCC(d) \in [-1.0, +1.0]$
- Özellik: İki kamera arasında doğrusal aydınlık veya kazanç (gain/bias) farkı olduğunda ($I_R = \alpha I_L + \beta$) **tamamen bağışıktır (Invariant)**.

---

## 2. Metriklerin Avantaj ve Dezavantaj Tablosu

| Metrik | Matematiksel Formül | Hesaplama Hızı | Işık Değişimi Dayanımı | Aykırı Değer (Outlier) Hassasiyeti | Avantajları | Dezavantajları | En Uygun Senaryo |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| **SAD** | $\sum \|I_L - I_R\|$ | **Çok Yüksek** (~24 ms / C++ 168 ms) | **Zayıf** (Işık farkından doğrudan etkilenir) | Doğrusal (Düşük hassasiyet) | • Minimum işlem yükü<br>• SIMD/GPU ile yüksek paralellik<br>• Düşük güç tüketimi | • Pozlama ve ışık farkında hızla yanılır | Gerçek zamanlı robotik, FPGA, gömülü stereo sistemler |
| **SSD** | $\sum (I_L - I_R)^2$ | **Yüksek** (~15 ms / C++ 136 ms) | **Zayıf** (Karesel hata büyümesi) | **Çok Yüksek** (Karesel artış) | • Gaussian gürültüde optimal<br>• Belirgin ve keskin minimumlar | • Speküler parlamalarda ve sınırlarda aşırı sapma | Kontrollü stüdyo ortamı, homojen aydınlatmalı iç mekan |
| **ZNCC** | $\frac{\sum \tilde{I}_L \tilde{I}_R}{\sigma_L \sigma_R}$ | **Orta** (~31 ms / C++ 471 ms) | **Mükemmel** (Doğrusal bağımsız: $I_R = a I_L + b$) | **Dengeli** (Normalize aralık $[-1, 1]$) | • İki kamera arasındaki kazanç/parlaklık farkına tam bağışıklık<br>• Dış ortamda yüksek kararlılık | • Karekök ve bölme nedeniyle yüksek işlem maliyeti | Otonom araçlar, dış mekan robotik, değişken hava koşulları |

---

## 3. C++ Fonksiyon Göstericileri (Function Pointers) Mimarisi

Hocanın belirttiği şart doğrultusunda, C++ tarafında tüm metrikler **birebir aynı imza (signature)** ile tanımlanmış ve bir fonksiyon göstericisi (`SimilarityMetricFunc`) üzerinden dinamik olarak çağrılmıştır:

```mermaid
flowchart TD
    A["Görüntü Çifti (PPM)"] --> B["Fonksiyon Göstericisi: SimilarityMetricFunc"]
    B -->|Dispatch: compute_sad| C["SAD Algoritması"]
    B -->|Dispatch: compute_ssd| D["SSD Algoritması"]
    B -->|Dispatch: compute_zncc| E["ZNCC Algoritması"]
    C & D & E --> F["Ortak Blok Eşleştirme Motoru: stereo_match_with_function_pointer()"]
    F --> G["PGM Disparite Haritaları"]
```

### 3.1. C++ Prototipi ve Dispatch Table
```cpp
// Benzer parametre sayısı ve türleri ile fonksiyon göstericisi prototipi:
typedef double (*SimilarityMetricFunc)(const ImageGray& left,
                                       const ImageGray& right,
                                       int xl, int yl,
                                       int xr, int yr,
                                       int win_size);

// Dispatch Tablosu:
std::vector<MetricDispatchEntry> dispatch_table = {
    {"SAD",  compute_sad,  false},
    {"SSD",  compute_ssd,  false},
    {"ZNCC", compute_zncc, true}
};
```

### 3.2. C++ Kodunu Derleme ve Çalıştırma
Herhangi bir harici kütüphane bağımlılığı olmaksızın (saf C++17 standart kütüphanesiyle) derlenir:
```bash
clang++ -std=c++17 -O3 Hafta_8/8.3/main.cpp -o Hafta_8/8.3/main_cpp
./Hafta_8/8.3/main_cpp
```

---

## 4. Çıktılar

* `cikti/disparite_sad.png`: SAD metriği ile üretilen renkli disparite haritası.
* `cikti/disparite_ssd.png`: SSD metriği ile üretilen renkli disparite haritası.
* `cikti/disparite_zncc.png`: ZNCC metriği ile üretilen renkli disparite haritası.
* `cikti/sad_ssd_zncc_karsilastirma.png`: 3 yöntemin yan yana karşılaştırma paneli.
* `cikti/metrikler_karsilastirma_raporu.txt`: Süreler ve avantaj/dezavantaj metin raporu.
* `cikti/cpp_disparite_*.pgm`: C++ fonksiyon göstericileri tarafından üretilen ham PGM dosyaları.
