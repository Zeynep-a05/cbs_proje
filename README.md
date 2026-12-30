# KBÜ Teknokent Gelişme Alanlarının CBS ile Belirlenmesi

Coğrafi Bilgi Sistemlerine Giriş dersi dönem projesi · Zeynep Aydın · Aralık 2026

Karabük Üniversitesi Teknoloji Geliştirme Bölgesi (KBÜ Teknokent) büyümek isterse yeni alanlar nereye eklenmeli? Bu depo, bu soruyu çok kriterli karar analiziyle (AHP + ağırlıklı çakıştırma) yanıtlayan ve sonuçları uydu görüntüsü ile tapu kayıtlarıyla doğrulayan Python kodunu içerir.

![Aday haritası](sonuclar/sekil_1_aday_haritasi.png)

## Konunun kaynağı

Çalışma ilk olarak mühendislik ve teknoloji bölümleri için yeni bir yerleşke önerisi olarak başladı. Mevcut yönetmeliğe göre bu bölümler merkez kampüsten ayrılamadığı için, aynı yöntem ders hocasının önerisiyle teknokentin genişleme alanlarının belirlenmesine uygulandı.

## Sonuç

| Aday | Analiz | Alan | Ort. eğim | Öne çıkan özellik | Değerlendirme |
|---|---|---|---|---|---|
| **T1** | Tematik yerleşke | 29 ha | %9,5 | Kampüs ile Kardemir arasında açık düzlük | **Önerilen** (orman parseli dışarıda, ~2 km bağlantı yolu ile) |
| T4 | Tematik yerleşke | 20 ha | %6 | AHP puanında T1 ile başa baş, Kardemir'e yolla 0,6 km | Güçlü alternatif |
| B2 | Bitişik genişleme | 4,6 ha | %17 | Kampüsün hemen yanı, tüm duyarlılık senaryolarında birinci | Kısa vadeli ek alan |
| T3 | Tematik yerleşke | 78 ha | %7 | OSB'ye yolla 0,2 km | OSB odaklı ikinci yerleşke |
| B1 | Bitişik genişleme | 54 ha | %17 | Kampüse bitişik, eğimli tepeler | Yedek (son hesapta yalnızca ~6 ha'ı aday) |

Mevcut teknokentin 1 km çevresinde uygun boş alan yoktur. Tüm nihai adaylar Karabük Fayı'na en az 4,3 km uzaklıktadır.

Aday sınırları, teknokent sınırı yerine kampüs sınırının kullanıldığı ilk hesaptan (`teknokent_ilk`) gelir. Gerçek teknokent sınırı ve fay bandıyla yapılan son hesapta (`teknokent_son`) B2, T1, T3 ve T4 yeniden aday çıkmış, B1'in ise yalnızca yaklaşık 6 ha'ı aday kalmıştır.

## Veri seti

Hazır bir veri seti yerine, çalışma alanı için altı açık ve resmî kaynak birleştirildi (ayrıntılar: [veri/README.md](veri/README.md)):

| Veri | Kaynak | Kullanım |
|---|---|---|
| Sayısal yükseklik modeli (30 m) | Copernicus GLO-30 | Eğim |
| Yollar, binalar, dereler, orman, arazi kullanımı, Kardemir ve OSB | OpenStreetMap (Overpass API) | Kısıtlar, uzaklıklar, yol ağı |
| Mevcut teknokent sınırı (35 köşe noktası) | Resmî Gazete 30.09.2017/30196, BKK 2017/10807 eki | Referans alan |
| Diri faylar | MTA Türkiye Diri Fay Haritası 2026 | Fay kaçınma bandı |
| Parsel nitelikleri | TKGM Parsel Sorgu | Doğrulama (depoda yalnızca özet tablo var, aşağıya bakın) |
| Uydu görüntüleri | Esri World Imagery | Görsel doğrulama |

> **TKGM verisi hakkında:** Adaylardaki 122 noktanın parsel sorgusu TKGM Parsel Sorgu uygulamasıyla (e-Devlet girişli) yapılmıştır. Ham sorgu sonuçları (ada/parsel numaraları ve parsel sınırları) TKGM'nin kullanım koşulları nedeniyle depoya eklenmemiştir; yalnızca analizde kullanılan özet tablo `sonuclar/parsel_ozet.json` olarak yer almaktadır. `06_parsel_analizi.py` ham veri yoksa bu özeti kullanır.

Çalışma alanı: 41,12–41,28° K, 32,52–32,75° D (yaklaşık 15×15 km), 2 açı saniyesi ızgara (yaklaşık 47×62 m hücre).

## Yöntem

1. **Kısıt analizi:** Eğim > %25, derelere < 100 m, orman, yapılaşmış alanlar (binalara < 50 m), sanayi alanları, mevcut teknokent ve Karabük Fayı'nın 500 m çevresi elenir (toplam alanın yaklaşık %64'ü).
2. **AHP ile ağırlıklandırma** (Saaty özvektör yöntemi):
   - Analiz 1 – bitişik genişleme: teknokente yakınlık %45,5, eğim %26,3, yol %14,1, arazi %14,1 (CR = 0,004)
   - Analiz 2 – malzeme/demir-çelik Ar-Ge yerleşkesi: sanayiye yakınlık %27,6, eğim %27,6, üniversiteye yakınlık %15,6, yol %14,5, arazi %8,0, merkez %6,8 (CR = 0,005)
