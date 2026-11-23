# Ödev 8.1: OpenCV StereoBM ve StereoSGBM ile Fark Haritası (Disparity Map) Oluşturma ve Derinlik Analizi

Bu çalışma, Middlebury Stereo Veri Seti'ndeki ünlü **Tsukuba** sahnesinin 1. ve 3. kameraları kullanılarak OpenCV'nin yerel blok eşleştirme (**StereoBM**) ve yarı-küresel blok eşleştirme (**StereoSGBM**) algoritmalarıyla fark (disparite) haritalarının üretilmesini, renklerin fiziksel anlamını ve gerçek derinlik ölçümü sağlayıp sağlamadığının kuramsal analizini içermektedir.

---

## 1. Stereo Görü Geometrisi ve Triangülasyon

Stereo görmede yatay eksende doğrultulmuş (rectified) iki kamera modeli kullanılır. Epipolar geometri gereği sol görüntüdeki bir noktanın sağ görüntüdeki karşılığı **aynı yatay epipolar çizgi (tarama çizgisi / scanline)** üzerindedir.

```mermaid
flowchart TD
    A["Sol Kamera C_L"] ---|Taban Mesafesi B| B["Sağ Kamera C_R"]
    A -->|Odak Uzaklığı f| P["Uzaydaki 3B Nokta: P(X, Y, Z)"]
    B -->|Odak Uzaklığı f| P
    P -.->|İzdüşüm x_L| IL["Sol Görüntü Düzlemi"]
    P -.->|İzdüşüm x_R| IR["Sağ Görüntü Düzlemi"]
    IL & IR --> D["Fark (Disparite): d = x_L - x_R"]
    D --> Z["Fiziksel Derinlik: Z = (f * B) / d"]
```

### 1.1. Benzer Üçgenler ve Derinlik Formülü
Kamera merkezleri $C_L$ ve $C_R$, aralarındaki taban mesafesi $B$ ve odak uzaklığı $f$ olmak üzere benzer üçgenlerden:
$$\frac{B}{Z} = \frac{B - (x_L - x_R)}{Z - f} \implies \frac{B}{Z} = \frac{B - d}{Z - f}$$
Buradan derinlik formülü elde edilir:
$$Z = \frac{f \cdot B}{d}$$

### 1.2. Hata Yayılımı ve Derinlik Hassasiyeti (Non-Linear Quantization)
Disparitedeki $\Delta d$ kadar bir piksel hatasının fiziksel derinlik üzerindeki etkisi:
$$\Delta Z \approx \left| \frac{\partial Z}{\partial d} \right| \Delta d = \frac{f \cdot B}{d^2} \Delta d = \frac{Z^2}{f \cdot B} \Delta d$$
> **Önemli Çıkarım:** Derinlik hatası, mesafenin karesiyle ($Z^2$) orantılı olarak büyür. Yani stereo sistemler yakındaki nesnelerde milimetrik hassasiyet sağlarken, uzaklaştıkça derinlik çözünürlüğü dramatik biçimde düşer.

---

## 2. Soruların Yanıtları ve Kuramsal Değerlendirme

### Soru 1: Bu haritadaki renklerin anlamı nedir?
Oluşturulan renkli fark haritasında `COLORMAP_JET` paleti kullanılmıştır:
* **Kırmızı ve Sarı Tonlar (Sıcak Renkler):** Yüksek disparite değerleridir ($d \approx 20 - 32\text{ piksel}$). Sol ve sağ görüntü arasında yatayda en çok ötelenen nesnelerdir. Bu pikseller kameraya **en yakın ön plan nesneleridir** (Örn: Masa lambası, heykelcik/büst).
* **Mavi ve Lacivert Tonlar (Soğuk Renkler):** Düşük disparite değerleridir ($d \approx 0 - 10\text{ piksel}$). Kameraların bakış açısı değişse bile yatayda çok az ötelenen nesnelerdir. Bu pikseller kameraya **en uzak arka plan nesneleridir** (Örn: Kitaplık, arka duvar).
* **Siyah Bölgeler:** Eşleştirme yapılamayan, sol görüntü kenarında olup sağ kameranın görüş alanında kalmayan (oklüzyon / kapanma) veya dokusuzluk nedeniyle eşiği geçemeyen geçersiz piksellerdir.

### Soru 2: Sizce gerçek bir derinlik ölçümü sağlıyor mu?
**HAYIR, disparite haritası doğrudan fiziksel bir derinlik ölçümü (metre veya milimetre cinsinden mesafe) SAĞLAMAZ.**

Nedenleri:
1. **Kalibrasyon Bilgisi Eksikliği:** Disparite haritası yalnızca bir **piksel farkı matrisidir** ($d \in [0, 32]\text{ px}$). Bunu fiziksel mesafeye ($Z$ metre) dönüştürebilmek için kameraların piksel cinsinden odak uzaklığı ($f_x$) ve iki kamera arasındaki fiziksel mesafe ($B$ metre) kalibre edilmiş olmalıdır.
2. **Göreli Sıralama (Relative Depth):** Kalibrasyonsuz disparite haritası yalnızca "hangi nesne hangisinin önünde" sıralamasını (göreli derinlik) verir.
3. **Doğrultma (Rectification) Ön Şartı:** Eğer kameralar kusursuz şekilde kalibre edilip aynı düzleme doğrultulmamışsa (epipolar çizgiler yatay değilse), piksel farkları derinliği değil açısal distorsiyonu yansıtır.

---

## 3. StereoBM ve StereoSGBM Algoritmalarının Karşılaştırması

| Kriter | OpenCV StereoBM | OpenCV StereoSGBM |
| :--- | :--- | :--- |
| **Algoritma Türü** | Yerel Blok Eşleştirme (Local Block Matching) | Yarı-Küresel Blok Eşleştirme (Semi-Global Matching) |
| **Maliyet Optimizasyonu** | Sadece pencere içi SAD toplamı | 1D dinamik programlama yolları + P1/P2 düzgünlük cezası |
| **Hesaplama Hızı** | **Çok Hızlı (~0.5 - 2 ms)** | Orta / Dengeli (~8 - 25 ms) |
| **Kenar Kalitesi** | Bloklaşma (blocky) ve bulanık sınırlar | **Jilet gibi keskin nesne silüetleri** |
| **Dokusuz Alanlar** | Yoğun boşluklar (Noise / Holes) | **Pürüzsüz doldurma ve tutarlı yüzeyler** |
| **Kullanım Alanı** | Gerçek zamanlı düşük güçlü gömülü sistemler | Otonom sürüş, robotik navigasyon, yüksek doğruluklu 3B |

---

## 4. Çıktılar

* `cikti/disparite_stereobm_renkli.png`: StereoBM ile üretilen 0-32 piksel renkli disparite haritası.
* `cikti/disparite_stereosgbm_renkli.png`: StereoSGBM ile üretilen pürüzsüzleştirilmiş renkli disparite haritası.
* `cikti/karsilastirma_stereobm_sgbm_paneli.png`: Sol/Sağ görüntüler ve iki yöntemin yan yana karşılaştırma paneli.
* `cikti/stereo_analiz_raporu.txt`: Süre ölçümleri ve ayrıntılı kuramsal analiz raporu.
