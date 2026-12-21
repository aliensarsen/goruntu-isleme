# Ödev 12.1: Caltech-101 Veri Kümesi Hazırlama ve Katmanlı Eğitim/Test Ayrımı

## 🎯 Görev Tanımı
> *Veri kümesi: Caltech-101 (`https://data.caltech.edu/records/mzrjq-6wc02`) — Sınıflar: `airplanes`, `Motorbikes`, `watch`, `bonsai`, `butterfly`. Her sınıftan en fazla 100 resim alınız. Resimleri sınıf oranlarını koruyarak %70 eğitim, %30 test olacak şekilde rastgele ayırınız. Rastgelelik tohumunu (seed) sabitleyiniz ve test resimlerini eğitimin hiçbir aşamasında kullanmayınız.*

---

## 📊 Katmanlı (Stratified) Ayrım Tablosu (`SEED = 42`)

| Sınıf ID | Sınıf Adı | Caltech-101 Ham | Seçilen (≤100) | Eğitim (%70) | Test (%30) | Eğitim / Test Oranı |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `0` | `airplanes` | `800` | `100` | `70` | `30` | `%70.0 / %30.0` |
| `1` | `Motorbikes` | `798` | `100` | `70` | `30` | `%70.0 / %30.0` |
| `2` | `watch` | `239` | `100` | `70` | `30` | `%70.0 / %30.0` |
| `3` | `bonsai` | `128` | `100` | `70` | `30` | `%70.0 / %30.0` |
| `4` | `butterfly` | `91` | `91` | `64` | `27` | `%70.3 / %29.7` |
| **TOPLAM** | **5 Sınıf** | `2.056` | **`491`** | **`344`** | **`147`** | **`%70.1 / %29.9`** |

- **Veri Sızıntısı Doğrulaması:** `Eğitim ∩ Test = ∅` (**0 ortak dosya** `assert` ile doğrulanmıştır).
- `butterfly` sınıfı veri kümesinde toplam 91 resim içerdiğinden sınıf başı üst sınır kuralı gereği tamamı alınmış ve oran korunarak `64 / 27` ayrılmıştır.

![Caltech-101 5 Sınıf Örnekleri](cikti/sinif_ornekleri_paneli.png)
![Eğitim ve Test Dağılımı](cikti/egitim_test_dagilimi.png)

---

## ▶️ Çalıştırma
```bash
python3 main.py
```
**Çıktılar:** `cikti/veri_ayrimi.json`, `cikti/sinif_ornekleri_paneli.png`, `cikti/egitim_test_dagilimi.png`, `cikti/veri_ayrimi_raporu.txt`.
