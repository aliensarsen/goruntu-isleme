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

## 📂 Hafta FFT: 1B ve 2B Fourier Dönüşümü (DFT / Cooley-Tukey FFT) ve Frekans Filtreleri

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **FFT.1–3** | **1B Sinüs Vektörü, Genlik/Oran Gürültüsü, Gauss ve Medyan Filtre**<br>• Faz/genlik/periyot sinüs üretimi, Gauss & impuls gürültü ve 1B filtreleme (Medyan +26.7 dB) | `sinus_vektor_paneli.png`<br>`gauss_medyan_karsilastirma.png` | [📂 İncele](Hafta_FFT/) |
| **FFT.4–6** | **1B DFT, Sıfırdan Cooley-Tukey Radix-2 FFT ve Frekans Filtresi**<br>• `fft_1d` ($24.7\times$ hızlı, `np.fft` farkı $1.4\times 10^{-13}$), 50 Hz+30 Hz analizi, eşik altı silme (+23.96 dB) | `harmonik_vektor_paneli.png`<br>`frekans_filtresi_paneli.png` | [📂 İncele](Hafta_FFT/FFT.4/) |
| **FFT.7–10** | **2B DFT/FFT, Gürültü Spektrumu, Ters DFT/ZNCC ve 2B Filtreler**<br>• Ayrılabilir 2B FFT, Gauss/Tuz-Biber spektrumu, ZNCC=1.000000 geri dönüş, LPF/HPF/BPF/BRF | `2b_dft_harmonik_paneli.png`<br>`frekans_filtreleri_paneli.png` | [📂 İncele](Hafta_FFT/FFT.10/) |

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

## 📂 Hafta 9: Öznitelik Çıkarımı ve Yerel Görüntü Tanımlayıcıları (Feature Extraction)

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **9.1** | **$n \times n$ Komşulukta 8-Seleli Parlaklık Histogramı (Baskın Sele ID $\times 32$)**<br>• Her pikselin $n \times n$ komşuluğunda 8-seleli histogram ve en yüksek sele ID ataması<br>• Parlaklığın 32 ile çarpılarak kenar koruyan mod filtresi / 3-bit posterizasyon incelemesi | `mod_8sele_n5_x32.png`<br>`komsuluk_8sele_paneli.png`<br>`komsuluk_histogram_raporu.txt` | [📂 İncele](Hafta_9/9.1/) |
| **9.2** | **LBP (Local Binary Patterns) Öznitelik Çıkarımı ve Görselleştirme**<br>• Sıfırdan 8-komşulu ($P=8, R=1$) temel LBP ve 59-seleli Uniform LBP ($\text{LBP}^{u2}_{8,1}$)<br>• $4 \times 4$ uzamsal LBP öznitelik vektörü (944 boyut) ve monotonik ışık değişmezliği | `lbp_oznitelik_resmi.png`<br>`lbp_uniform_renkli.png`<br>`lbp_analiz_paneli.png` | [📂 İncele](Hafta_9/9.2/) |
| **9.3** | **HOG (Histogram of Oriented Gradients) Öznitelik Çıkarımı ve Görselleştirme**<br>• Sıfırdan Dalal & Triggs ($8\times 8$ hücre, 9 yön, $2\times 2$ blok L2-Hys, $59{,}220$ boyut)<br>• Hücre bazlı yönlendirilmiş gradyan (HOG glyph) ve görüntü bindirme görselleştirmesi | `hog_oznitelik_resmi.png`<br>`hog_overlay.png`<br>`hog_analiz_paneli.png` | [📂 İncele](Hafta_9/9.3/) |
| **9.4** | **SIFT (Scale-Invariant Feature Transform) Öznitelik Çıkarımı**<br>• $717$ ölçek/yönelim anahtar noktası, 128-B `float32` tanımlayıcı ve DoG tepkisi<br>• $30^\circ$ dönme + $0.85\times$ ölçek değişmezliği testi (Lowe Ratio 0.75: $431$ eşleşme) | `sift_oznitelik_resmi.png`<br>`sift_donme_olcek_eslesme.png`<br>`sift_analiz_paneli.png` | [📂 İncele](Hafta_9/9.4/) |
| **9.5** | **ORB (Oriented FAST and Rotated BRIEF) Öznitelik Çıkarımı**<br>• $493$ yönelimli FAST noktası ve 256-bit (32 B) ikili rBRIEF tanımlayıcı ($2.37\text{ ms}$, $4\times$ hızlı)<br>• 256-bit ikili tanımlayıcı matrisi ve Hamming mesafesi eşleştirme testi ($258$ eşleşme) | `orb_oznitelik_resmi.png`<br>`orb_donme_olcek_eslesme.png`<br>`orb_analiz_paneli.png` | [📂 İncele](Hafta_9/9.5/) |
| **9.6** | **FAST, BRIEF, ORB, HOG, SIFT, LBP, Color Histogram Karşılaştırma Raporu**<br>• 7 yöntemin avantaj/dezavantaj araştırması, karar matrisi ve kullanım rehberi<br>• Aynı sahne üzerinde 10 tekrarlı medyan hız benchmarkı ve yetenek ısı haritası | `oznitelik_karsilastirma_paneli.png`<br>`oznitelik_karsilastirma_raporu.txt`<br>`README.md` | [📂 İncele](Hafta_9/9.6/) |

