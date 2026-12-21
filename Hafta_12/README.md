# Hafta 12: Caltech-101 Nesne Sınıflandırma (KNN, SVM, RTrees, Ablation ve Hata Analizi)

Bu haftada gerçek **Caltech-101** veri kümesinin 5 sınıfı (`airplanes`, `Motorbikes`, `watch`, `bonsai`, `butterfly`) üzerinde katmanlı eğitim/test ayrımı, $128\times 128$ çoklu öznitelik çıkarımı (`CV_32F` / `CV_32S`), sıfırdan KNN vs `cv2.ml.KNearest`, `cv2.ml.SVM` (`trainAuto` Linear & RBF), `cv2.ml.RTrees` (XML kayıt/yükleme), öznitelik ablation çalışması ve yanlış sınıflandırılan örneklerin görsel hata analizi gerçekleştirilmiştir.

---

## 📂 Hafta 12 Ödev Dizini

| Ödev | Başlık | Temel Bulgular ve Çıktılar | Klasör |
| :---: | :--- | :--- | :---: |
| **12.1** | **Caltech-101 Veri Hazırlama ve Katmanlı %70/%30 Ayrım** | 5 sınıftan 491 resim (≤100/sınıf), `SEED=42` ile 344 eğitim / 147 test, sıfır veri sızıntısı (`Eğitim ∩ Test = ∅`) | [📂 12.1](12.1/) |
| **12.2** | **128×128 Öznitelik Matrisi (`CV_32F`) & Etiket (`CV_32S`)** | Renk (176) + Uniform LBP (295) + HoG (1.764) = `2.235-B` `float32` matris (`2.40 ms/resim`) | [📂 12.2](12.2/) |
| **12.3** | **Sıfırdan KNN vs `cv2.ml.KNearest` ($k = 1, 3, 5$)** | $k=1$'de **%100.00** birebir uyum (`%70.75`); Manhattan ($L_1$) ile **`%85.71`** (+15 puan) | [📂 12.3](12.3/) |
| **12.4** | **`cv2.ml.SVM` (`trainAuto`) & `cv2.ml.RTrees` (XML Kayıt/Yükle)** | SVM Linear `%90.48`, SVM RBF `%89.80`, **RTrees `%93.20`**; tüm modeller XML kaydedilip diskten yüklenerek doğrulandı | [📂 12.4](12.4/) |
| **12.5** | **Confusion Matrix, Ablation Tablosu ve Hata Analizi** | Ablation: Renk `%65.99` < LBP `%80.27` < Hepsi `%93.20` < **HoG `%94.56`**; 8 hatalı test örneğinin görsel analizi | [📂 12.5](12.5/) |

---

## ▶️ Sıralı Çalıştırma
```bash
cd 12.1 && python3 main.py
cd ../12.2 && python3 main.py
cd ../12.3 && python3 main.py
cd ../12.4 && python3 main.py
cd ../12.5 && python3 main.py
```
