# Ödev 11.2: ROI LBP Histogramı, HOG ve Diğer Özniteliklerin Vektörleştirilmesi

## 🎯 Görev Tanımı
> *Resmin belli bir bölgesinde (ROI - Region of Interest) elde edilen LBP histogramını, HoG ve diğer öznitelikleri birer öznitelik vektörü haline getiriniz.*

---

## ⚙️ Vektörleştirme Mimarisi
Farklı boyutlardaki ROI bölgelerinin sınıflandırıcılar ve mesafe ölçütleri için **sabit boyutlu** öznitelik vektörleri üretmesi amacıyla her ROI kanonik $64 \times 64\text{ px}$ pencereye ölçeklenmiş ve 6 ayrı öznitelik vektörü çıkarılmıştır:

| Öznitelik Vektörü | Yöntem Özeti | Vektör Boyutu | Normalizasyon |
| :--- | :--- | :---: | :---: |
| **Uniform LBP** | $P=8, R=1$, Global 59-sele + $2 \times 2$ uzamsal ızgara ($4 \times 59$) | **295** | $L_2$ |
| **HOG** | Sıfırdan Dalal & Triggs ($8\times 8$ hücre, 9 yön, $2\times 2$ blok $\rightarrow 7\times 7\times 36$) | **1.764** | L2-Hys + $L_2$ |
| **SIFT Havuzlama** | ROI içi SIFT tanımlayıcılarının Ortalama (128) + Std (128) birleşimi | **256** | $L_2$ |
| **ORB Bit-Yoğunluğu** | 256-bit rBRIEF ikili tanımlayıcılarının bit-bazlı ortalaması | **256** | $L_2$ |
| **İstatistik + Hu** | Ortalama, std, çarpıklık, basıklık, Shannon entropisi, Canny kenar %, 7 log-Hu | **13** | $L_2$ |
| **Birleşik Süper Vektör** | Ayrı ayrı $L_2$-normalize `[RGB(48) \| LBP(295) \| HOG(1764) \| İstat+Hu(13)]` | **2.120** | Blok $L_2$ + Global $L_2$ |

---

## 📊 Deneysel Sonuçlar

| ROI Bölgesi | LBP Süre (ms) | HOG Süre (ms) | SIFT Nokta | ORB Nokta | Shannon Entropi (bit) | Kenar Oranı | $\|\mathbf{v}_{\text{birleşik}}\|_2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **ROI-1: Turuncu Lamba** | `0.42` | `0.66` | `77` | `156` | `6.98` | `%18.3` | `1.0000` |
| **ROI-2: Beyaz Büst** | `0.15` | `0.60` | `76` | `192` | `7.55` | `%19.2` | `1.0000` |
| **ROI-3: Mavi Klasörler** | `0.11` | `0.60` | `32` | `103` | `5.55` | `%12.2` | `1.0000` |
| **ROI-4: Arka Poster** | `0.12` | `0.55` | `71` | `123` | `5.56` | `%10.3` | `1.0000` |

![ROI Çoklu Öznitelik Vektörleri Paneli](cikti/roi_coklu_oznitelik_paneli.png)

### 💡 Önemli Gözlemler
- **LBP** yerel mikro-dokuyu `< 0.5 ms` sürede çıkarır ve monotonik parlaklık değişimlerine dayanıklıdır.
- **HOG** geometrik kontur yönelimlerini yakalar (ör. Mavi Klasörlerde düşey kenarlar, Turuncu Lambada eğik koni kenarları baskındır).
- **SIFT / ORB** gibi değişken sayıda anahtar nokta üreten yöntemler, ortalama/standart sapma veya bit-yoğunluğu havuzlamasıyla sabit uzunluklu vektöre indirgenmiştir.
- **Blok-bazlı $L_2$ normalizasyonu**, 1.764 boyutlu HOG vektörünün 48 boyutlu renk veya 13 boyutlu şekil vektörünü baskılamasını engeller.

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Üretilen Çıktılar:** `cikti/roi_coklu_oznitelik_paneli.png`, `cikti/roi_coklu_oznitelik_vektorleri.npz`, `cikti/roi_oznitelik_vektorleri_raporu.txt`.
