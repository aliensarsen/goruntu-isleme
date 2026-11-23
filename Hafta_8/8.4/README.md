# Ödev 8.4: Sıfırdan SGBM (Semi-Global Block Matching) ve Düzgünlük (Smoothness) Parametresi Analizi

Bu çalışmada, Heiko Hirschmüller tarafından geliştirilen ve bilgisayarlı görü dünyasında bir devrim kabul edilen **Yarı-Küresel Blok Eşleştirme (Semi-Global Matching - SGBM / SGBC)** algoritması hiçbir hazır kütüphane fonksiyonu kullanılmadan sıfırdan gerçeklenmiş, **Smoothness (Düzgünlük / Yumuşak Geçiş)** parametrelerinin matematiksel işlevi deneysel olarak kanıtlanmıştır.

---

## 1. Yarı-Küresel Blok Eşleştirme (SGBM) Teorisi

2 Boyutlu Markov Rastgele Alanları (MRF) üzerinde global enerji minimizasyonu NP-hard (çözülemez) bir problemdir. Hirschmüller'in SGBM yaklaşımı, 2B optimizasyonu bağımsız **1 Boyutlu dinamik programlama yolları ($r$)** boyunca çözüp sonuçları toplayarak 2B global etkiye çok yakın mükemmel bir sonuç elde eder.

```mermaid
flowchart TD
    A["Girdi: Piksel Maliyeti C(p, d)"] --> B1["Sol -> Sağ Yolu: L_r1"]
    A --> B2["Sağ -> Sol Yolu: L_r2"]
    A --> B3["Yukarı -> Aşağı Yolu: L_r3"]
    A --> B4["Aşağı -> Yukarı Yolu: L_r4"]
    B1 & B2 & B3 & B4 --> C["Toplam Maliyet: S(p, d) = sum L_r(p, d)"]
    C --> D["WTA Seçimi: D(p) = argmin S(p, d)"]
    D --> E["Pürüzsüz & Keskin Disparite Haritası"]
```

### 1.1. 1 Boyutlu Yol Boyunca Maliyet Toplama Rekürsiyonu
Bir $r$ yönü boyunca $p$ pikselindeki ve $d$ disparitesindeki toplanmış maliyet $L_r(p, d)$:

$$L_r(p, d) = C(p, d) + \min \begin{cases} 
L_r(p-r, d) & (\text{Fark Yok: } \Delta d = 0) \\ 
L_r(p-r, d-1) + P_1 & (\text{Küçük Değişim: } |\Delta d| = 1) \\ 
L_r(p-r, d+1) + P_1 & (\text{Küçük Değişim: } |\Delta d| = 1) \\ 
\min_k L_r(p-r, k) + P_2 & (\text{Büyük Sıçrama: } |\Delta d| > 1) 
\end{cases} - \min_k L_r(p-r, k)$$

---

## 2. Smoothness (Yumuşak Geçiş) Parametresi Ne İşe Yarar?

Klasik blok eşleştirmede (WTA), dokusuz yüzeylerde (düz beyaz duvar, masa tablası) pikseller benzer renk taşıdığından algoritma rastgele yanlış eşleşmeler yapar ve yoğun **tuz-biber gürültüsü** oluşur. 

Oysa gerçek fiziksel dünyada nesneler uzayda süreklidir (yan yana iki piksel neredeyse her zaman benzer derinliğe sahiptir). **Smoothness parametreleri ($P_1$ ve $P_2$), bu uzamsal tutarlılığı zorunlu kılar:**

### 2.1. $P_1$ Parametresi (Küçük Eğim Cezası)
* Komşu iki piksel arasındaki disparite farkı tam 1 piksel olduğunda ($|d_p - d_{p-1}| = 1$) uygulanır.
* **Görevi:** Eğimli (slanted) ve kavisli yüzeylerde (örneğin küre, silindir veya insan yüzü) derinliğin yumuşak bir rampa şeklinde değişmesini sağlar.
* Eğer $P_1$ çok büyük seçilirse kavisli yüzeyler basamaklanır (staircasing).

### 2.2. $P_2$ Parametresi (Büyük Sıçrama Cezası - $P_2 > P_1$)
* Komşu iki piksel arasındaki disparite farkı 1 pikselden fazla olduğunda ($|d_p - d_{p-1}| > 1$) uygulanır.
* **Görevi:** Nesnelerin sınırlarında (arka plana geçişteki derinlik süreksizlikleri / depth discontinuities) ani sıçramaları kontrol eder. Yersiz derinlik sıçramalarını sertçe cezalandırır.
* Eğer $P_2$ çok küçük seçilirse arka plan pürüzsüzleşemez, gürültü devam eder.

---

## 3. Deneysel Parametre Karşılaştırması

| Parametre Rejimi | $P_1$ | $P_2$ | Gözlemlenen Sonuç ve Kalite |
| :--- | :---: | :---: | :--- |
| **A) Düzgünlük Yok** | $0$ | $0$ | Şiddetli tuz-biber gürültüsü, masa ve duvarda anlamsız siyah/kırmızı delikler. |
| **B) Optimal SGBM** | $10$ | $80$ | **Kusursuz denge:** Masa ve duvar pürüzsüz, lamba ve heykelcik sınırları jilet gibi keskin. |
| **C) Aşırı Düzgünlük** | $50$ | $400$ | Model gerçek nesne sınırlarını da cezalandırır; ön plan nesneleri arka plana akar, detaylar kaybolur. |

---

## 4. Çıktılar

* `cikti/sgbm_p0_renkli.png`: Düzgünlük cezası kapalı ($P_1=0, P_2=0$) gürültülü harita.
* `cikti/sgbm_optimal_renkli.png`: Optimal ($P_1=10, P_2=80$) pürüzsüz harita.
* `cikti/sgbm_asiri_duzgun_renkli.png`: Aşırı düzgünleştirilmiş ($P_1=50, P_2=400$) harita.
* `cikti/sgbm_duzgunluk_karsilastirma.png`: 3 rejimin 4'lü karşılaştırma paneli.
* `cikti/sgbm_analiz_raporu.txt`: Kuramsal yanıtlar ve süre raporu.