---

## 📂 Hafta 10: Şablon Eşleştirme (Template Matching), Fikstür Kontrolü ve Video Parça Sayımı

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **10.1** | **Fikstürde Tek Parça Bulma (6 Farklı `matchTemplate` Yöntemi)**<br>• `fikstur_A.png` üzerinde 6 yöntem, `cv2.minMaxLoc` ve yan yana 6 skor haritası<br>• `TM_CCORR` zayıflığı (%9.9 ayrım) ve eğimli ışıkta (`fikstur_B`) $55.9\text{ px}$ yanılma analizi | `alti_yontem_skor_haritalari.png`<br>`alti_yontem_tespitler.png`<br>`tek_parca_raporu.txt` | [📂 İncele](Hafta_10/10.1/) |
| **10.2** | **Fikstür Doluluk Kontrolü (`TM_CCOEFF_NORMED` + `cv2.dnn.NMSBoxes`)**<br>• Her iki fikstürde 24 cebin doğru/boş/ters-eğik/kusurlu raporu (**24/24 = %100**)<br>• `fikstur_B` üzerinde `0.60` (19 tespit, kusurlu geçti) vs `0.80` (18 tespit, kusurlu elendi) yorumu | `fikstur_kontrol_paneli.png`<br>`fikstur_B_esik_06_vs_08.png`<br>`fikstur_doluluk_raporu.txt` | [📂 İncele](Hafta_10/10.2/) |
| **10.3** | **Kendi Eşleştirme Fonksiyonlarımız (`my_ssd` ve `my_ncc` — Saf NumPy)**<br>• OpenCV `TM_SQDIFF` ve `TM_CCOEFF_NORMED` ile piksel farkı ($\sim 10^{-6}$) ve süre kıyası<br>• `fikstur_B` eğimli ışıkta `my_ssd` ($17\times$ sapma) vs `my_ncc` ($0.93$–$0.96$ sabit) analizi | `my_ssd_vs_my_ncc_paneli.png`<br>`kendi_eslestirme_raporu.txt` | [📂 İncele](Hafta_10/10.3/) |
| **10.4** | **Konveyör Videolarında Parça Sayımı ($x = 480$ Çizgisi)**<br>• `konveyor_kolay.mp4`: **19/19 (%100)**, `konveyor_zor.mp4`: **14/14 (%100, 0 FP)**<br>• Merkez izleyici (centroid tracker) ile tekil sayım ve sayaçlı çıktı videoları | `sayim_konveyor_kolay.mp4`<br>`sayim_konveyor_zor.mp4`<br>`konveyor_sayim_ozet_paneli.png` | [📂 İncele](Hafta_10/10.4/) |
| **10.5** | **Zor Videoda Eşik Taraması ($0.50 \rightarrow 0.90$) ve Şablon Analizi**<br>• Hedef kaçışı ($\ge 0.89$), kare pul FP ($\le 0.70$), somun FP ($\le 0.59$), güvenli aralık `[0.71, 0.88]`<br>• Fikstür şablonuyla videoda `0.80` eşiğinde 0/14 tespit ve sahne-uyumlu şablon açıklaması | `esik_ve_sablon_analiz_paneli.png`<br>`sablonlar_karsilastirma.png`<br>`esik_ve_sablon_raporu.txt` | [📂 İncele](Hafta_10/10.5/) |

---

## 📂 Hafta 11: ROI Öznitelik Vektörleri ve Vektör Yakınlık Ölçütleri

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **11.1** | **ROI Renk Histogramı Öznitelik Vektörü**<br>• 4 farklı ROI için 48-B 1B RGB (sıfırdan NumPy, `cv2.calcHist` farkı `0.00e+00`) ve 128-B 3B HSV vektörleri<br>• Farklı alanlı ROI'ler için $L_1$ ve $L_2$ normalizasyonu ve `.npz` vektör kaydı | `roi_renk_histogram_paneli.png`<br>`roi_secimi.png`<br>`roi_renk_raporu.txt` | [📂 İncele](Hafta_11/11.1/) |
| **11.2** | **ROI LBP Histogramı, HOG ve Diğer Öznitelik Vektörleri**<br>• $64\times 64$ kanonik pencereden Uniform LBP (295-B), HOG (1.764-B), SIFT/ORB havuz (256-B), İstat+Hu (13-B)<br>• Blok-bazlı $L_2$-normalize 2.120 boyutlu birleşik süper öznitelik vektörü | `roi_coklu_oznitelik_paneli.png`<br>`roi_coklu_oznitelik_vektorleri.npz`<br>`roi_oznitelik_vektorleri_raporu.txt` | [📂 İncele](Hafta_11/11.2/) |
| **11.3** | **İki Öznitelik Vektörü Yakınlık ve Benzerlik Ölçütleri**<br>• Saf NumPy ile 6 ölçüt ($L_2$, $L_1$, Kosinüs, $\chi^2$, Kesişim, Bhattacharyya) ve `cv2.compareHist` doğrulaması<br>• 6 ROI üzerinde $6\times 6$ benzerlik/mesafe matrisleri ve tüm modalitelerde **4/4 (%100)** Top-1 eşleştirme | `vektor_yakinlik_matrisleri.png`<br>`yakinlik_olcutleri_raporu.txt` | [📂 İncele](Hafta_11/11.3/) |

