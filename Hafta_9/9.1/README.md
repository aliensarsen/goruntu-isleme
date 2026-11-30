# Ödev 9.1: $n \times n$ Komşulukta 8-Seleli Parlaklık Histogramı ve Baskın Sele ID ($\times 32$)

Bu çalışmada, gri seviye bir görüntüdeki her bir pikselin $n \times n$ komşuluğu için **8-seleli (8-bin) yerel parlaklık histogramı** oluşturulmuş, çıktı piksel değeri histogramdaki en yüksek frekansa sahip **sele ID'si (mod)** olarak belirlenmiş ve görselleştirme amacıyla parlaklık **32 ile çarpılarak** kaydedilip incelenmiştir.

---

## 1. Yöntem ve Matematiksel Tanım

8-bit gri seviye parlaklık aralığı $[0, 255]$, her biri $256 / 8 = 32$ genişliğinde 8 eşit seleye bölünür:
$$b(x, y) = \left\lfloor \frac{I(x, y)}{32} \right\rfloor \in \{0, 1, 2, 3, 4, 5, 6, 7\}$$

Her $(x, y)$ pikseli için $n \times n$ komşuluk penceresi $W_n(x, y)$ içindeki yerel 8-seleli histogram:
$$H_{x, y}[k] = \sum_{(i, j) \in W_n(x, y)} \mathbf{1}\big(b(i, j) = k\big), \qquad k \in \{0, 1, \dots, 7\}$$

Çıktı pikseli, en yüksek histogram değerine sahip sele ID'si (yerel mod) ve ardından 32 ile ölçeklenmesiyle elde edilir:
$$k^*(x, y) = \arg\max_{k \in \{0, \dots, 7\}} H_{x, y}[k], \qquad O(x, y) = 32 \cdot k^*(x, y) \in \{0, 32, 64, 96, 128, 160, 192, 224\}$$

---

## 2. Deneysel Sonuçlar ($384 \times 288$ px)

| Komşuluk Boyutu ($n \times n$) | İşlem Süresi (ms) | PSNR (dB) | Benzersiz Parlaklık Seviyeleri |
| :---: | :---: | :---: | :--- |
| **$3 \times 3$** | $3.80\text{ ms}$ | $20.86\text{ dB}$ | `[0, 32, 64, 96, 128, 160, 192, 224]` |
| **$5 \times 5$** | $2.12\text{ ms}$ | $20.47\text{ dB}$ | `[0, 32, 64, 96, 128, 160, 192, 224]` |
| **$9 \times 9$** | $3.36\text{ ms}$ | $18.95\text{ dB}$ | `[0, 32, 64, 96, 128, 160, 192, 224]` |
| **$15 \times 15$** | $2.63\text{ ms}$ | $17.62\text{ dB}$ | `[0, 32, 64, 96, 128, 160, 192, 224]` |

- **Doğrulama:** $60 \times 60$ ROI üzerinde saf iç içe döngülü histogram hesabı ile vektörize kutu filtresi yöntemi arasında **0 piksel fark** doğrulandı.

---

## 3. Görsel İnceleme ve Yorum

1. **Neden 32 ile Çarpıyoruz?**  
   Sele ID'leri yalnızca $0$ ile $7$ arasındadır. Bu değerler doğrudan 8-bit (`0..255`) bir resim olarak kaydedildiğinde tüm pikseller siyaha çok yakın olduğu için çıplak gözle ayırt edilemez (`ham_sele_id_n5.png`). Her değeri $32$ ile çarpmak, 8 seviyeyi $[0, 224]$ aralığına eşit adımlarla yayarak görünür hale getirir.
2. **Kenar Koruyan Yerel Mod + Kuantalama Etkisi:**  
   İşlem, **3-bit (8 seviye) nicemleme** ile **yerel mod (mode) filtresi** etkisini birleştirir. Ortalama (Mean) filtresinden farklı olarak ara tonlar türetmez; dolayısıyla nesne kenarlarını bulanıklaştırmadan korurken doku ve gürültüyü düzleştirir (**posterizasyon / çizgi film etkisi**).
3. **$n$ Boyutunun Etkisi:**  
   $n$ büyüdükçe ($3 \rightarrow 5 \rightarrow 9 \rightarrow 15$) ince dokular silinir, yalnızca geniş ve baskın bölgeler kalır; PSNR $20.86\text{ dB}$'den $17.62\text{ dB}$'ye düşer.

---

## 4. Çıktılar

* `cikti/ham_sele_id_n5.png`: 32 ile çarpılmadan önceki ham sele ID ($0..7$) görseli.
* `cikti/mod_8sele_n3_x32.png`, `mod_8sele_n5_x32.png`, `mod_8sele_n9_x32.png`, `mod_8sele_n15_x32.png`: Farklı $n$ değerleri için $\times 32$ ölçekli çıktılar.
* `cikti/komsuluk_8sele_paneli.png`: Orijinal, ham sele ID ve 4 farklı komşuluk boyutunun karşılaştırma paneli.
* `cikti/sele_dagilim_grafigi.png`: 8-seleli parlaklık dağılım grafiği.
* `cikti/komsuluk_histogram_raporu.txt`: Sayısal ve kuramsal analiz raporu.
