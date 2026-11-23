# 📂 Hafta 8: Stereo Görüme, Blok Eşleştirme ve Fark Haritaları (Disparity Maps)

Bu klasör, Görüntü İşleme dersinin 8. haftasına ait tüm stereo eşleştirme laboratuvar çalışmalarını ve ev ödevini içerir. Tüm analizlerde Middlebury Stereo Veri Seti'ndeki ünlü **Tsukuba** sahnesinin 1. ve 3. görüntüleri kullanılmıştır.

---

## 📌 Görevler ve Ödev Listesi

| Ödev Kodu | Görev Tanımı | Betik / Kaynak | Çıktılar / Rapor |
| :---: | :--- | :--- | :--- |
| **8.1** | **OpenCV StereoBM ve StereoSGBM Fark Haritası Analizi**<br>• `StereoBM` ve `StereoSGBM` ile disparite haritaları<br>• Renklerin fiziksel anlamı ve gerçek derinlik ölçümü sağlayıp sağlamadığının kuramsal analizi ($Z = (f \cdot B) / d$) | [`main.py`](8.1/main.py)<br>[`README.md`](8.1/README.md) | `cikti/disparite_stereobm_renkli.png`<br>`cikti/disparite_stereosgbm_renkli.png`<br>`cikti/karsilastirma_stereobm_sgbm_paneli.png`<br>`cikti/stereo_analiz_raporu.txt` |
| **8.2** | **Sıfırdan Blok Eşleştirme (Custom Block Matching)**<br>• Hazır kütüphane fonksiyonu olmadan sıfırdan blok eşleştirme<br>• 3B Maliyet Hacmi (Cost Volume), Kutu Filtresi ile SAD toplama ve Parabolik alt-piksel kestirimi<br>• OpenCV StereoBM ile sayısal doğrulama | [`main.py`](8.2/main.py)<br>[`README.md`](8.2/README.md) | `cikti/kendi_blok_eslestirme_renkli.png`<br>`cikti/karsilastirma_kendi_vs_opencv.png`<br>`cikti/blok_eslestirme_raporu.txt` |
| **8.3** | **Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) ve C++ Fonksiyon Göstericileri**<br>• SAD, SSD ve ZNCC metriklerinin Python ve C++17 ile gerçeklenmesi<br>• Hız, ışık dayanımı ve aykırı değer hassasiyeti avantaj/dezavantaj tablosu<br>• C++ tarafında `SimilarityMetricFunc` fonksiyon göstericisi (function pointer) ve Dispatch Table mimarisi | [`main.py`](8.3/main.py)<br>[`main.cpp`](8.3/main.cpp)<br>[`README.md`](8.3/README.md) | `cikti/sad_ssd_zncc_karsilastirma.png`<br>`cikti/metrikler_karsilastirma_raporu.txt`<br>`cikti/cpp_disparite_*.pgm` |
| **8.4** | **Sıfırdan SGBM (Semi-Global Matching) ve Düzgünlük (Smoothness) Analizi**<br>• Hirschmüller'in 1B dinamik programlama formülüyle 4 yönlü maliyet toplama ($S(p, d) = \sum L_r(p, d)$)<br>• Smoothness parametrelerinin ($P_1$ ve $P_2$) kuramsal ve deneysel analizi ($P_1=0$ vs Optimal vs Aşırı Düzgünlük) | [`main.py`](8.4/main.py)<br>[`README.md`](8.4/README.md) | `cikti/sgbm_duzgunluk_karsilastirma.png`<br>`cikti/sgbm_optimal_renkli.png`<br>`cikti/sgbm_analiz_raporu.txt` |
| **8.5** | **Ev Ödevi: Seyrek (Sparse) Stereo ve Yoğun (Dense) Stereo Kıyaslaması**<br>• Canny ile kenar bölgelerinin tespiti (%7.94 piksel kapsamı)<br>• Yalnızca kenarlar üzerinde seyrek stereo fark haritası hesabı<br>• Yoğun stereo ile hız (10.25x hızlanma) ve doğruluk (kenarlarda %86.8 uyum, dokusuz alanda sıfır hata) kıyaslaması | [`main.py`](8.5/main.py)<br>[`README.md`](8.5/README.md) | `cikti/seyrek_disparite_renkli.png`<br>`cikti/sol_kenar_maskesi.png`<br>`cikti/seyrek_vs_yogun_paneli.png`<br>`cikti/seyrek_stereo_raporu.txt` |

