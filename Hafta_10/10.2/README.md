# Ödev 10.2: Fikstür Doluluk Kontrolü (`TM_CCOEFF_NORMED` + `cv2.dnn.NMSBoxes`)

Bu çalışmada `fikstur_A.png` ve `fikstur_B.png` üzerinde `TM_CCOEFF_NORMED` ve `cv2.dnn.NMSBoxes` kullanılarak tüm parçalar tespit edilmiş, her 24 cep **"doğru", "boş", "ters/eğik" veya "kusurlu"** olarak sınıflandırılmış, `*_dogru_cevap.json` dosyalarıyla doğrulanmış ve `0.6` ile `0.8` eşiklerinin `fikstur_B` üzerindeki farkı incelenmiştir.

---

## 1. JSON Doğru Cevap Karşılaştırması

| Fikstür | Doğru | Boş | Ters/Eğik | Kusurlu | Doğruluk (`*_dogru_cevap.json`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`fikstur_A.png`** | $20$ | $3$ | $1$ (`(1,2)` $90^\circ$) | $0$ | **24 / 24 (%100.0)** |
| **`fikstur_B.png`** | $17$ | $4$ | $2$ (`(0,3)` $6^\circ$, `(2,2)` $35^\circ$) | $1$ (`(3,4)` merkez deliksiz) | **24 / 24 (%100.0)** |

### Sınıflandırma Mantığı
1. **Doğru:** Dik `TM_CCOEFF_NORMED` skoru $\ge 0.90$.
2. **Boş:** Dik skor $< 0.20$ ve cep içi parlaklık standart sapması $< 22$ (homojen karanlık boş cep).
3. **Ters / Eğik:** Cep dolu fakat dik skor $< 0.90$; döndürülmüş şablonlarla yerel korelasyon $\ge 0.88$ (`(1,2) -> 0.982 @ +90°`, `(0,3) -> 0.965 @ +6°`, `(2,2) -> 0.942 @ +33°`).
4. **Kusurlu:** Cep dolu fakat hiçbir döndürme açısında şablonla eşleşmiyor (`(3,4) -> maks 0.683`, merkez deliği eksik olduğundan merkez ortalama parlaklık $166.7$ vs sağlam parçalarda $\sim 33$).

---

## 2. `0.6` ile `0.8` Eşiklerinin `fikstur_B.png` Üzerindeki Farkı

| Eşik Değeri | `NMSBoxes` Tespit Sayısı | Neler Geçti / Neler Elendi? |
| :---: | :---: | :--- |
| **`0.60`** | **$19$** | $17$ doğru ($0.93$–$0.96$) + $6^\circ$ eğik `(0,3)` ($0.8785$) + **KUSURLU `(3,4)` ($0.6829$) YANLIŞLIKLA GEÇTİ!** Yalnızca $35^\circ$ eğik `(2,2)` ($0.4923$) ve $4$ boş cep elendi. |
| **`0.80`** | **$18$** | **Merkez deliği eksik kusurlu parça ($0.6829$) başarıyla ELENDİ!** $17$ doğru parça ile çok hafif $6^\circ$ eğik `(0,3)` parçası ($0.8785$) tespit edildi. |
| **`0.90`** | **$17$** | $6^\circ$ hafif eğik parça da elenerek JSON'daki tam $17$ `dolu_dogru_yonlu` parçaya ulaşıldı. |

> **Sonuç:** `0.60` eşiği kalite kontrol açısından fazla gevşektir ve merkez deliği olmayan **kusurlu parçayı** onaylayarak *False Positive* hatası üretir. `0.80` eşiği eğimli ışığa rağmen sağlam parçaları kaçırmadan kusurlu parçayı güvenli biçimde ayırır; açısal toleransın da sıkı tutulması isteniyorsa `0.90` eşiği (veya açılı şablon doğrulaması) kullanılmalıdır.

---

## 3. Çıktılar

* `cikti/fikstur_A_kontrol.png`, `cikti/fikstur_B_kontrol.png`: Cep bazlı renkli sınıflandırma çıktıları.
* `cikti/fikstur_kontrol_paneli.png`: İki fikstürün yan yana 24/24 doğrulama paneli.
* `cikti/fikstur_B_esik_06_vs_08.png`: `fikstur_B` üzerinde `0.60`, `0.80` ve `0.90` NMS eşik kıyaslaması.
* `cikti/fikstur_doluluk_raporu.txt`: Cep bazlı eksiksiz skor tablosu ve değerlendirme raporu.
