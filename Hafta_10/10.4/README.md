# Ödev 10.4: Konveyör Videolarında Parça Sayımı (`konveyor_kolay.mp4` ve `konveyor_zor.mp4`)

Bu çalışmada `konveyor_kolay.mp4` ve `konveyor_zor.mp4` ($960 \times 540$, $30\text{ fps}$, $600\text{ kare}$) videolarında `sablon_konveyor.png` ($66 \times 66$) şablonu ile her karede parçalar tespit edilmiş, merkez tabanlı izleyici (centroid tracker) kullanılarak **$x = 480$** çizgisini soldan sağa geçen her hedef parça yalnızca **bir kez** sayılmış ve sayaç HUD'lu çıktı videoları kaydedilmiştir.

---

## 1. Yöntem ve Tekil Sayım Mekanizması

1. **Kare Bazlı Tespit:** Her kare griye çevrilir, `TM_CCOEFF_NORMED` (`eşik = 0.80`) ve `cv2.dnn.NMSBoxes` (`nms_threshold = 0.30`) ile hedef parça merkezleri $(c_x, c_y)$ çıkarılır.
2. **Merkez Takibi (Centroid Tracking):** Bant soldan sağa $6\text{ px/kare}$ hızla aktığı için bir önceki karedeki izler en yakın yeni tespitlerle eşleştirilir ve her parçaya benzersiz `#ID` verilir.
3. **Çizgi Geçişi Kuralı:** Bir iz için `onceki_x < 480 <= yeni_x` koşulu sağlandığı ve `sayildi == False` olduğu anda sayaç 1 artırılır ve `sayildi = True` işaretlenir; böylece hiçbir parça çift sayılmaz.

---

## 2. Doğru Cevap (`*_dogru_cevap.json`) Karşılaştırması

| Video | Eşik | Bulunan Hedef | Gerçek Hedef | Yabancı Nesne (Yanlış Sayım) | Doğruluk | Ort. Geçiş Kare Farkı | İşlem Hızı | Çıktı Videosu |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`konveyor_kolay.mp4`** | $0.80$ | **$19$** | $19$ | $0$ / $0$ | **%100.0** | **$0.05\text{ kare}$** | $68.4\text{ FPS}$ | `sayim_konveyor_kolay.mp4` ($5.11\text{ MB}$) |
| **`konveyor_zor.mp4`** | $0.80$ | **$14$** | $14$ | **$0$** / $7$ | **%100.0** | **$0.07\text{ kare}$** | $64.5\text{ FPS}$ | `sayim_konveyor_zor.mp4` ($15.42\text{ MB}$) |

- Zor videoda $\pm 10^\circ$ dönme, ışık titremesi, gürültü ve sayılmaması gereken $4$ kare pul + $3$ altıgen somuna rağmen tüm $14$ hedef parça eksiksiz sayılmış, **0 yanlış sayım** yapılmıştır.

---

## 3. Çıktılar

* `cikti/sayim_konveyor_kolay.mp4`: Sayaç, ID ve `x = 480` çizgisi işlenmiş kolay video çıktısı.
* `cikti/sayim_konveyor_zor.mp4`: Sayaç, ID ve `x = 480` çizgisi işlenmiş zor video çıktısı.
* `cikti/konveyor_sayim_ozet_paneli.png`: İki videodan temsili karelerle özet görsel paneli.
* `cikti/video_sayim_raporu.txt`: Geçiş kare numaraları ve doğrulama raporu.
