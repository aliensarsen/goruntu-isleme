# Ödev 12.5: Model Değerlendirme, Karışıklık Matrisleri, Ablation Tablosu ve Hata Analizi

## 🎯 Görev Tanımı
> *Test kümesinde her model için doğruluk oranını ve karışıklık matrisini (confusion matrix) hesaplayınız. En iyi modeli yalnız renk, yalnız LBP, yalnız HoG ve hepsi birlikte olacak şekilde yeniden eğitip sonuçları bir tabloda veriniz. Yanlış sınıflandırılan en az 5 resmi gösterip hatanın olası nedenini yazınız.*

---

## 📊 1. Tüm Modellerin Test Kümesi Performansı ($n = 147$)

| Model | Test Doğruluğu | Macro-Precision | Macro-Recall | Macro-F1 | Hata Sayısı |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Kendi KNN ($L_2, k=1$) | `%70.75` | `%71.15` | `%70.44` | `%70.12` | `43 / 147` |
| Kendi KNN ($L_2, k=3$) | `%65.31` | `%65.86` | `%65.04` | `%64.21` | `51 / 147` |
| Kendi KNN ($L_2, k=5$) | `%70.75` | `%72.42` | `%70.37` | `%69.89` | `43 / 147` |
| `cv2.ml.KNearest` ($k=1$) | `%70.75` | `%71.15` | `%70.44` | `%70.12` | `43 / 147` |
| `cv2.ml.KNearest` ($k=3$) | `%63.27` | `%64.60` | `%62.89` | `%61.49` | `54 / 147` |
| `cv2.ml.KNearest` ($k=5$) | `%70.07` | `%71.89` | `%69.56` | `%68.63` | `44 / 147` |
| `cv2.ml.SVM` (Linear, `trainAuto`) | `%90.48` | `%90.35` | `%90.15` | `%90.12` | `14 / 147` |
| `cv2.ml.SVM` (RBF, `trainAuto`) | `%89.80` | `%89.70` | `%89.56` | `%89.59` | `15 / 147` |
| **`cv2.ml.RTrees` (En İyi Model)** | **`%93.20`** | **`%93.77`** | **`%93.19`** | **`%92.93`** | **`10 / 147`** |

> En iyi model (`cv2.ml.RTrees`), **`airplanes` (30/30)**, **`Motorbikes` (30/30)** ve **`bonsai` (30/30)** sınıflarının tamamında **%100 test doğruluğu** elde etmiştir!

![Tüm Modeller ve Karışıklık Matrisleri](cikti/tum_modeller_confusion_matrisleri.png)

---

## 🔬 2. Öznitelik Grubu Ablation Tablosu (En İyi Model: `cv2.ml.RTrees`)

| Öznitelik Grubu | Boyut | Test Doğruluğu | Macro-F1 | Yorum |
| :--- | :---: | :---: | :---: | :--- |
| **Yalnız Renk** (RGB + HSV) | `176` | `%65.99` | `%65.50` | Saat, motosiklet ve kelebekler çok farklı renklerde olduğundan tek başına yetersiz. |
| **Yalnız Uniform LBP** | `295` | `%80.27` | `%79.80` | Mikro-doku bilgisi doğruluğu +%14.3 artırıyor. |
| **Yalnız HoG** (16×16 hücre) | `1.764` | **`%94.56`** | **`%94.44`** | Nesne silüet/kontur geometrisi Caltech-101 sınıflarında en güçlü ayırt edici! |
| **Hepsi Birlikte** (Renk+LBP+HoG) | `2.235` | `%93.20` | `%92.93` | Renk gürültüsü ağaç bölünmelerinde küçük sinyal-gürültü seyrelmesine yol açıyor (~%1.36 fark). |

![Öznitelik Ablation Analizi](cikti/oznitelik_ablation_paneli.png)

---

## 🔍 3. Yanlış Sınıflandırılan Örnekler ve Olası Hata Nedenleri (8 Örnek)

![Yanlış Sınıflandırılan 8 Test Örneği](cikti/hatali_ornekler_analizi.png)

| # | Dosya | Gerçek $\rightarrow$ Tahmin | Olası Hata Nedeni |
| :---: | :--- | :---: | :--- |
| **1** | `butterfly/image_0002.jpg` | `butterfly` $\rightarrow$ `bonsai` | Eğik çerçeveli siyah kenarlı fotoğraf ve yoğun yeşil yaprak/çiçek zemini `bonsai` doku-renk profiliyle örtüşüyor. |
| **2** | `watch/image_0031.jpg` | `watch` $\rightarrow$ `Motorbikes` | Yatay kordon ve iri metalik yuvarlak kadran, $128\times 128$ HoG haritasında motosiklet tekeri/gövdesine benziyor. |
| **3** | `watch/image_0109.jpg` | `watch` $\rightarrow$ `bonsai` | Saatin deniz kabuğu ve denizyıldızı üzerinde çekilmiş karmaşık organik arka planı `bonsai` dokusunu taklit ediyor. |
| **4** | `butterfly/image_0056.jpg` | `butterfly` $\rightarrow$ `bonsai` | Koyu/yosunlu orman arka planı ve eğik siyah köşeler nedeniyle kelebek konturu `bonsai` dal/yaprak dokusuna karışıyor. |
| **5** | `watch/image_0111.jpg` | `watch` $\rightarrow$ `airplanes` | Yatay şerit kordon + üstte dikey siyah etiket (uçak kuyruğu gibi) ve düşük doygunluklu gri zemin `airplanes` HoG şablonuna benziyor. |
| **6** | `watch/image_0198.jpg` | `watch` $\rightarrow$ `butterfly` | Aşırı parlak/düşük kontrastlı beyaz zemin ve eğik taşlı bilezik konturu saat kadranı daireselliğini gizliyor. |
| **7** | `watch/image_0222.jpg` | `watch` $\rightarrow$ `Motorbikes` | İki yana uzanan metal bilezik + koyu dairesel kadran, yandan çekilmiş motosiklet teker/şasi gradyanıyla örtüşüyor. |
| **8** | `watch/image_0215.jpg` | `watch` $\rightarrow$ `butterfly` | Koyu kordonun iki yana açılan simetrik eğrisi ve ortadaki yuvarlak koyu kadran kanat/gövde simetrisi oluşturuyor. |

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Çıktılar:** `cikti/tum_modeller_confusion_matrisleri.png`, `cikti/oznitelik_ablation_paneli.png`, `cikti/hatali_ornekler_analizi.png`, `cikti/kapsamli_degerlendirme_raporu.txt`.
