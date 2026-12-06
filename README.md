# 🔍 Arama Algoritmaları Görselleştirici

**UCS · IDS · BDS · A\* · SMA\* · RBFS** algoritmalarını aynı graf üzerinde adım adım çalıştıran ve
görselleştiren bir masaüstü uygulaması.

> *Yapay Zekâya Giriş — 3. Proje*

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-tkinter-orange)
![Bağımlılık](https://img.shields.io/badge/ek%20k%C3%BCt%C3%BCphane-yok-brightgreen)

![A* adım adım](docs/astar_adim.png)

---

## ✨ Özellikler

- **Altı arama algoritması** aynı başlangıç düğümü, hedef düğüm, bağlantılar ve maliyetler üzerinde çalışır.
- **Adım adım görselleştirme.** Her *düğüm seçimi* ve *genişletme* denemesi sırası korunarak gösterilir.
  İleri/geri gidilebilir, otomatik oynatılabilir ya da adım geçmişinden istenen adıma atlanabilir.
- **Fringe (frontier) listesi** her adımda, algoritmanın kendi seçim ölçütüyle (`g`, `f`, derinlik…) yazılır.
- **Yol, toplam maliyet ve çalışma süresi** algoritma bitince gösterilir. Çözüm yoksa açıkça belirtilir.
- **Toplu karşılaştırma tablosu:** BDS hariç beş algoritmanın sonuçlarını yan yana gösterir.
- Kaynak ve hedef düğüm arayüzden seçilebilir. JSON dosyasıyla **kendi grafınızı** yükleyebilirsiniz.

## 🚀 Kurulum ve çalıştırma

Yalnızca **Python 3.8+** gerekir; tüm bağımlılıklar standart kütüphanededir (tkinter).

```bash
git clone https://github.com/UmitOzteker/arama-algoritmalari-gorsellestirici.git
cd arama-algoritmalari-gorsellestirici
python main.py
```

```bash
python main.py benim_grafim.json        # farklı bir grafla başlat
python -m unittest discover tests       # testleri çalıştır
```

## 🎮 Kullanım

| Kontrol | İşlev |
|---|---|
| **Algoritma / Kaynak / Hedef** | Çalıştırılacak algoritmayı ve uç düğümleri seçer |
| **SMA\* bellek** | SMA\*'ın bellekte tutabileceği en fazla düğüm sayısı |
| **Çalıştır** | Seçilen algoritmayı çalıştırır, ilk adımı gösterir |
| **⏮ Baş · ◀ Önceki · ▶ Oynat · Sonraki ▶ · Son ⏭** | Adımlar arasında gezinme (klavye: `←` `→` `Boşluk`) |
| **Hız** | Otomatik oynatmadaki adım aralığı |
| **Tümünü Çalıştır ve Karşılaştır** | Karşılaştırma tablosunu açar |
| **Graf Yükle…** | JSON biçiminde başka bir graf yükler |

**Renkler:** 🟠 seçilen düğüm · 🔵 incelenen ardıllar · 🟡 fringe'de bekleyen · ⚪ genişletilmiş ·
🟢 bulunan yol · 🟣 BDS'de geri yönlü arama. Kaynak yeşil çerçeveyle, hedef kırmızı çift çerçeveyle gösterilir.

## 🧠 Algoritmalar

| Algoritma | Seçim ölçütü | Fringe gösterimi | Optimal? |
|---|---|---|---|
| **UCS** | en küçük `g(n)` | öncelik kuyruğu, `g` | ✅ |
| **IDS** | derinlik sınırlı DFS, sınır 0, 1, 2… | LIFO yığın, derinlik | ❌ en az kenarlı yolu bulur |
| **BDS** | iki yönlü UCS; küçük `g`'li yön ilerler | **ileri** ve **geri** fringe ayrı ayrı, buluşma maliyeti `μ` | ✅ |
| **A\*** | en küçük `f = g + h` | öncelik kuyruğu, `g / h / f` | ✅ |
| **SMA\*** | en küçük `f`, eşitlikte en derin | OPEN listesi, bellek kullanımı, unutulan ardıllar | ✅ (bellek yeterliyse) |
| **RBFS** | en küçük `f`, `f_limit` aşılınca geri dönüş | özyineleme yığını, `f_limit`, bekleyen alternatifler | ✅ |

**Sezgisel fonksiyon:** A\*, SMA\* ve RBFS aynı `h(n)` fonksiyonunu kullanır: hedefe **kuş uçuşu (Öklid)
mesafe**. Graftaki her kenarın maliyeti, iki ucu arasındaki Öklid mesafesinden küçük değildir. Bu yüzden `h`
hem *kabul edilebilir* hem *tutarlıdır*; graf yüklenirken bu koşul otomatik olarak denetlenir.

**Çalışma süresi:** Süre, görselleştirme kaydı tutulmayan ayrı bir çalıştırmada `time.perf_counter` ile ölçülür.
Animasyon ve kullanıcının adımlar arasında beklediği süre bu ölçüme **dahil değildir**. Süreler mikrosaniye
düzeyinde olduğundan algoritma birkaç kez çalıştırılır ve tek çalıştırmanın ortalaması gösterilir.

## 📊 Örnek sonuçlar (S → T)

![Karşılaştırma tablosu](docs/karsilastirma.png)

| Algoritma | Bulunan yol | Maliyet |
|---|---|---|
| UCS | S → B → F → J → M → T | 103 |
| IDS | S → B → I → L → T | 122 |
| A\* | S → B → F → J → M → T | 103 |
| SMA\* | S → B → F → J → M → T | 103 |
| RBFS | S → B → F → J → M → T | 103 |

IDS en az kenarlı (4 kenar) yolu bulur ama bu yol en ucuz yol değildir. Diğer algoritmalar en ucuz yolu bulur.
SMA\* için bu grafta en az **6** düğümlük bellek gerekir; daha az bellekle çözüm bulunamaz.

## 🖼️ Ekran görüntüleri

| BDS: iki yönlü fringe | SMA\*: bellek sınırı ve unutulan düğümler |
|---|---|
| ![BDS](docs/bds_sonuc.png) | ![SMA*](docs/sma_star_bellek.png) |
| **RBFS: özyineleme yığını ve f_limit** | **A\*: f = g + h ile seçim** |
| ![RBFS](docs/rbfs_yigin.png) | ![A*](docs/astar_adim.png) |

## 📁 Proje yapısı

```
├── main.py                  Giriş noktası
├── data/graph.json          Varsayılan graf (düğümler, kenarlar, maliyetler, kaynak/hedef)
├── search/                  Algoritmalar (arayüzden bağımsız)
│   ├── graph.py             Graph sınıfı ve ortak sezgisel h(n)
│   ├── common.py            Tracer (adım kaydı), biçimleme, yol çıkarma
│   ├── ucs.py               Uniform Cost Search
│   ├── ids.py               Iterative Deepening Search
│   ├── bds.py               Bidirectional Search
│   ├── astar.py             A*
│   ├── sma_star.py          Simplified Memory-Bounded A*
│   ├── rbfs.py              Recursive Best-First Search
│   └── runner.py            Algoritma tablosu ve süre ölçümü
├── gui/                     Grafik arayüz (tkinter)
│   ├── app.py               Ana pencere
│   ├── graph_canvas.py      Graf çizimi
│   ├── compare_window.py    Karşılaştırma tablosu
│   └── theme.py             Renkler
├── tests/                   Birim testleri
└── docs/                    README görselleri
```

Her algoritma aynı imzaya sahiptir: `func(G, kaynak, hedef, tr=None, **kw)`.
`tr` verilirse her seçim ve genişletme adımı kaydedilir; verilmezse algoritma kayıt tutmadan çalışır.
Süre ölçümü bu ikinci modda yapılır.

## 🗺️ Kendi grafınızı kullanma

```json
{
  "source": "S",
  "destination": "T",
  "nodes": { "S": [5, 32], "A": [18, 12], "T": [88, 32] },
  "edges": [["S", "A", 26], ["A", "T", 75]]
}
```

- `nodes`: düğüm adı → `[x, y]` koordinatı. Koordinatlar hem çizimde hem sezgiselde kullanılır.
- `edges`: `[u, v, maliyet]`; kenarlar yönsüzdür.
- Bir kenarın maliyeti uçları arasındaki Öklid mesafesinden küçükse uygulama uyarı verir, çünkü bu durumda
  sezgisel kabul edilebilir olmayabilir.