---

## 📂 Hafta 12: Caltech-101 Nesne Sınıflandırma (KNN, SVM, RTrees, Ablation ve Hata Analizi)

| Ödev Kodu | Konu | Çıktılar / Rapor | Bağlantı |
| :---: | :--- | :--- | :---: |
| **12.1** | **Caltech-101 Veri Hazırlama ve Katmanlı %70/%30 Ayrım**<br>• 5 sınıf (`airplanes`, `Motorbikes`, `watch`, `bonsai`, `butterfly`), sınıf başı ≤100 resim (`491` toplam)<br>• `SEED=42` ile 344 eğitim / 147 test ve sıfır veri sızıntısı (`Eğitim ∩ Test = ∅`) | `veri_ayrimi.json`<br>`sinif_ornekleri_paneli.png`<br>`egitim_test_dagilimi.png` | [📂 İncele](Hafta_12/12.1/) |
| **12.2** | **128×128 Renk + LBP + HoG Öznitelik Matrisi (`CV_32F` / `CV_32S`)**<br>• Renk (176-B) + Uniform LBP (295-B) + sıfırdan HoG (1.764-B) = `2.235-B` blok-$L_2$ normalize vektör<br>• `X_egitim (344, 2235) float32` ve `y_egitim (344, 1) int32` (`2.40 ms/resim`) | `oznitelikler.npz`<br>`oznitelik_matrisi_paneli.png`<br>`oznitelik_matrisi_raporu.txt` | [📂 İncele](Hafta_12/12.2/) |
| **12.3** | **Sıfırdan KNN (Hafta 11 Ölçütleri) vs `cv2.ml.KNearest` ($k=1,3,5$)**<br>• Öklid $L_2$'de $k=1$ için **%100.00** birebir uyum (`%70.75`); $k=3,5$ eşit-oy analizi<br>• Manhattan ($L_1$) ölçütüyle yüksek boyutta **`%85.71`** doğruluk (+15 puan) | `knn_karsilastirma_paneli.png`<br>`knn_sonuclari.npz`<br>`knn_raporu.txt` | [📂 İncele](Hafta_12/12.3/) |
| **12.4** | **`cv2.ml.SVM` (`trainAuto` Linear & RBF) ve `cv2.ml.RTrees` (XML Kaydet/Yükle)**<br>• `SVM Linear` (`C=2.5`, `%90.48`), `SVM RBF` (`C=12.5, γ=0.03375`, `%89.80`), **`RTrees` (`%93.20`)**<br>• Tüm modeller XML kaydedilip diskten yeniden yüklenerek %100 tahmin özdeşliği doğrulandı | `modeller/*.xml`<br>`svm_rtrees_paneli.png`<br>`svm_rtrees_raporu.txt` | [📂 İncele](Hafta_12/12.4/) |
| **12.5** | **Confusion Matrix'ler, Öznitelik Ablation Tablosu ve 8 Hatalı Örnek Analizi**<br>• `RTrees` ile 3 sınıfta **%100** (30/30); Ablation: Renk `%65.99`, LBP `%80.27`, **HoG `%94.56`**, Hepsi `%93.20`<br>• Yanlış sınıflandırılan 8 test görüntüsünün görsel sergilenmesi ve hata nedenleri | `tum_modeller_confusion_matrisleri.png`<br>`oznitelik_ablation_paneli.png`<br>`hatali_ornekler_analizi.png` | [📂 İncele](Hafta_12/12.5/) |

---

## 🛠️ Genel Gereksinimler ve Çalıştırma
```bash
pip install opencv-python numpy matplotlib
```
Herhangi bir ödevi çalıştırmak için ilgili klasöre gidip `main.py` dosyasını çalıştırmanız yeterlidir:
```bash
cd Hafta_12/12.1 && python3 main.py
cd Hafta_12/12.2 && python3 main.py
cd Hafta_12/12.3 && python3 main.py
cd Hafta_12/12.4 && python3 main.py
cd Hafta_12/12.5 && python3 main.py
```
*(Tüm betikler resim parametresi verilmediğinde sentetik renkli bir görsel üretip otomatik olarak testleri tamamlar).*
