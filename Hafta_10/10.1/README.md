# Ödev 10.1: Fikstürde Tek Parça Bulma (6 Farklı `cv2.matchTemplate` Yöntemi)

Bu çalışmada `fikstur_A.png` ($750 \times 530$) görüntüsü üzerinde `sablon_parca.png` ($68 \times 68$) şablonu OpenCV'nin **6 farklı şablon eşleştirme yöntemiyle** aranmış, `cv2.minMaxLoc` ile en iyi eşleşme noktası işaretlenmiş ve 6 skor haritası yan yana karşılaştırılmıştır.

---

## 1. Deneysel Sonuçlar Tablosu

| Yöntem | En İyi Nokta Kuralı | `fikstur_A` Bulunan Merkez | `fikstur_A` Sonucu | Arka Plan / Parça Ayrımı | `fikstur_B` (Eğimli Işık) Testi |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`TM_SQDIFF`** | `minLoc` | $(100, 320)$ | ✅ Doğru | %44.2 | ✅ Doğru |
| **`TM_SQDIFF_NORMED`** | `minLoc` | $(100, 320)$ | ✅ Doğru | %34.0 | ✅ Doğru |
| **`TM_CCORR`** | `maxLoc` | $(430, 210)$ | ⚠️ Çok zayıf ayrım | **%9.9** | ❌ **YANILDI ($55.9\text{ px}$ sapma)** |
| **`TM_CCORR_NORMED`** | `maxLoc` | $(100, 320)$ | ✅ Doğru (dar aralık) | %44.2 | ✅ Doğru |
| **`TM_CCOEFF`** | `maxLoc` | $(210, 210)$ | ✅ Doğru | **%78.6** | ✅ Doğru |
| **`TM_CCOEFF_NORMED`** | `maxLoc` | $(100, 430)$ | ✅ Doğru (En iyi) | **%78.3** | ✅ Doğru |

---

## 2. Hangi Yöntemler Doğru, Hangileri Yanıltıcı ve Neden?

1. **`TM_SQDIFF` ve `TM_SQDIFF_NORMED` (Kareler Farkı):**  
   Piksel farklarının karesini topladığı için en iyi eşleşme **en küçük değer (`minLoc`)** noktasındadır. Temiz ve homojen ışıklı `fikstur_A.png` üzerinde doğru parçayı kesin biçimde bulur. Ancak `maxLoc` yerine `minLoc` kullanılması gerektiği unutulursa tamamen yanlış (en karanlık boş cebe) gider; ayrıca parlaklık kaymasına duyarlıdır.
2. **`TM_CCORR` (Ham Çapraz Korelasyon — En Zayıf / Yanıltıcı):**  
   Ortalama çıkarmadan ve normalizasyon yapmadan doğrudan $\sum T(x',y') \cdot I(x+x', y+y')$ hesabı yapar. Bu yüzden yüksek parlaklığa sahip herhangi bir metal arka plan bölgesi, gerçek parçaya neredeyse eşit skor üretir (`fikstur_A`'da ayrım yalnızca **%9.9**). Eğimli ışıklı `fikstur_B`'de ise parlak arka plan bölgesine çekilerek **$55.9\text{ px}$ sapmayla tamamen yanılır**.
3. **`TM_CCORR_NORMED`:**  
   Enerji normalizasyonu sayesinde `fikstur_A`'da doğru konumu bulsa da ortalama çıkarılmadığı için DC parlaklık bileşeni skoru baskılar; boş arka plan bile $0.94$ skor alır ve eşikleme aralığı aşırı daralır.
4. **`TM_CCOEFF` ve `TM_CCOEFF_NORMED` (En Güvenilir):**  
   Hem şablondan hem de görüntü penceresinden yerel ortalama çıkarılır (**sıfır-ortalamalı**). `TM_CCOEFF_NORMED` ek olarak standart sapmaya böldüğünden parlaklık (bias) ve kontrast (gain) değişimlerinden bağımsızdır; gerçek parçalar $\approx +0.999$, arka plan $\approx 0.00$ skoruyla **%78.3** ayrım kontrastı verir.

---

## 3. Çıktılar

* `cikti/alti_yontem_skor_haritalari.png`: 6 yöntemin renk ölçekli skor haritaları yan yana.
* `cikti/alti_yontem_tespitler.png`: `cv2.minMaxLoc` ile bulunan en iyi konumların `fikstur_A.png` üzerinde işaretlenmesi.
* `cikti/tek_parca_raporu.txt`: Sayısal skorlar ve kuramsal değerlendirme raporu.
