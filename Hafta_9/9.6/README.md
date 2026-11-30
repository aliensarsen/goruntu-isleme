# Ödev 9.6: FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram Karşılaştırmalı Araştırma Raporu

Bu rapor, klasik bilgisayarlı görüde en yaygın kullanılan 7 öznitelik çıkarıcı ve tanımlayıcının (**FAST, BRIEF, ORB, HOG, SIFT, LBP, Color Histogram**) çalışma ilkelerini, matematiksel niteliklerini, **avantaj ve dezavantajlarını** ve aynı görüntü ($384 \times 288\text{ px}$) üzerindeki deneysel performans ölçümlerini karşılaştırmalı olarak sunmaktadır.

---

## 1. Genel Karşılaştırma Matrisi

| Yöntem | Kategori / Rol | Çıktı / Boyut | Ölçülen Süre (ms) | Ölçek Değişmezliği | Dönme Değişmezliği | Işık Değişimi Dayanımı | Eşleştirme Metriği | Lisans / Patent |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **FAST** | Yalnızca Köşe Dedektörü | $(x, y)$ koordinatları (Tanımlayıcı yok) | **$0.27\text{ ms}$** | ❌ Yok | ❌ Yok | Düşük | — | Açık / Ücretsiz |
| **BRIEF** | Yalnızca İkili Tanımlayıcı | 128–512 bit (genelde **256 bit = 32 B**) | **$1.85\text{ ms}$** | ❌ Yok | ❌ Yok | Orta (monotonik) | **Hamming (XOR)** | Açık / Ücretsiz |
| **ORB** | Dedektör + İkili Tanımlayıcı | **256 bit (32 B/nokta)** | **$2.28\text{ ms}$** | ✅ Orta (Piramit) | ✅ Yüksek (Centroid) | Orta–Yüksek | **Hamming (XOR)** | Açık / Ücretsiz (BSD) |
| **HOG** | Yoğun Şekil / Kenar Tanımlayıcısı | Pencere başına büyük `float32` vektör ($59{,}220$) | **$3.39\text{ ms}$** | ❌ Tek ölçek (Piramit gerekir) | ❌ Yok | ✅ Yüksek (Blok L2-Hys) | L2 / SVM / Kosinüs | Açık / Ücretsiz |
| **SIFT** | Dedektör + Float Tanımlayıcı | **128-B `float32` ($512\text{ B/nokta}$)** | **$9.78\text{ ms}$** | ✅ Çok Yüksek (DoG) | ✅ Çok Yüksek (36-sele) | ✅ Yüksek (L2 norm) | **Öklid (L2)** | Patent süresi doldu (2020) |
| **LBP** | Yerel Doku (Texture) Tanımlayıcısı | 256 veya **59 sele** (Uniform) histogram | **$0.68\text{ ms}$** | ❌ Tek yarıçap (Çoklu-$R$ gerekir) | ⚠️ Kısmi (`ri` varyantı ile var) | ✅ Çok Yüksek (Monotonik) | Ki-Kare ($\chi^2$) / Kesişim | Açık / Ücretsiz |
| **Color Hist.** | Global Renk Dağılımı | $8^3 = 512$ (RGB) veya $16\times 8\times 8$ (HSV) | **$0.38\text{ ms}$** | ✅ Çok Yüksek | ✅ Tam | ❌ Düşük (RGB) / Orta (HSV) | Bhattacharyya / $\chi^2$ / Kor. | Açık / Ücretsiz |

---

## 2. Yöntem Bazında Detaylı Avantaj ve Dezavantaj Analizi

### 2.1. FAST (Features from Accelerated Segment Test)
Merkez pikselin çevresindeki 16 piksellik Bresenham çemberinde ardışık $N$ (genellikle $N=9$ veya $12$) pikselin merkezden belirli bir eşik kadar parlak ya da karanlık olup olmadığını karar ağacıyla test eden yüksek hızlı köşe dedektörüdür.
* **Avantajları:**
  - **Olağanüstü yüksek hız** ($0.27\text{ ms}$); gerçek zamanlı gömülü sistemler, mobil cihazlar ve SLAM (PTAM, ORB-SLAM) için idealdir.
  - Makine öğrenmesiyle eğitilmiş karar ağacı sayesinde çok az piksel karşılaştırmasıyla köşe olmayan noktaları anında eler.
* **Dezavantajları:**
  - **Yalnızca dedektördür**; tanımlayıcı (descriptor) üretmez, tek başına eşleştirme yapamaz (BRIEF veya rBRIEF ile birleştirilmelidir).
  - **Ölçek ve dönme değişmezliği yoktur**; yüksek gürültüde sahte köşe üretmeye yatkındır.
  - Birbirine bitişik çok sayıda köşe tepkisi verebilir (NMS — Non-Maximum Suppression gerektirir).

