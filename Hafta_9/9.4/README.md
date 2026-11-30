# Ödev 9.4: SIFT (Scale-Invariant Feature Transform) Öznitelik Çıkarımı ve Görselleştirme

Bu çalışmada, David Lowe (2004) tarafından geliştirilen **SIFT (Scale-Invariant Feature Transform)** algoritması ile ölçek ve dönme değişmez anahtar noktalar ve **128 boyutlu yerel tanımlayıcılar** çıkarılmış, DoG ölçek uzayı tepkisi ile $30^\circ$ dönme + $0.85\times$ ölçek değişmezliği eşleştirme testi görselleştirilmiştir.

---

## 1. SIFT Algoritma Aşamaları

1. **Ölçek Uzayı Ekstremum Tespiti (DoG):** Ardışık Gauss bulanıklaştırmalarının farkı $D(x, y, \sigma) = L(x, y, k\sigma) - L(x, y, \sigma)$ üzerinde 26-komşuluklu (3B: $x, y, \sigma$) yerel maksimum/minimumlar bulunur.
2. **Anahtar Nokta Yerelleştirme:** Taylor açılımıyla alt-piksel konum kestirilir; düşük kontrastlı ve kenar üzerindeki kararsız noktalar (Hessian özdeğer oranı) elenir.
3. **Baskın Yönelim Ataması:** Yerel gradyan yönlerinin 36-seleli histogramından baskın açı atanarak **dönme değişmezliği** sağlanır.
4. **128 Boyutlu Tanımlayıcı:** Nokta çevresindeki $16 \times 16$ pencere $4 \times 4$ alt bölgeye ayrılır; her alt bölgede 8-yönlü gradyan histogramı çıkarılır ($4 \times 4 \times 8 = 128$ boyutlu `float32` vektör, $512\text{ bayt/nokta}$).

---

## 2. Deneysel Sonuçlar ($384 \times 288$ px)

| Parametre / Metrik | Ölçülen Değer |
| :--- | :---: |
| **Tespit Edilen Anahtar Nokta Sayısı** | **$717\text{ nokta}$** |
| **Tanımlayıcı Matrisi** | $(717, 128)$ `float32` ($512\text{ B/nokta}$) |
| **Çalışma Süresi** | **$11.51\text{ ms}$** |
| **Ölçek Aralığı (Çap)** | $\min = 1.80,\ \text{ort} = 4.77,\ \text{maks} = 47.28\text{ px}$ |
| **$30^\circ$ Dönme + $0.85\times$ Ölçek Eşleşmesi (Lowe 0.75)** | **$431$ kararlı eşleşme** |

---

## 3. Çıktılar

* `cikti/sift_oznitelik_resmi.png`: Çember yarıçapı ölçeği, çizgi yönü baskın açıyı gösteren zengin SIFT görseli.
* `cikti/sift_donme_olcek_eslesme.png`: $30^\circ$ döndürülmüş ve $0.85\times$ küçültülmüş sahne ile Lowe Ratio eşleştirme görseli.
* `cikti/sift_analiz_paneli.png`: Zengin SIFT, DoG tepkisi, 128-B tanımlayıcı ısı haritası ve eşleştirme paneli.
* `cikti/sift_raporu.txt`: Sayısal analiz ve istatistik raporu.
