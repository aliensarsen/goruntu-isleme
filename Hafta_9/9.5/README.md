# Ödev 9.5: ORB (Oriented FAST and Rotated BRIEF) Öznitelik Çıkarımı ve Görselleştirme

Bu çalışmada, Rublee ve ark. (2011) tarafından SIFT ve SURF'e **hızlı ve patent-serbest (ücretsiz)** bir alternatif olarak geliştirilen **ORB (Oriented FAST and Rotated BRIEF)** öznitelik çıkarıcısı uygulanmış; 256-bit ikili tanımlayıcı matrisi, piramit ölçek dağılımı ve Hamming mesafesiyle eşleştirme başarımı görselleştirilmiştir.

---

## 1. ORB Mimarisi

1. **oFAST (Oriented FAST Dedektörü):**
   - Çok ölçekli görüntü piramidinde (8 seviye, ölçek faktörü $1.2$) FAST köşeleri tespit edilir.
   - Köşeler **Harris köşe skoru** ile sıralanır ve en güçlü `nfeatures=500` nokta seçilir.
   - **Yoğunluk Ağırlık Merkezi (Intensity Centroid)** yöntemiyle yönelim atanır:
     $$m_{pq} = \sum_{x, y} x^p y^q I(x, y), \qquad C = \left(\frac{m_{10}}{m_{00}}, \frac{m_{01}}{m_{00}}\right), \qquad \theta = \operatorname{atan2}(m_{01}, m_{10})$$
2. **rBRIEF (Rotated BRIEF Tanımlayıcısı):**
   - 256 adet piksel çifti parlaklık karşılaştırması, anahtar noktanın $\theta$ açısına göre döndürülerek **256-bit (32 bayt)** ikili tanımlayıcı üretilir.
   - Eşleştirme, öklid mesafesi yerine işlemci düzeyinde tek saat çevrimlik `XOR + POPCNT` (**Hamming mesafesi**) ile yapılır.

---

## 2. Deneysel Sonuçlar ($384 \times 288$ px)

| Parametre / Metrik | Ölçülen Değer |
| :--- | :---: |
| **Tespit Edilen ORB Anahtar Noktası** | **$493\text{ nokta}$** |
| **Tanımlayıcı Matrisi** | $(493, 32)$ `uint8` (**$256\text{ bit} = 32\text{ B/nokta}$**) |
| **Kararlı Durum Süresi (10 tekrar medyan)** | **$2.37\text{ ms}$** (SIFT: $9.58\text{ ms}$ $\rightarrow$ **$4.0\times$ daha hızlı**) |
| **Bellek Tasarrufu (SIFT'e Göre)** | **$16\times$ daha az bellek** ($32\text{ B}$ vs $512\text{ B/nokta}$) |
| **$30^\circ$ Dönme + $0.85\times$ Ölçek Hamming Eşleşmesi ($\le 50\text{ bit}$)** | **$258$ eşleşme** |

---

## 3. Çıktılar

* `cikti/orb_oznitelik_resmi.png`: ORB anahtar noktalarının konum, ölçek ve yönelim çizimi.
* `cikti/orb_donme_olcek_eslesme.png`: $30^\circ$ döndürülmüş + $0.85\times$ ölçeklenmiş sahne ile Hamming eşleştirmesi.
* `cikti/orb_analiz_paneli.png`: ORB noktaları, 256-bit ikili tanımlayıcı matrisi, piramit dağılımı ve eşleştirme paneli.
* `cikti/orb_raporu.txt`: Sayısal performans ve bellek kıyaslama raporu.
