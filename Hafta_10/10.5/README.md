# Ödev 10.5: Zor Videoda Eşik Taraması ($0.50 \rightarrow 0.90$) ve Fikstür Şablonu Analizi

Bu çalışmada `konveyor_zor.mp4` üzerinde `sablon_konveyor.png` kullanılarak eşik değeri $0.50$'den $0.90$'a kadar değiştirilmiş; hedef parçaların kaçmaya başladığı ve kare pul / altıgen somunların yanlışlıkla sayılmaya başladığı kesin eşikler tespit edilmiştir. Ardından `sablon_parca.png` (fikstür şablonu) video üzerinde denenerek şablonun neden arandığı sahneden kırpılması gerektiği sayısal olarak kanıtlanmıştır.

---

## 1. `sablon_konveyor.png` ile Eşik Taraması Tablosu

*(Gerçek geçişler: $14$ hedef parça, $4$ kare pul `square`, $3$ altıgen somun `hex` — toplam $21$ nesne)*

| Eşik | Toplam Sayım | Hedef Parça (`/14`) | Kaçan Hedef | Kare Pul (`/4`) | Altıgen Somun (`/3`) | Durum |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`0.50`** | $21$ | $14$ | $0$ | **$4$** | **$3$** | ❌ Kare pul ve altıgen somunların tamamı yanlış sayıldı |
| **`0.55`** | $21$ | $14$ | $0$ | **$4$** | **$3$** | ❌ Kare pul ve altıgen somunların tamamı yanlış sayıldı |
| **`0.60`** | $18$ | $14$ | $0$ | **$4$** | $0$ | ⚠️ Somunlar elendi, kare pullar hâlâ yanlış sayılıyor |
| **`0.65`** | $18$ | $14$ | $0$ | **$4$** | $0$ | ⚠️ Kare pullar yanlış sayılıyor |
| **`0.70`** | $18$ | $14$ | $0$ | **$4$** | $0$ | ⚠️ Kare pullar yanlış sayılıyor |
| **`0.75`** | **$14$** | **$14$** | **$0$** | **$0$** | **$0$** | ✅ **TAM DOĞRU (%100)** |
| **`0.80`** | **$14$** | **$14$** | **$0$** | **$0$** | **$0$** | ✅ **TAM DOĞRU (%100 — Optimal Merkez)** |
| **`0.85`** | **$14$** | **$14$** | **$0$** | **$0$** | **$0$** | ✅ **TAM DOĞRU (%100)** |
| **`0.90`** | $10$ | $10$ | **$4$** | $0$ | $0$ | ❌ $\pm 10^\circ$ dönük hedef parçalar kaçmaya başladı |

### İnce Tarama ($0.01$ Adım) Kritik Eşik Sınırları
* **Hedef parçaların kaçmaya başladığı eşik:** **$\ge 0.89$** ($\pm 10^\circ$ dönme + ışık titremesi nedeniyle en düşük hedef skoru $\approx 0.875$)
* **Kare pulların (`square`) yanlışlıkla sayılmaya başladığı eşik:** **$\le 0.70$** (kare pul maksimum korelasyonu $\approx 0.711$)
* **Altıgen somunların (`hex`) yanlışlıkla sayılmaya başladığı eşik:** **$\le 0.59$** (altıgen somun maksimum korelasyonu $\approx 0.595$)
* **Hatasız Güvenli Çalışma Aralığı ($14/14$, $0$ FP):** **`[0.71, 0.88]`**

---

## 2. Fikstür Şablonu (`sablon_parca.png`) ile Video Testi

| Eşik | Toplam Sayım | Hedef (`/14`) | Kaçan Hedef | Değerlendirme |
| :---: | :---: | :---: | :---: | :--- |
| **`0.80`** | **$0$** | **$0$** | **$14$** | ❌ **Tek bir parça bile bulunamadı!** |
| **`0.75`** | **$0$** | **$0$** | **$14$** | ❌ **Tek bir parça bile bulunamadı!** |
| **`0.70`** | $8$ | $8$ | $6$ | ❌ Parçaların %43'ü kaçtı |
| **`0.65`** | $10$ | $10$ | $4$ | ❌ 4 hedef parça kaçtı |
| **`0.60`** | $14$ | $14$ | $0$ | ⚠️ Güvenlik marjı aşırı dar (en düşük hedef skoru $0.614$) |

### Şablon Neden Arandığı Sahneden Kırpılmalıdır?
1. **Arka Plan Pikselleri Korelasyona Dahildir:** `matchTemplate`, şablonun dikdörtgeni içindeki **tüm pikselleri** (parçanın kendisi + etrafındaki köşe/kenar arka planı) birlikte karşılaştırır. `sablon_parca.png` parlak fırçalanmış metal fikstür yüzeyi ve dairesel cep duvarı içerirken, konveyör videosundaki parça koyu dokulu kauçuk bant üzerindedir.
2. **Kenar Kontrastı ve Ölçek Farkı:** Fikstür şablonu $68 \times 68\text{ px}$, konveyör şablonu ise $66 \times 66\text{ px}$ boyutundadır. Şablon eşleştirme ölçek ve arka plan kontrastına duyarlı olduğu için hedef korelasyonu $\approx 0.95$'ten $\approx 0.61$–$0.74$ bandına çöker ve standart `0.80` eşiğinde **14 parçanın tamamı kaçar**.
3. **Pratik Kural:** Gerçek endüstriyel sistemlerde şablon her zaman hedef kameradan, hedef ışıklandırma ve hedef arka plan (bant/fikstür) koşulları altında kırpılmalıdır.

---

## 3. Çıktılar

* `cikti/esik_ve_sablon_analiz_paneli.png`: Eşik-sayım eğrileri (optimal bölge vurgulu) ve şablon kıyaslama bar grafiği.
* `cikti/sablonlar_karsilastirma.png`: `sablon_konveyor.png` vs `sablon_parca.png` görsel farkı.
* `cikti/esik_ve_sablon_raporu.txt`: Eksiksiz eşik tabloları ve kuramsal açıklama raporu.
