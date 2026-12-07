# Ödev 10.3: Kendi Eşleştirme Fonksiyonlarımız (`my_ssd` ve `my_ncc` — Saf NumPy)

Bu çalışmada `my_ssd` (Sum of Squared Differences) ve `my_ncc` (Zero-Mean Normalized Cross-Correlation) fonksiyonları yalnızca **NumPy** kullanılarak sıfırdan geliştirilmiş; OpenCV'nin `TM_SQDIFF` ve `TM_CCOEFF_NORMED` fonksiyonlarıyla piksel farkı ve çalışma süresi açısından kıyaslanmış ve eğimli ışıklı `fikstur_B.png` üzerinde dayanıklılıkları test edilmiştir.

---

## 1. OpenCV Karşılaştırması (`fikstur_A.png`, $750 \times 530$, Şablon $68 \times 68$)

| Karşılaştırma | Kendi NumPy Süresi | OpenCV Süresi | Hız Oranı | Ortalama Mutlak Fark | Maksimum Fark |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`my_ssd` vs `TM_SQDIFF`** | $1428.4\text{ ms}$ | $10.65\text{ ms}$ | $134.1\times$ | $15.97$ (bağıl **$1.19 \times 10^{-6}$**) | $100.0$ *(float32 FFT)* |
| **`my_ncc` vs `TM_CCOEFF_NORMED`** | $2662.0\text{ ms}$ | $10.89\text{ ms}$ | $244.4\times$ | **$1.96 \times 10^{-6}$** | **$5.65 \times 10^{-5}$** |

- **Süre Farkının Nedeni:** Uzamsal kayan pencere $O(H \cdot W \cdot t_h \cdot t_w)$ karmaşıklığında çalışırken, OpenCV arka planda $O(N \log N)$ karmaşıklıklı 2B FFT (Hızlı Fourier Dönüşümü) ve C++ SIMD/çoklu iş parçacığı kullanır. Sayısal farklar yalnızca OpenCV'nin `float32` FFT yuvarlama hassasiyetinden kaynaklanır ($\sim 10^{-6}$).

---

## 2. Eğimli Işık (`fikstur_B.png`) Üzerinde Dayanıklılık Analizi

| Yöntem | 17 Doğru Parça Aralığı | Yayılım | Boş Cep Sınırı | Değerlendirme |
| :--- | :---: | :---: | :---: | :--- |
| **`my_ssd`** | $1{,}241{,}841 \rightarrow 21{,}118{,}652$ | **$17.0\times$ sapma** | $21{,}401{,}876$ | ❌ Karanlık köşedeki sağlam parça ($21.1\text{M}$), boş cebe ($21.4\text{M}$) dayanır; sabit eşik kurulamaz. |
| **`my_ncc`** | **$0.9305 \rightarrow 0.9597$** | **$0.0292$ fark** | $0.0514$ | ✅ **Eğimli ışıktan neredeyse tamamen etkilenmez**; $0.88$ güvenlik marjıyla kusursuz ayrım sağlar. |

### Neden `my_ncc` Eğimli Işıkta Dayanıklıdır?
Eğimli ışık ve vinyet, her yerel pencereye doğrusal bir parlaklık dönüşümü uygular: $I_{\text{yeni}} = a \cdot I + b$ ($a > 0$: kontrast/kazanç, $b$: parlaklık kayması).
- **`my_ssd`**, doğrudan $\sum (aI + b - T)^2$ hesapladığı için hem $b$ kayması hem $a$ çarpanı kare hatayı katlanarak büyütür.
- **`my_ncc`**, önce her pencerenin yerel ortalamasını çıkararak **$b$ kaymasını tamamen yok eder**, ardından standart sapmaya (L2 normuna) bölerek **$a$ ölçek çarpanını da iptal eder**. Dolayısıyla doğrusal aydınlatma değişimlerine matematiksel olarak değişmezdir.

---

## 3. Çıktılar

* `cikti/my_ssd_vs_my_ncc_paneli.png`: `fikstur_B` üzerinde `my_ssd` vs `my_ncc` skor haritaları ve cep parlaklığına göre saçılım grafikleri.
* `cikti/kendi_eslestirme_raporu.txt`: OpenCV piksel farkları, süre ölçümleri ve eğimli ışık raporu.
