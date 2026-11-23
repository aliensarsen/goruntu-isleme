# Görüntü İşleme ve Bilgisayarlı Görme Ödev Deposu

**Öğrenci:** aliensarsen  
**Ders:** Görüntü İşleme / Bilgisayarlı Görme  
**Depo:** [github.com/aliensarsen/goruntu-isleme](https://github.com/aliensarsen/goruntu-isleme)

---

## 📌 İsimlendirme ve Dizin Formatı
Ödevler hafta hafta ve ödev numarasına göre **`[Hafta].[Ödev]`** formatında yapılandırılmıştır:
- Örnek: **`1.2`** $\rightarrow$ 1. Haftanın 2. Ödevi
- Örnek: **`5.4`** $\rightarrow$ 5. Haftanın 4. Ödevi

---

## 📂 Hafta 1: Görüntü İşleme Temelleri ve Boyutlandırma

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **1.1** | **Klasördeki Resimleri 1024x768 Boyutuna Ölçekleme**<br>• Klasördeki resimlerin toplu taranması<br>• `cv2.INTER_AREA` ile yüksek kaliteli yeniden boyutlandırma | `cikti/`<br>`resize_cikti.txt` | [📂 İncele](Hafta_1/1.1/) |

---

## 📂 Hafta 2: Nicemleme, Threading ve Nokta Dönüşümleri

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **2.1** | **8-bit → 6-bit Nicemleme**<br>• 256 seviyeden 64 seviyeye kuantalama<br>• Kuantalama hata fark görseli | `6bit.png`<br>`fark.png` | [📂 İncele](Hafta_2/2.1/) |
| **2.2** | **4 Parça × 4 Thread Parlaklık İşlemleri**<br>• 4 bağımsız kadranda farklı dönüşümler<br>• 1 thread vs 4 thread süre kıyaslaması | `parca_sonuc.png`<br>`parca_thread_cikti.txt` | [📂 İncele](Hafta_2/2.2/) |
| **2.3** | **Parça Histogramları ve Birleştirme**<br>• 4 parça histogramı toplayıp doğrulama (Fark = 0)<br>• Histogram çizim grafiği | `histogram.png`<br>`histogram_thread_cikti.txt` | [📂 İncele](Hafta_2/2.3/) |
| **2.4** | **Histogram Süre Kıyaslaması (1 Thread vs. 4 Thread)**<br>• 20 tekrarlı süre ölçümü ve hızlanma analizi | `histogram_sure_cikti.txt` | [📂 İncele](Hafta_2/2.4/) |
| **2.5** | **Parlaklık ve Kontrast Dönüşümü ($0.75 \cdot x + 20$)**<br>• Çarpma, toplama ve bileşik etkiler<br>• 2x2 karşılaştırma paneli | `karsilastirma.png`<br>`donusum.png` | [📂 İncele](Hafta_2/2.5/) |

---

## 📂 Hafta 3: Kontrast Germe, Histogram Eşitleme, CLAHE ve Filtreler

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **3.1** | **Min-Max Doğrusal Kontrast Germe**<br>• $[min, max] \rightarrow [0, 255]$ dinamik aralık genişletme<br>• Özel fonksiyon vs `cv2.normalize` (Fark = 0) | `cikti/`<br>`rapor.txt` | [📂 İncele](Hafta_3/3.1/) |
| **3.2** | **Histogram Eşitleme (Histogram Equalization)**<br>• CDF ile kümülatif histogram eşitleme<br>• Özel CDF algoritması vs `cv2.equalizeHist` (Fark = 0) | `cikti/`<br>`rapor.txt` | [📂 İncele](Hafta_3/3.2/) |
| **3.3** | **CLAHE (Kontrast Sınırlı Adaptif Histogram Eşitleme)**<br>• 8x8 karolar üzerinde yerel kontrast iyileştirme<br>• Kırpma sınırı ve çift doğrusal enterpolasyon | `cikti/`<br>`rapor.txt` | [📂 İncele](Hafta_3/3.3/) |
| **3.4** | **3x3 Ortalama (Mean/Box) Filtresi**<br>• Gauss gürültüsünü 3x3 çekirdekle yumuşatma<br>• +9 dB PSNR artışı ve `cv2.blur` doğrulaması | `cikti/`<br>`rapor.txt` | [📂 İncele](Hafta_3/3.4/) |
| **3.5** | **5x5 Medyan Filtresi**<br>• Tuz-biber gürültüsünü medyan sıralama ile giderme<br>• +31 dB PSNR artışı ve `cv2.medianBlur` doğrulaması | `cikti/`<br>`rapor.txt` | [📂 İncele](Hafta_3/3.5/) |

---

## 📂 Hafta 4: Kenar Algoritmaları ve Gradyan Operatörleri

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **4.1** | **Prewitt X Gradyan Operatörü**<br>• $5 \times 5$ Gauss yumuşatma ($\sigma=1.0$) ve Prewitt X çekirdeği<br>• Yatay türev ile düşey kenarların çıkarılması | `kamera_prewitt_gx.png`<br>`panel_prewitt_x.png` | [📂 İncele](Hafta_4/4.1/) |
| **4.2** | **Prewitt Y Gradyan Operatörü**<br>• Prewitt Y çekirdeği ile düşey türev hesabı<br>• Yatay kenarların vurgulanması | `kamera_prewitt_gy.png`<br>`panel_prewitt_y.png` | [📂 İncele](Hafta_4/4.2/) |
| **4.3** | **3x3 Sobel Operatörü ve Gradyan Büyüklüğü**<br>• Sobel $G_x, G_y$, büyüklük ($|\nabla I|$) ve %20 dinamik eşik<br>• 2x3 kapsamlı analiz paneli | `kamera_sobel_hypot.png`<br>`panel_sobel.png` | [📂 İncele](Hafta_4/4.3/) |
| **4.4** | **Prewitt ve Sobel Karşılaştırmalı Analizi**<br>• İki gradyan yönteminin büyüklük ve ikili kenar kıyası<br>• %97.90 benzerlik (IoU) ve fark analizi | `karsilastirma_prewitt_sobel.png`<br>`rapor.txt` | [📂 İncele](Hafta_4/4.4/) |
| **4.5** | **3x3 Laplacian 2. Mertebe Kenar Tespiti**<br>• Yön bağımsız (izotropik) Laplacian operatörü<br>• 8-komşuluklu sıfır geçişi (zero-crossing) ve gürültü analizi | `kamera_laplacian_gauss_ikili.png`<br>`panel_laplacian.png` | [📂 İncele](Hafta_4/4.5/) |
| **4.6** | **7x7 Analitik LoG (Laplacian of Gaussian)**<br>• $\sigma=1.0$ formülünden $7 \times 7$ analitik çekirdek üretimi<br>• Sıfır toplam ve mutlak normalizasyon ile sıfır geçişi | `kamera_log_ikili.png`<br>`panel_log.png` | [📂 İncele](Hafta_4/4.6/) |
| **4.7** | **OpenCV Canny ve Kapsamlı Başarım Analizi**<br>• Çok aşamalı Canny (NMS + histerezis 50/100)<br>• 9 varyant × 3 görüntü benchmark: Süre (ms) ve F1 skoru | `olcumler.csv`<br>`karsilastirma_tum_yontemler.png` | [📂 İncele](Hafta_4/4.7/) |

---

## 📂 Hafta 5: Renk Kanalları, Histogramlar ve Renk Uzayı Dönüşümleri

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **5.1** | **Renkli Görüntü Kanal Histogramları ve Siyah-Beyaz Dönüşümü**<br>• Mavi, Yeşil, Kırmızı kanalları ayrı histogram analizi<br>• Gri seviye (Grayscale) ve ikili siyah-beyaz (Otsu & Fixed Threshold) | `output_grayscale.jpg`<br>`output_binary_otsu.jpg`<br>`histogram_analiz_sonucu.png` | [📂 İncele](Hafta_5/5.1/) |
| **5.2** | **Özel `calcHist` Fonksiyonu ve Kanal Histogramları**<br>• `cv2.calcHist()` kullanılmadan sıfırdan histogram fonksiyonu<br>• Her kanal için ayrı ayrı hesaplama ve OpenCV doğrulama (Fark = 0.0) | `custom_calc_hist()`<br>`custom_histogram_grafikleri.png` | [📂 İncele](Hafta_5/5.2/) |
| **5.3** | **Özel Gri Dönüşüm ve OpenCV Mutlak Hata Analizi**<br>• ITU-R BT.601 standardı ile `custom_bgr2gray()` formülü ($Y = 0.299R + 0.587G + 0.114B$)<br>• OpenCV `cv2.cvtColor()` ile piksel mutlak farkı (SAD = 7, %99.99 Eşleşme) | `output_gray_opencv.jpg`<br>`output_gray_custom.jpg`<br>`gri_donusum_ve_hata_analizi.png` | [📂 İncele](Hafta_5/5.3/) |
| **5.4** | **Renk Uzayı Dönüşümleri, Fonksiyon Göstericileri & Hata Doğrulaması**<br>• BGR $\leftrightarrow$ RGB, RGBA, BGRA, Grayscale<br>• Python First-Class Functions / Dispatch Table mimarisi<br>• OpenCV ile sayısal doğrulama (Beklenen Hata: 0, BGR/RGB/RGBA/BGRA = 0.0) | `main.py`<br>`main.cpp` (Bonus C++)<br>`karsilastirma_ve_hata_paneli.png` | [📂 İncele](Hafta_5/5.4/) |
| **5.5** | **X-Ray Görüntülerinde Sahte Renklendirme ve Güvenlik Paleti Analizi**<br>• HUMS X-Ray veri setinden 5 adet tehdit görselinin griye dönüştürülmesi<br>• Havalimanı standardı 3-renk (Dual-Energy Material) sahte renklendirme (LUT)<br>• Çift enerji fiziksel bilgi kaybı analizi, PSNR/MSE metrikleri ve öz eleştiri | `main.py`<br>`tum_gorseller_renklendirme_paneli.png`<br>`outputs/` | [📂 İncele](Hafta_5/5.5/) |

---

## 📂 Hafta 6: Hough Dönüşümleri (Doğru, Çember, Eş Merkezli Çemberler ve CUDA)

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **6.1** | **OpenCV HoughLines ve HoughLinesP ile Doğru Tespiti**<br>• Canny + 3x3 medyan filtreleme<br>• Standart Hough ve Olasılıksal Hough doğru parçaları | `dogrular_houghlines.png`<br>`dogrular_houghlinesp.png` | [📂 İncele](Hafta_6/6.1/) |
| **6.2** | **Özel Hough Doğru Dönüşümü ve Oylama Matrisi**<br>• Polar doğru $(\rho, \theta)$ modeliyle sıfırdan akümülatör<br>• Inferno ısı haritası ve NMS ile tepe tespiti | `oylama_matrisi.png`<br>`dogrular_kendi.png` | [📂 İncele](Hafta_6/6.2/) |
| **6.3** | **OpenCV HoughCircles ile Çember Tespiti**<br>• Canny + medyan ve `HOUGH_GRADIENT`<br>• Smarties şekerlerinin merkez ve yarıçap tespiti (12 çember) | `cemberler_houghcircles.png`<br>`rapor.txt` | [📂 İncele](Hafta_6/6.3/) |
| **6.4** | **Özel 3 Boyutlu Hough Çember Dönüşümü**<br>• $[y, x, r]$ 3B akümülatör matrisinde sıfırdan oylama<br>• Oy/çevre normalizasyonu ve 2B izdüşüm ısı haritası | `oylama_matrisi_merkezler.png`<br>`cemberler_kendi.png` | [📂 İncele](Hafta_6/6.4/) |
| **6.5** | **Gradyan Yönlü Eş Merkezli Çember Tespiti**<br>• Sobel normali doğrultusunda merkez oylaması<br>• Aynı sütundaki çoklu tepelerle eş merkezli 2 küme | `oylama_merkez_skoru.png`<br>`cemberler_es_merkezli.png` | [📂 İncele](Hafta_6/6.5/) |
| **6.6** | **CUDA ile Paralel Hough Line Oylaması**<br>• `hough_line.cu` CUDA C çekirdeği ve atomicAdd<br>• CPU ile mutlak fark = 0 ve 37x - 62x GPU hızlanması | `dogrular_cuda.png`<br>`test.txt` | [📂 İncele](Hafta_6/6.6/) |

---

## 📂 Hafta 7: Renk Uzayları, Görüntü Formatları ve Dönüşüm Analizi

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **7.1** | **Görev 1: Renk Uzayları Araştırması**<br>• RGB, HSV, YUV, CIE L\*a\*b\*, Grayscale, CMYK kuramsal ve pratik karşılaştırması<br>• Avantaj/dezavantajlar, kullanım alanları ve problem eşleştirmeleri | `renk_uzaylari_karsilastirma.png`<br>`README.md` | [📂 İncele](Hafta_7/7.1/) |
| **7.2** | **Görev 2: 1000x1000 BMP Boyut ve Kanal Analizi**<br>• 24-bit $1000 \times 1000$ renkli BMP $\rightarrow$ 8-bit gri seviye BMP dönüşümü<br>• DIB/BMP başlıkları, 1024 baytlık renk paleti ve kanal sayısı kıyaslaması ($3{,}000{,}054$ vs $1{,}001{,}078$ bayt) | `gri_1000x1000.bmp`<br>`boyut_analizi_raporu.txt`<br>`karsilastirma_gorsel.png` | [📂 İncele](Hafta_7/7.2/) |
| **7.3** | **Görev 3: 8K BMP Düzenleme ve Hassas Süre Ölçümü**<br>• 8K UHD ($7680 \times 4320 \times 3$) 24-bit BMP görüntüsü ($99{,}532{,}854$ bayt)<br>• OpenCV ile açma; piksel değerlerini 2'ye bölme (`img // 2`, `>> 1`, in-place, `cv2.divide`, threading)<br>• Dosya açma/kaydetme hariç yalnız düzenleme süresi (8.67 ms / 10.69 GB/sn) | `8k_duzenlenmis.bmp`<br>`sure_ve_performans_raporu.txt`<br>`8k_karsilastirma_ve_sure.png`<br>`8k_onizleme_*.jpg` | [📂 İncele](Hafta_7/7.3/) |
| **7.4** | **Görev 4: Renk Uzayları Dönüşümü (HSV, HSI, YUV, CIE Lab) ve BMP Kaydetme**<br>• RGB BMP görüntüsünün HSV, HSI, YUV, CIE L\*a\*b\* uzaylarına dönüştürülmesi<br>• Sıfırdan Gonzalez & Woods formülüyle HSI fonksiyonu ($I = (R+G+B)/3$)<br>• Her bir uzayın 3-kanallı 24-bit BMP olarak kaydedilmesi ve 5x4 ızgara paneli | `resim_hsv.bmp`<br>`resim_hsi.bmp`<br>`resim_yuv.bmp`<br>`resim_cielab.bmp`<br>`renk_uzaylari_paneli.png`<br>`donusum_raporu.txt` | [📂 İncele](Hafta_7/7.4/) |
| **7.5** | **Görev 5: Ten Rengi Tespiti (RGB, YCbCr, HSV) ve Ten Dışı Tam Kırmızı Gösterme**<br>• 21 farklı etnik yüze sahip görüntüde ten rengi segmentasyonu<br>• RGB (Peer et al.), YCbCr (Chai & Ngan) ve HSV kuralları<br>• Ten olmayan tüm piksellerin tam kırmızı `[0, 0, 255]` yapılması ve karşılaştırmalı paneli | `ten_rgb.png`<br>`ten_ycbcr.png`<br>`ten_hsv.png`<br>`karsilastirma_ten_paneli.png`<br>`ten_maskeleri_paneli.png`<br>`ten_tespiti_raporu.txt` | [📂 İncele](Hafta_7/7.5/) |
| **7.6** | **Görev 6: Video/Webcam Hareketli Bölge Tespiti (ROI) ve Ten Rengi Renklendirme**<br>• Video akışı / kamera çerçeve farkı ($|G_t - G_{t-1}| > 20$, adaptif hareket eşiği $>1200\text{ px}$)<br>• Hareketli ROI tespiti ve arka planı karartma (%45 aydınlık)<br>• Sadece hareketli ROI içinde YCbCr & HSV ten tespiti ve yarı saydam yeşil renklendirme | `hareket_ve_ten_tespiti.png`<br>`hareket_ve_ten_paneli.png`<br>`hareket_ve_ten_raporu.txt` | [📂 İncele](Hafta_7/7.6/) |
| **7.7** | **Görev 7: Trafik İşaretlerinde Kırmızı Çember Tespiti (Kaggle GTSRB Veri Seti)**<br>• Kaggle GTSRB trafik işaretleri kıyaslaması (Hız 50, 30, Geçiş Yasağı, Üçgen, Dikdörtgen)<br>• Çoklu renk uzayı kırmızı segmentasyonu (HSV, YCbCr, CIE L\*a\*b\*) hibrit füzyonu<br>• `cv2.HoughCircles` çember tespiti ve dairesellik ($\ge 0.70$) geometrik doğrulaması | `trafik_tabelalari_tespit_paneli.png`<br>`renk_uzaylari_kirmizi_maske_paneli.png`<br>`hough_tespit_raporu.txt` | [📂 İncele](Hafta_7/7.7/) |

---

## 📂 Hafta 8: Stereo Görüme, Blok Eşleştirme ve Fark Haritaları (Disparity Maps)

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **8.1** | **OpenCV StereoBM ve StereoSGBM Fark Haritası Analizi**<br>• `StereoBM` ve `StereoSGBM` ile Tsukuba disparite haritası<br>• Renklerin fiziksel anlamı ve gerçek derinlik ölçümü ($Z = f \cdot B / d$) analizi | `disparite_stereobm_renkli.png`<br>`disparite_stereosgbm_renkli.png`<br>`karsilastirma_stereobm_sgbm_paneli.png` | [📂 İncele](Hafta_8/8.1/) |
| **8.2** | **Sıfırdan Blok Eşleştirme (Custom Block Matching)**<br>• Hazır kütüphane fonksiyonu olmadan 3B Cost Volume ve kutu filtresi ile blok eşleştirme<br>• Parabolik alt-piksel kestirimi ve OpenCV StereoBM sayısal doğrulaması | `kendi_blok_eslestirme_renkli.png`<br>`karsilastirma_kendi_vs_opencv.png`<br>`blok_eslestirme_raporu.txt` | [📂 İncele](Hafta_8/8.2/) |
| **8.3** | **Blok Benzerlik Metrikleri (SAD, SSD, ZNCC) ve C++ Fonksiyon Göstericileri**<br>• SAD, SSD ve ZNCC metriklerinin Python ve C++17 ile gerçeklenmesi<br>• Hız, ışık dayanımı ve aykırı değer tablosu; C++ `SimilarityMetricFunc` Dispatch Table | `sad_ssd_zncc_karsilastirma.png`<br>`metrikler_karsilastirma_raporu.txt`<br>`cpp_disparite_*.pgm` | [📂 İncele](Hafta_8/8.3/) |
| **8.4** | **Sıfırdan SGBM (Semi-Global Matching) ve Düzgünlük (Smoothness) Analizi**<br>• 4 yönlü 1B dinamik programlama yolları boyunca maliyet toplama<br>• Smoothness parametrelerinin ($P_1, P_2$) tuz-biber gürültüsü ve yüzey sürekliliğindeki rolü | `sgbm_duzgunluk_karsilastirma.png`<br>`sgbm_optimal_renkli.png`<br>`sgbm_analiz_raporu.txt` | [📂 İncele](Hafta_8/8.4/) |
| **8.5** | **Ev Ödevi: Seyrek (Sparse) Stereo ve Yoğun (Dense) Stereo Kıyaslaması**<br>• Canny ile kenar bölgelerinin tespiti (%7.94 piksel kapsamı)<br>• Yalnızca kenarlar üzerinde seyrek stereo fark haritası ve yoğun stereo ile hız/doğruluk kıyası | `seyrek_disparite_renkli.png`<br>`sol_kenar_maskesi.png`<br>`seyrek_vs_yogun_paneli.png` | [📂 İncele](Hafta_8/8.5/) |

---

## 🛠️ Genel Gereksinimler ve Çalıştırma
```bash
pip install opencv-python numpy matplotlib
```
Herhangi bir ödevi çalıştırmak için ilgili klasöre gidip `main.py` dosyasını çalıştırmanız yeterlidir:
```bash
cd Hafta_8/8.1 && python3 main.py
cd Hafta_8/8.2 && python3 main.py
cd Hafta_8/8.3 && python3 main.py
cd Hafta_8/8.4 && python3 main.py
cd Hafta_8/8.5 && python3 main.py
```
*(Tüm betikler resim parametresi verilmediğinde sentetik renkli bir görsel üretip otomatik olarak testleri tamamlar).*