3. **Ağırlıklı çakıştırma** ile uygunluk haritası; en uygun dilimdeki bitişik bölgeler aday olur (Analiz 1 ≥ 3 ha, Analiz 2 ≥ 5 ha).
4. **Doğrulama:** Adaylar Esri uydu görüntüsü üzerinde incelendi; kalanlar 122 noktada TKGM Parsel Sorgu ile kontrol edildi. Ev, sera, fabrika veya imarlı arsa olan adaylar elendi.
5. **Ek analizler:** Parsel etkileşimi (kesişim alanları), OSM yol ağı üzerinde Dijkstra ile yol mesafeleri, ağırlıkları ±%20 değiştiren duyarlılık analizi.

## Çalıştırma

```bash
pip install -r requirements.txt
bash calistir.sh          # yükseklik modelini indirir ve tüm adımları sırayla çalıştırır
```

Ara çıktılar `cikti/`, şekiller ve QGIS katmanları `sonuclar/` klasörüne yazılır. Adımlar tek tek de çalıştırılabilir (`python src/04_teknokent_analizi.py` gibi); sıra önemlidir.

| Betik | İşlev |
|---|---|
| `00_dem_indir.py` | Copernicus yükseklik modelini indirir |
| `01_temel_katmanlar.py` | Eğim, uzaklıklar, ortak kısıtlar ve kriter puanları |
| `02_teknokent_siniri.py` | Resmî Gazete koordinatlarını ITRF96 TM33'ten WGS84'e dönüştürür |
| `03_fay_katmani.py` | MTA diri fay katmanını ızgaraya işler |
| `04_teknokent_analizi.py` | AHP, ağırlıklı çakıştırma ve aday çıkarımı (iki analiz) |
| `05_nihai_adaylar.py` | Nihai adayların özet tablosu |
| `06_parsel_analizi.py` | TKGM parsel özeti (ham veri yoksa depodaki özeti kullanır) |
| `07_ulasim.py` | Yol ağı üzerinden mesafeler (ağ analizi) |
| `08_duyarlilik.py` | AHP duyarlılık analizi |
| `09a/b/c_*.py` | Aday, kriter, uygunluk ve uydu doğrulama haritaları |
| `10_qgis_paketi.py` | QGIS'te açılabilen GeoJSON ve GeoTIFF katmanları |

`sonuclar/qgis/` klasöründeki dosyalar QGIS'e sürükle-bırak ile açılabilir (EPSG:4326).

## Şekiller

| | |
|---|---|
| ![Kriterler](sonuclar/sekil_2_kriter_haritalari.png) | ![Uygunluk](sonuclar/sekil_3_uygunluk_haritalari.png) |
| ![Uydu doğrulama](sonuclar/sekil_4_uydu_dogrulama.png) | ![Duyarlılık](sonuclar/sekil_6_duyarlilik.png) |

### Parsel özeti (TKGM)

| Aday | Sorgu noktası | Farklı parsel | Nitelikler | Tarım parseli medyanı |
|---|---|---|---|---|
| T1 | 25 | 17 | Tarla 16, Orman 6, Arsa 2 | 1,1 ha |
| T4 | 18 | 15 | Bahçe 8, Tarla 5, Ham toprak 1, Demiryolu 1 | 0,2 ha |
| T3 | 17 | 14 | Tarla 10, Bağ 4 | 0,4 ha |
| B1 | 19 | 19 | Tarla 17, Orman 1, Mera 1 | 1,3 ha |
| B2 | 16 | 12 | Tarla 16 | 0,5 ha |

T1'in yaklaşık %24'ü orman niteliğindeki bir parselin içindedir; elenen T2'nin parselleri depo, ofis ve idari bina olarak kayıtlıdır.

## Sınırlılıklar

- Yükseklik modeli bir yüzey modelidir (DSM); bina ve ağaçlar nedeniyle eğimler biraz yüksek çıkabilir.
- OpenStreetMap eksiktir (bazı binalar, ormanlar, tarım alanları); bu nedenle uydu ve parsel doğrulaması yapıldı.
- Parsel bilgileri örneklemeye dayanır; malik bilgisi kamuya açık değildir. TKGM ham verisi depoda yer almaz.
- AHP ağırlıkları özneldir; duyarlılık analizi T1 ile T4'ün başa baş olduğunu göstermiştir.
- Fay kaçınma bandı (500 m) varsayımdır; MTA verisi bölgesel ölçeklidir.
- Bu çalışma bir ön fizibilite çalışmasıdır; kesin karar için imar planı, jeoteknik etüt ve Bakanlık süreci gerekir.

## Kaynaklar

- Resmî Gazete, 30.09.2017, sayı 30196 – BKK 2017/10807
- Elmacı, H. vd. (2026). *Türkiye Diri Fay Haritası*. MTA Özel Yayın Serisi-60.
- Copernicus DEM GLO-30, Avrupa Uzay Ajansı
- © OpenStreetMap katkıcıları (ODbL)
- TKGM Parsel Sorgu Uygulaması; Esri World Imagery
- Saaty, T. L. (1980). *The Analytic Hierarchy Process*. McGraw-Hill.
