# Ödev 9.2: LBP (Local Binary Patterns - Yerel İkili Örüntüler) Öznitelik Çıkarımı

Bu çalışmada, mikro-doku (micro-texture) analizi ve yüz/nesne tanımada yaygın olarak kullanılan **LBP (Local Binary Patterns)** öznitelik çıkarıcısı sıfırdan gerçeklenmiş; temel 8-komşulu LBP resmi, **Uniform LBP ($\text{LBP}^{u2}_{8,1}$)** haritası ve $4 \times 4$ uzamsal ızgara histogram vektörü üretilmiştir.

---

## 1. Matematiksel Model

Merkez piksel $(x_c, y_c)$ ve çevresindeki $P=8$ komşu ($R=1$ yarıçap) için her komşu $g_p$, merkez parlaklık $g_c$ ile eşiklenir:
$$\text{LBP}_{P, R}(x_c, y_c) = \sum_{p=0}^{P-1} s(g_p - g_c) \cdot 2^p, \qquad s(z) = \begin{cases} 1, & z \ge 0 \\ 0, & z < 0 \end{cases}$$

### 1.1. Tekdüze (Uniform) LBP ($\text{LBP}^{u2}_{8,1}$)
8-bitlik dairesel bit dizisinde $0 \rightarrow 1$ veya $1 \rightarrow 0$ geçiş sayısı $U(\text{LBP}) \le 2$ olan örüntüler **uniform** kabul edilir (kenar, köşe, düz alan, parlak nokta gibi temel yapılar). $256$ olası desenin $58$'i uniformdur; kalan $198$ karmaşık desen tek bir $58.$ seleye toplanarak **59-seleli** kompakt öznitelik vektörü elde edilir.

---

## 2. Deneysel Sonuçlar ($384 \times 288$ px)

| Parametre / Metrik | Ölçülen Değer |
| :--- | :---: |
| **Temel LBP ($P=8, R=1$) Süresi** | **$0.86\text{ ms}$** |
| **Uniform LBP (59 Sele) Dönüşüm Süresi** | **$0.34\text{ ms}$** |
| **Uniform Örüntü Kapsama Oranı ($U \le 2$)** | **%79.43** |
| **$4 \times 4$ Uzamsal Izgara Öznitelik Vektörü** | **$944\text{ boyut}$** ($16 \times 59$) |
| **Monotonik Işık Değişimi ($0.7I + 30$) Uyumu** | **%85.69** *(uint8 yuvarlama kaynaklı sınır kaybı hariç tamamen değişmez)* |

---

## 3. Çıktılar

* `cikti/lbp_oznitelik_resmi.png`: 8-bit temel LBP öznitelik görüntüsü.
* `cikti/lbp_uniform_renkli.png`: 59-seleli Uniform LBP haritası (`COLORMAP_INFERNO`).
* `cikti/lbp_analiz_paneli.png`: Orijinal, temel LBP, Uniform LBP ve 59-seleli histogram paneli.
* `cikti/lbp_raporu.txt`: Sayısal analiz ve performans raporu.
