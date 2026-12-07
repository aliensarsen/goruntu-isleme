# 📂 Hafta 10: Şablon Eşleştirme (Template Matching), Fikstür Kontrolü ve Konveyörde Parça Sayımı

Bu klasör, Görüntü İşleme dersinin 10. haftasına ait 5 endüstriyel bilgisayarlı görü görevini içerir. Tüm deneyler `Hafta_10/girdi/` içindeki fikstür görüntüleri ($750 \times 530$) ve konveyör videoları ($960 \times 540$, $30\text{ fps}$, $600\text{ kare}$) ile `*_dogru_cevap.json` dosyaları kullanılarak doğrulanmıştır.

---

## 📌 Görev Listesi

| Ödev Kodu | Görev Tanımı | Betik / Rapor | Çıktılar |
| :---: | :--- | :--- | :--- |
| **10.1** | **Fikstürde Tek Parça Bulma (6 Farklı `matchTemplate` Yöntemi)**<br>• `fikstur_A.png` üzerinde 6 yöntem + `cv2.minMaxLoc` ve 6 skor haritası yan yana<br>• `TM_CCORR` yönteminin zayıf ayrımı (%9.9) ve eğimli ışıkta (`fikstur_B`) $55.9\text{ px}$ yanılma analizi | [`main.py`](10.1/main.py)<br>[`README.md`](10.1/README.md) | `cikti/alti_yontem_skor_haritalari.png`<br>`cikti/alti_yontem_tespitler.png`<br>`cikti/tek_parca_raporu.txt` |
| **10.2** | **Fikstür Doluluk Kontrolü (`TM_CCOEFF_NORMED` + `cv2.dnn.NMSBoxes`)**<br>• Her iki fikstürde 24 cebin "doğru, boş, ters/eğik, kusurlu" sınıflandırması (**24/24 = %100**)<br>• `fikstur_B` üzerinde `0.60` (19 tespit, kusurlu geçti) vs `0.80` (18 tespit, kusurlu elendi) eşik farkı | [`main.py`](10.2/main.py)<br>[`README.md`](10.2/README.md) | `cikti/fikstur_kontrol_paneli.png`<br>`cikti/fikstur_B_esik_06_vs_08.png`<br>`cikti/fikstur_doluluk_raporu.txt` |
| **10.3** | **Kendi Eşleştirme Fonksiyonlarımız (`my_ssd` ve `my_ncc` — Saf NumPy)**<br>• OpenCV `TM_SQDIFF` ve `TM_CCOEFF_NORMED` ile piksel farkı ($\sim 10^{-6}$) ve süre kıyası<br>• `fikstur_B` eğimli ışıkta `my_ssd` ($17\times$ hata sapması) vs `my_ncc` ($0.93$–$0.96$ sabit) analizi | [`main.py`](10.3/main.py)<br>[`README.md`](10.3/README.md) | `cikti/my_ssd_vs_my_ncc_paneli.png`<br>`cikti/kendi_eslestirme_raporu.txt` |
| **10.4** | **Konveyör Videolarında Parça Sayımı ($x = 480$ Çizgisi)**<br>• `konveyor_kolay.mp4`: **19/19 (%100)**, `konveyor_zor.mp4`: **14/14 (%100, 0 FP)**<br>• İzleme (centroid tracker) ile tekil sayım ve sayaç HUD'lu çıktı videoları | [`main.py`](10.4/main.py)<br>[`README.md`](10.4/README.md) | `cikti/sayim_konveyor_kolay.mp4`<br>`cikti/sayim_konveyor_zor.mp4`<br>`cikti/konveyor_sayim_ozet_paneli.png` |
| **10.5** | **Zor Videoda Eşik Taraması ($0.50 \rightarrow 0.90$) ve Şablon Analizi**<br>• Hedef kaçışı ($\ge 0.89$), kare pul FP ($\le 0.70$), somun FP ($\le 0.59$), güvenli aralık `[0.71, 0.88]`<br>• Fikstür şablonuyla videoda `0.80` eşiğinde 0/14 tespit ve sahne-uyumlu şablon gerekçesi | [`main.py`](10.5/main.py)<br>[`README.md`](10.5/README.md) | `cikti/esik_ve_sablon_analiz_paneli.png`<br>`cikti/sablonlar_karsilastirma.png`<br>`cikti/esik_ve_sablon_raporu.txt` |

---

## 🚀 Hızlı Başlangıç

```bash
cd Hafta_10/10.1 && python3 main.py
cd Hafta_10/10.2 && python3 main.py
cd Hafta_10/10.3 && python3 main.py
cd Hafta_10/10.4 && python3 main.py
cd Hafta_10/10.5 && python3 main.py
```
