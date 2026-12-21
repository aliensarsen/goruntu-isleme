# Ödev 12.3: Sıfırdan KNN Sınıflandırıcısı vs `cv2.ml.KNearest` ($k = 1, 3, 5$)

## 🎯 Görev Tanımı
> *Geçen hafta yazdığınız yakınlık ölçütünü kullanarak en yakın komşu sınıflandırıcısını kendiniz gerçekleyiniz. Sonucunu aynı veri üzerinde `cv::ml::KNearest` ile karşılaştırınız ($k = 1, 3, 5$).*

---

## 📊 Karşılaştırma Sonuçları (Caltech-101 Test Kümesi, $n = 147$)

| $k$ | Kendi KNN (Öklid $L_2$) | `cv2.ml.KNearest` ($L_2$) | Birebir Tahmin Uyumu | Kendi KNN (Manhattan $L_1$) | Kendi KNN (Kosinüs) | Süre (Kendi / OpenCV) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`k = 1`** | `%70.75` | `%70.75` | **`%100.00`** | **`%85.71`** | `%70.75` | `49.4 ms / 6.6 ms` |
| **`k = 3`** | `%65.31` | `%63.27` | `%91.84` | **`%83.67`** | `%65.31` | `49.6 ms / 5.2 ms` |
| **`k = 5`** | `%70.75` | `%70.07` | `%95.92` | **`%80.27`** | `%70.75` | `48.6 ms / 5.4 ms` |

### 💡 Önemli Gözlemler
1. **$k = 1$'de %100 Birebir Uyum:** Sıfırdan gerçeklenen Öklid-KNN ile OpenCV `cv2.ml.KNearest` tam olarak aynı 147 tahmini üretmiştir. $k = 3, 5$'te oluşan ufak farklar, 5 sınıflı oylamada `1-1-1` gibi eşitlik (tie) durumlarında kendi fonksiyonumuzun *en yakın komşu mesafesine göre* eşitliği bozmasından kaynaklanmakta ve bu sayede kendi KNN'imiz `%2.0` daha yüksek doğruluk elde etmektedir.
2. **Öklid ($L_2$) = Kosinüs Özdeşliği:** Her satırın normu sabit ($\sqrt{3}$) olduğu için $\|\mathbf{u}-\mathbf{v}\|_2^2 = 2(3 - \mathbf{u}\cdot\mathbf{v})$ gereği Öklid ile Kosinüs sıralaması birebir özdeştir.
3. **Manhattan ($L_1$) Sıçraması (+15 puan):** $2{,}235$ boyutlu yüksek boyutlu öznitelik uzayında $L_1$ mesafesi aykırı bileşenlere karşı $L_2$'den daha dirençli olduğundan `k = 1`'de **`%85.71`** doğruluğa ulaşmıştır.

![KNN Karşılaştırma Paneli](cikti/knn_karsilastirma_paneli.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Çıktılar:** `cikti/knn_sonuclari.npz`, `cikti/knn_karsilastirma_paneli.png`, `cikti/knn_raporu.txt`.
