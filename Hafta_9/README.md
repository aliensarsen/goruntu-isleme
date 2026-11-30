# 📂 Hafta 9: Öznitelik Çıkarımı ve Yerel Görüntü Tanımlayıcıları (Feature Extraction)

Bu klasör, Görüntü İşleme dersinin 9. haftasına ait 6 uygulama ve araştırma görevini içerir. Tüm deneyler ortak test görüntüsü ([`girdi/ornek_resim.png`](girdi/ornek_resim.png), $384 \times 288$) üzerinde doğrulanmıştır.

---

## 📌 Görev Listesi

| Ödev Kodu | Görev Tanımı | Betik / Rapor | Çıktılar |
| :---: | :--- | :--- | :--- |
| **9.1** | **$n \times n$ Komşulukta 8-Seleli Parlaklık Histogramı (Mod $\times 32$)**<br>• Her pikselin $n \times n$ ($3, 5, 9, 15$) komşuluğunda 8-seleli histogram<br>• Baskın sele ID'si ($0..7$) ataması ve $\times 32$ parlaklık ölçeklemesi<br>• Kenar koruyan mod filtresi + 3-bit posterizasyon incelemesi (0 piksel doğrulama farkı) | [`main.py`](9.1/main.py)<br>[`README.md`](9.1/README.md) | `cikti/mod_8sele_n5_x32.png`<br>`cikti/komsuluk_8sele_paneli.png`<br>`cikti/komsuluk_histogram_raporu.txt` |
| **9.2** | **LBP (Local Binary Patterns) Öznitelik Çıkarımı ve Görselleştirme**<br>• Sıfırdan 8-komşulu ($P=8, R=1$) temel LBP ($0.86\text{ ms}$)<br>• 59-seleli Uniform LBP ($\text{LBP}^{u2}_{8,1}$, %79.43 kapsama) ve $4\times 4$ uzamsal vektör ($944$ boyut) | [`main.py`](9.2/main.py)<br>[`README.md`](9.2/README.md) | `cikti/lbp_oznitelik_resmi.png`<br>`cikti/lbp_uniform_renkli.png`<br>`cikti/lbp_analiz_paneli.png` |
| **9.3** | **HOG (Histogram of Oriented Gradients) Öznitelik Çıkarımı**<br>• Sıfırdan Dalal & Triggs (2005): $8\times 8$ hücre, 9 yön, $2\times 2$ blok L2-Hys<br>• $59{,}220$ boyutlu öznitelik vektörü ($16.19\text{ ms}$) ve hücre yönelim çizimi | [`main.py`](9.3/main.py)<br>[`README.md`](9.3/README.md) | `cikti/hog_oznitelik_resmi.png`<br>`cikti/hog_overlay.png`<br>`cikti/hog_analiz_paneli.png` |
| **9.4** | **SIFT (Scale-Invariant Feature Transform) Öznitelik Çıkarımı**<br>• $717$ ölçek/yönelim anahtar noktası ve 128-B `float32` tanımlayıcı ($11.51\text{ ms}$)<br>• DoG tepkisi ve $30^\circ$ dönme + $0.85\times$ ölçek değişmezliği testi ($431$ eşleşme) | [`main.py`](9.4/main.py)<br>[`README.md`](9.4/README.md) | `cikti/sift_oznitelik_resmi.png`<br>`cikti/sift_donme_olcek_eslesme.png`<br>`cikti/sift_analiz_paneli.png` |
| **9.5** | **ORB (Oriented FAST and Rotated BRIEF) Öznitelik Çıkarımı**<br>• $493$ yönelimli FAST noktası ve 256-bit (32 B) rBRIEF tanımlayıcı ($2.37\text{ ms}$, SIFT'ten $4\times$ hızlı)<br>• 256-bit ikili tanımlayıcı matrisi ve Hamming eşleştirme testi ($258$ eşleşme) | [`main.py`](9.5/main.py)<br>[`README.md`](9.5/README.md) | `cikti/orb_oznitelik_resmi.png`<br>`cikti/orb_donme_olcek_eslesme.png`<br>`cikti/orb_analiz_paneli.png` |
| **9.6** | **FAST, BRIEF, ORB, HOG, SIFT, LBP, Color Histogram Karşılaştırma Raporu**<br>• 7 yöntemin kapsamlı avantaj/dezavantaj araştırması ve uygulama rehberi<br>• Aynı sahne üzerinde 10 tekrarlı medyan hız benchmarkı ve yetenek matrisi | [`main.py`](9.6/main.py)<br>[`README.md`](9.6/README.md) | `cikti/oznitelik_karsilastirma_paneli.png`<br>`cikti/oznitelik_karsilastirma_raporu.txt` |

---

## 🚀 Hızlı Başlangıç

```bash
cd Hafta_9/9.1 && python3 main.py
cd Hafta_9/9.2 && python3 main.py
cd Hafta_9/9.3 && python3 main.py
cd Hafta_9/9.4 && python3 main.py
cd Hafta_9/9.5 && python3 main.py
cd Hafta_9/9.6 && python3 main.py
```
