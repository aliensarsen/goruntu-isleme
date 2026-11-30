# Ödev 9.3: HOG (Histogram of Oriented Gradients) Öznitelik Çıkarımı ve Görselleştirme

Bu çalışmada, özellikle yaya ve nesne tespitinde temel taş kabul edilen **HOG (Histogram of Oriented Gradients)** öznitelik çıkarıcısı Dalal & Triggs (2005) standardına göre sıfırdan gerçeklenmiş ve hücre gradyan yönelimleri görselleştirilmiştir.

---

## 1. Algoritma Aşamaları

1. **Gradyan Hesabı:** Görüntüye 1B merkezli türev maskeleri (`[-1, 0, 1]` ve `[-1, 0, 1]^T`) uygulanır:
   $$M(x, y) = \sqrt{G_x^2 + G_y^2}, \qquad \theta(x, y) = \operatorname{atan2}(G_y, G_x) \bmod 180^\circ \in [0^\circ, 180^\circ)$$
2. **Hücre (Cell) Yönelim Histogramı:** Görüntü $8 \times 8$ piksellik hücrelere bölünür ($48 \times 36 = 1{,}728$ hücre). Her pikselin gradyan büyüklüğü $M$, $20^\circ$ genişliğindeki **9 yön selesine** çift doğrusal (bilinear) oylamayla dağıtılır.
3. **Blok Normalizasyonu (L2-Hys):** Yerel ışık ve kontrast değişimlerine karşı dayanıklılık sağlamak için $2 \times 2$ hücrelik ($16 \times 16\text{ px}$) %50 örtüşmeli bloklar oluşturulur ($47 \times 35 = 1{,}645$ blok):
   $$v \leftarrow \frac{v}{\sqrt{\|v\|_2^2 + \epsilon^2}}, \qquad v \leftarrow \min(v, 0.2), \qquad v \leftarrow \frac{v}{\sqrt{\|v\|_2^2 + \epsilon^2}}$$
4. **Öznitelik Vektörü:** $47 \times 35 \times 2 \times 2 \times 9 = 59{,}220$ boyutlu `float32` öznitelik vektörü elde edilir.

---

## 2. Deneysel Sonuçlar ($384 \times 288$ px)

| Parametre | Değer |
| :--- | :---: |
| **Hücre Boyutu / Izgara** | $8 \times 8\text{ px}$ ($48 \times 36 = 1{,}728$ hücre) |
| **Blok Boyutu / Izgara** | $2 \times 2$ hücre ($47 \times 35 = 1{,}645$ blok) |
| **Yön Sele Sayısı** | $9$ ($0^\circ - 180^\circ$, işaretsiz) |
| **Normalizasyon** | L2-Hys (kırpma = $0.2$) |
| **Öznitelik Vektörü Boyutu** | **$59{,}220\text{ float32}$** |
| **Çalışma Süresi** | **$16.19\text{ ms}$** |

---

## 3. Çıktılar

* `cikti/hog_oznitelik_resmi.png`: Siyah zemin üzerinde hücre bazlı yönlendirilmiş gradyan (HOG glyph) görseli.
* `cikti/hog_overlay.png`: Orijinal görüntü üzerine bindirilmiş HOG kenar yönleri.
* `cikti/hog_analiz_paneli.png`: Orijinal, gradyan büyüklüğü, HOG görseli ve overlay 4'lü analiz paneli.
* `cikti/hog_raporu.txt`: Hücre/blok boyutları ve 9-seleli yön dağılımı raporu.
