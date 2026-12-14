# Hafta 11: ROI Öznitelik Vektörleri (Renk, LBP, HOG, SIFT/ORB) ve Yakınlık Ölçütleri

Bu haftada görüntü üzerindeki belirli ilgi bölgelerinden (**ROI — Region of Interest**) sabit uzunluklu öznitelik vektörlerinin çıkarılması (renk histogramı, Uniform LBP, HOG, SIFT/ORB havuzlama, istatistiksel/Hu momentleri) ve iki öznitelik vektörü arasındaki yakınlığın sıfırdan gerçeklenen 6 farklı mesafe/benzerlik ölçütüyle değerlendirilmesi gerçekleştirilmiştir.

---

## 📂 Hafta 11 Ödev Dizini

| Ödev | Başlık | Temel Bulgular ve Çıktılar | Klasör |
| :---: | :--- | :--- | :---: |
| **11.1** | **ROI Renk Histogramı Öznitelik Vektörü** | 4 farklı ROI için 48-B 1B RGB (`cv2.calcHist` farkı = `0.00e+00`) ve 128-B 3B HSV vektörleri; $L_1$/$L_2$ normalizasyonu | [📂 11.1](11.1/) |
| **11.2** | **ROI LBP, HOG ve Diğer Öznitelik Vektörleri** | $64\times 64$ kanonik pencereden Uniform LBP (295-B), HOG (1.764-B), SIFT/ORB havuz (256-B), İstat+Hu (13-B) ve Birleşik (2.120-B) | [📂 11.2](11.2/) |
| **11.3** | **İki Öznitelik Vektörü Yakınlık Ölçütleri** | Saf NumPy ile 6 ölçüt ($L_2$, $L_1$, Kosinüs, $\chi^2$, Kesişim, Bhattacharyya); OpenCV doğrulaması (`0.00e+00`) ve tüm modalitelerde **4/4 (%100)** Top-1 eşleştirme | [📂 11.3](11.3/) |

---

## ▶️ Hızlı Çalıştırma
```bash
cd 11.1 && python3 main.py
cd ../11.2 && python3 main.py
cd ../11.3 && python3 main.py
```