---

### 2.2. BRIEF (Binary Robust Independent Elementary Features)
Gaussian ile yumuşatılmış bir görüntü yaması içinde önceden belirlenmiş $n$ (örn. $256$) piksel çiftinin parlaklığını karşılaştırıp doğrudan ikili (`0`/`1`) bit dizisi oluşturan tanımlayıcıdır.
* **Avantajları:**
  - **Çok düşük bellek kullanımı** ($32\text{ bayt/nokta}$, SIFT'ten $16\times$ daha küçük).
  - Eşleştirme işlemi `float` çarpımı yerine işlemci düzeyinde tek komutluk **`XOR + POPCNT` (Hamming mesafesi)** ile ışık hızında yapılır.
  - Hesaplanması son derece basittir ($1.85\text{ ms}$).
* **Dezavantajları:**
  - **Dönmeye (rotation) son derece duyarlıdır:** Görüntü $\sim 15^\circ$'den fazla döndüğünde eşleştirme başarımı hızla sıfıra yaklaşır.
  - **Ölçek değişmezliği yoktur** ve kendi anahtar nokta dedektörünü içermez (FAST/CenSurE gibi bir dedektöre ihtiyaç duyar).

---

### 2.3. ORB (Oriented FAST and Rotated BRIEF)
FAST dedektörüne çok ölçekli piramit + Harris köşe sıralaması + Yoğunluk Ağırlık Merkezi (Intensity Centroid) yönelimi ekleyip, BRIEF tanımlayıcısını anahtar noktanın açısına göre döndüren (rBRIEF) bütünleşik algoritmadır.
* **Avantajları:**
  - **SIFT'ten $\sim 4\times$ daha hızlı** ($2.28\text{ ms}$ vs $9.78\text{ ms}$) ve **$16\times$ daha az bellek** tüketir.
  - **Dönme değişmezdir** ve görüntü piramidi sayesinde makul ölçek değişimlerine dayanıklıdır.
  - Başından beri tamamen ücretsiz ve açık kaynaklıdır (ORB-SLAM2/3 ve AR uygulamalarının endüstri standardıdır).
* **Dezavantajları:**
  - Aşırı ölçek farkları ($>2\times$), güçlü perspektif (afin) bozulmaları ve bulanıklık altında **SIFT kadar kararlı değildir**.
  - Köşe tabanlı olduğu için dokusuz veya yumuşak geçişli bölgelerde anahtar nokta dağılımı kümelenebilir.

---

### 2.4. HOG (Histogram of Oriented Gradients)
Görüntüyü $8 \times 8$ hücrelere bölüp her hücrede gradyan yönelim histogramları oluşturan ve $2 \times 2$ hücrelik bloklarda L2-Hys normalizasyonu uygulayan yoğun şekil/kontur tanımlayıcısıdır.
* **Avantajları:**
  - Nesnelerin **dış silüetini ve geometrik şeklini** yakalamada son derece başarılıdır (yaya, araç, trafik işareti tespiti).
  - Blok normalizasyonu (L2-Hys) sayesinde **yerel aydınlatma ve gölge değişimlerine karşı çok dayanıklıdır**.
  - Küçük yerel geometrik ötelemelere (hücre boyutu içinde) toleranslıdır.
* **Dezavantajları:**
  - **Dönme ve ölçek değişmez değildir:** Farklı boyutlardaki nesneleri bulmak için çok ölçekli kayan pencere (image pyramid + sliding window) gerekir, bu da maliyeti artırır.
  - Öznitelik vektörü çok yüksek boyutludur ($59{,}220$ boyut); oklüzyona (kısmi kapanmaya) karşı yerel anahtar nokta yöntemlerinden daha hassastır.

---

### 2.5. SIFT (Scale-Invariant Feature Transform)
DoG (Difference of Gaussians) ölçek uzayında 3B ekstremum noktaları tespit eden, baskın gradyan yönelimi atayan ve $4 \times 4 \times 8 = 128$ boyutlu `float32` tanımlayıcı üreten altın standart yerel öznitelik algoritmasıdır.
* **Avantajları:**
  - **Ölçek, dönme, 3B bakış açısı (kısmi afin) ve aydınlatma değişimlerine karşı en yüksek kararlılık ve doğruluk.**
  - Yüksek ayırt ediciliği sayesinde panorama birleştirme, fotogrametri (SfM) ve 3B rekonstrüksiyonda üstün eşleşme oranı sağlar ($431$ kararlı eşleşme).
  - Kısmi oklüzyon altında bile görünür kalan anahtar noktalarla nesneyi tanıyabilir.
* **Dezavantajları:**
  - **Hesaplama maliyeti yüksektir** ($9.78\text{ ms}$, ORB'dan $4\times$ yavaş); gerçek zamanlı düşük güçlü gömülü sistemlerde darboğaz oluşturabilir.
  - Bellek maliyeti yüksektir ($512\text{ bayt/nokta}$) ve eşleştirme için L2 (Öklid) mesafesi / KD-Tree (FLANN) gerektirir.
  - Renk bilgisini kullanmaz (gri seviye çalışır); tarihsel olarak 2020'ye kadar patent kısıtı altındaydı.

---

### 2.6. LBP (Local Binary Patterns)
Her pikseli dairesel komşularıyla eşikleyerek ikili doku kodu üreten ve bu kodların yerel/global histogramını çıkaran mikro-doku tanımlayıcısıdır.
* **Avantajları:**
  - **Çok yüksek hesaplama hızı** ($0.68\text{ ms}$) ve basit bit kaydırma (bitwise) yapısı.
  - **Monotonik gri seviye ışık değişimlerine karşı matematiksel olarak değişmezdir** (görüntü aydınlatması tekdüze artıp azalsa da komşuluk sıralaması değişmez).
  - Mikro-doku (kumaş, yüzey kusuru, biyomedikal doku) ve klasik yüz tanıma (LBPH) görevlerinde çok etkilidir.
* **Dezavantajları:**
  - **Gürültüye karşı hassastır:** Düz alanlarda $1$–$2$ birimlik sensör gürültüsü merkez piksel kıyaslamasını tersine çevirerek LBP kodunu tamamen bozabilir.
  - Temel hali **ölçek ve dönme değişmez değildir**; büyük ölçekli küresel şekil yapısını tek başına yakalayamaz.

---

### 2.7. Color Histogram (Renk Histogramı)
Görüntüdeki piksellerin RGB, HSV veya CIE L\*a\*b\* kanallarındaki renk dağılımını sayan global özniteliktir.
* **Avantajları:**
  - **Uygulanması en basit ve en hızlı yöntemlerden biridir** ($0.38\text{ ms}$).
  - **Dönme, ölçekleme, öteleme ve kısmi şekil deformasyonlarına karşı tamamen değişmezdir.**
  - İçerik tabanlı görüntü arama (CBIR), kaba sahne sınıflandırma ve nesne takibinde (CamShift / MeanShift) etkili bir ön filtre sunar.
* **Dezavantajları:**
  - **Tüm uzamsal (konumsal) bilgiyi tamamen kaybeder:** Aynı renk oranlarına sahip tamamen farklı iki sahne (örneğin bir dama tahtası ile yarısı siyah yarısı beyaz bir kare) birebir aynı histogramı verir.
  - **Aydınlatma rengi ve pozlama değişimlerine çok hassastır** (özellikle RGB uzayında; HSV veya CIE Lab bu etkiyi kısmen azaltır).

---

## 3. Hangi Problemde Hangi Öznitelik Tercih Edilmelidir?

| Uygulama Senaryosu | Önerilen Yöntem | Gerekçe |
| :--- | :--- | :--- |
| **Gerçek Zamanlı Mobil SLAM / AR / Drone** | **ORB** (veya **FAST + BRIEF**) | Milisaniye altı/düşük gecikme, Hamming hızı, düşük bellek |
| **Yüksek Doğruluklu Panorama / 3B Fotogrametri** | **SIFT** | Üstün ölçek, dönme ve bakış açısı kararlılığı |
| **Yaya, Araç ve Dikkat Çekici Şekil Tespiti** | **HOG (+ SVM)** | Kontur ve silüet geometrisini en net yakalayan yoğun tanımlayıcı |
| **Yüz Tanıma, Doku ve Yüzey Kusur Analizi** | **Uniform LBP** | Hızlı mikro-doku kodlaması ve monotonik ışık değişmezliği |
| **Hızlı Görüntü Arama / Renk Tabanlı Takip** | **HSV / Lab Color Histogram** | Şekil ve dönmeden bağımsız, anlık global renk imzası |

---

## 4. Çıktılar

* `cikti/oznitelik_karsilastirma_paneli.png`: 7 yöntemin çalışma süresi (ms) ve 6 kriterli kuramsal yetenek matrisi paneli.
* `cikti/oznitelik_karsilastirma_raporu.txt`: Benchmark süre ve öznitelik boyutu metin raporu.
