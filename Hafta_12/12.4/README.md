# Ödev 12.4: `cv2.ml.SVM` (Linear & RBF — `trainAuto`) ve `cv2.ml.RTrees` (Kaydet / Yükle)

## 🎯 Görev Tanımı
> *Aynı özniteliklerle `cv::ml::SVM` ve `cv::ml::RTrees` modellerini eğitiniz. SVM için doğrusal ve RBF çekirdeklerini deneyiniz, parametreleri `trainAuto` ile seçiniz. Eğitilen modelleri dosyaya kaydedip test aşamasında dosyadan yükleyiniz.*

---

## 📊 Eğitim, `trainAuto` ve Diskten Yükleme Sonuçları

| Model | Seçilen Hiperparametreler | Test Doğruluğu | Eğitim Süresi | Test Süresi | Kaydedilen XML | Yükleme Doğrulaması |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`cv2.ml.SVM` (Linear)** | `trainAuto (kFold=5)` $\rightarrow$ `C = 2.5` | `%90.48` | `0.37 sn` | `20.2 ms` | `svm_linear.xml` (`7.3 MB`) | ✅ %100 Özdeş |
| **`cv2.ml.SVM` (RBF)** | `trainAuto (kFold=5)` $\rightarrow$ `C = 12.5, γ = 0.03375` | `%89.80` | `3.46 sn` | `144.6 ms` | `svm_rbf.xml` (`7.5 MB`) | ✅ %100 Özdeş |
| **`cv2.ml.RTrees`** | `ağaç=250, maxDepth=12, activeVar=47, seed=42` | **`%93.20`** | `0.75 sn` | `14.1 ms` | `rtrees.xml` (`3.4 MB`) | ✅ %100 Özdeş |

- Tüm modeller eğitim sonunda `save()` ile `cikti/modeller/*.xml` olarak diske kaydedilmiş, bellekten silinmiş (`del`), test aşamasında `cv2.ml.SVM_load()` ve `cv2.ml.RTrees_load()` ile yeniden yüklenerek test edilmiş ve kayıt öncesi/sonrası tahminlerin **%100 özdeş** olduğu `assert` ile doğrulanmıştır.

![SVM ve RTrees Karşılaştırma Paneli](cikti/svm_rtrees_paneli.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Çıktılar:** `cikti/modeller/svm_linear.xml`, `cikti/modeller/svm_rbf.xml`, `cikti/modeller/rtrees.xml`, `cikti/svm_rtrees_paneli.png`, `cikti/svm_rtrees_raporu.txt`.