---

## 🚀 Hızlı Başlangıç

```bash
# 8.1 Ödevi (OpenCV StereoBM ve StereoSGBM):
cd Hafta_8/8.1 && python3 main.py

# 8.2 Ödevi (Sıfırdan Blok Eşleştirme):
cd Hafta_8/8.2 && python3 main.py

# 8.3 Ödevi (SAD, SSD, ZNCC Metrikleri ve C++):
cd Hafta_8/8.3 && python3 main.py
# C++ Fonksiyon Göstericileri Versiyonunu Derleme ve Çalıştırma:
clang++ -std=c++17 -O3 main.cpp -o main_cpp && ./main_cpp

# 8.4 Ödevi (Sıfırdan SGBM ve Smoothness Analizi):
cd Hafta_8/8.4 && python3 main.py

# 8.5 Ödevi (Ev Ödevi: Seyrek Stereo vs. Yoğun Stereo):
cd Hafta_8/8.5 && python3 main.py
```

---

## 🧠 Kuramsal Soru & Cevap Özeti

### 1. Disparite haritasındaki renklerin anlamı nedir?
* **Kırmızı / Sarı (Sıcak Renkler):** Yüksek disparite değerleridir ($d \approx 20 - 32\text{ px}$). Sol ve sağ görüntü arasında en fazla yer değiştiren, kameraya **en yakın ön plan nesneleridir** (masa lambası, heykelcik/büst).
* **Mavi / Lacivert (Soğuk Renkler):** Düşük disparite değerleridir ($d \approx 0 - 10\text{ px}$). Bakış açısı değişse de az ötelenen, kameraya **en uzak arka plan nesneleridir** (kitaplık, arka duvar).
* **Siyah Bölgeler:** Eşleştirme yapılamayan oklüzyon (kapanma) veya sol sınır geçersiz alanlarıdır.

### 2. Disparite haritası gerçek bir derinlik ölçümü sağlar mı?
**HAYIR, doğrudan metrik derinlik (metre/mm) sağlamaz; yalnızca göreli derinlik (relative depth ordering) sunar.**
Gerçek derinlik için $Z = \frac{f \cdot B}{d}$ formülü uyarınca kameranın odak uzaklığı ($f$) ve iki kamera arasındaki taban mesafesi ($B$) bilinmelidir. Ayrıca derinlik çözünürlüğü mesafenin karesiyle ters orantılı olarak bozulur ($\Delta Z \approx \frac{Z^2}{f \cdot B} \Delta d$).

### 3. Smoothness (Yumuşak Geçiş) parametresi ne işe yarar?
Dokusuz yüzeylerde piksel eşleştirme kararsız kalıp tuz-biber gürültüsü üretir. Smoothness cezaları uzamsal sürekliliği (spatial coherence) sağlar:
* **$P_1$ (Küçük Değişim Cezası):** $|\Delta d| = 1$ olduğunda uygulanır; eğimli ve kavisli yüzeylerde (küre, silindir, yüz hatları) yumuşak geçişe izin verir.
* **$P_2$ (Büyük Sıçrama Cezası, $P_2 > P_1$):** $|\Delta d| > 1$ olduğunda uygulanır; nesne sınırlarında ani derinlik sıçramalarını kontrol eder, sahte gürültü sıçramalarını engeller.

### 4. Seyrek (Sparse) Stereo vs. Yoğun (Dense) Stereo kıyaslaması nedir?
* **Hız:** Seyrek stereo sahnenin yalnızca kenar bölgelerini (%7.94 piksel) işlediği için yoğun stereoya göre **10.25 kat daha hızlıdır**.
* **Doğruluk:** Yoğun stereo dokusuz alanlarda apertür problemi nedeniyle sahte derinlik gürültüsü üretirken; seyrek stereo bu belirsiz alanları boş bırakarak **%100 emin olunan nesne konturlarında hatasız derinlik sağlar**.
