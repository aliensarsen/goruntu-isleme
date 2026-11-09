# 📂 Hafta FFT: 1B ve 2B Fourier Dönüşümü (DFT / Sıfırdan Cooley-Tukey FFT) ve Frekans Filtreleri

Bu klasör, Görüntü İşleme dersinin **Fourier Dönüşümü ve Frekans Uzayı İşleme (FFT)** haftasına ait 10 uygulamalı görevi içerir. Tüm 1B DFT, 1B iteratif Cooley-Tukey Radix-2 FFT/IFFT, 2B ayrılabilir FFT/IFFT ve `fftshift` algoritmaları [`fft_araclari.py`](fft_araclari.py) içinde **sıfırdan** geliştirilmiş ve `np.fft` ile sayısal olarak doğrulanmıştır.

---

## 📌 Görev Listesi (FFT.1 – FFT.10)

| Görev | Konu | Betik | Temel Sayısal Bulgular / Çıktı |
| :---: | :--- | :--- | :--- |
| **FFT.1** | **Faz, Genlik ve Frekans/Periyot ile 1B Sinüs Vektörü** | [`main.py`](FFT.1/main.py) | $A=1.0, 2.5$; $f=5\text{ Hz}$, $T=0.1\text{ s}$ ($10\text{ Hz}$), $\phi=\pi/2$ — `cikti/sinus_vektor_paneli.png` |
| **FFT.2** | **Genliğe ve Orana Göre 1B Vektöre Gürültü Ekleme** | [`main.py`](FFT.2/main.py) | Gauss ($0.1 \rightarrow 17.24\text{ dB}$, $0.3 \rightarrow 7.57\text{ dB}$, $0.6 \rightarrow 1.26\text{ dB}$) ve İmpuls ($0.33\text{ dB}$) |
| **FFT.3** | **Gürültülü 1B Sinyali Gauss ve Medyan Filtre ile Temizleme** | [`main.py`](FFT.3/main.py) | Gauss gürültüde Gauss filtre (**$15.50\text{ dB}$**), İmpuls gürültüde Medyan filtre (**$27.01\text{ dB}$**) |
| **FFT.4** | **1B DFT ve Sıfırdan Cooley-Tukey Radix-2 FFT + Harmonik Vektörü** | [`main.py`](FFT.4/main.py) | `fft_1d` $0.33\text{ ms}$ vs `dft_1d` $8.19\text{ ms}$ (**$24.7\times$ hızlı**); `\|FFT-np\| = 1.40e-13`, `\|IFFT-x\| = 3.33e-16` |
| **FFT.5** | **50 Hz ($A=12$) + 30 Hz ($A=5$) Toplam Sinyalin DFT Analizi** | [`main.py`](FFT.5/main.py) | $30\text{ Hz} \rightarrow 5.000000$, $50\text{ Hz} \rightarrow 12.000000$; doğrusallık farkı $4.57 \times 10^{-13}$ |
| **FFT.6** | **Eşik Altı Harmonikleri Silen Frekans Uzayı Filtresi** | [`main.py`](FFT.6/main.py) | Eşik $2.0$ ile $4/512$ harmonik tutuldu: **$4.87\text{ dB} \rightarrow 28.83\text{ dB}$ (+23.96 dB SNR)** |
| **FFT.7** | **2 Boyutlu DFT / Kendi 2B FFT ve Harmonik Matris** | [`main.py`](FFT.7/main.py) | $256\times 256$ `fft_2d` ($73.01\text{ ms}$), `max\|fft_2d - np.fft.fft2\| = 1.04e-09`, Log Genlik & Faz |
| **FFT.8** | **Gauss ve Tuz-Biber Gürültüsü — 2B Harmonik Matris Kıyaslaması** | [`main.py`](FFT.8/main.py) | Yüksek frekans ($R>32$) enerjisi: Temiz **%4.51** $\rightarrow$ Gauss **%13.47**, Tuz-Biber **%24.05** |
| **FFT.9** | **Ters 2B DFT (`ifft_2d`) Geri Dönüş, ZNCC ve Benzerlik Metrikleri** | [`main.py`](FFT.9/main.py) | Kayıpsız: **ZNCC = 1.000000**, PSNR = $\infty$; üst %5 harmonik ile **ZNCC = 0.9851** ($26.14\text{ dB}$) |
| **FFT.10** | **2B Frekans Filtreleri (Alçak, Yüksek, Bant Geçiren, Bant Durduran)** | [`main.py`](FFT.10/main.py) | LPF yumuşatma, HPF kenar, BPF doku, BRF periyodik şerit temizleme (**+8.36 dB PSNR**) |

---

## 🚀 Hızlı Çalıştırma

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do
  python3 Hafta_FFT/FFT.$i/main.py
done
```
