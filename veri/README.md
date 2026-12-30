# Veri

`ham/` klasöründeki dosyalar ve nasıl elde edildikleri. Web servislerinin çoğu doğrudan indirme sunmadığı için veriler tarayıcı konsolunda çalıştırılan kısa JavaScript sorgularıyla alınmıştır (Aralık 2026).

| Dosya | Kaynak | Nasıl alındı |
|---|---|---|
| `Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif` (depoda yok, ~35 MB) | Copernicus GLO-30 (AWS açık veri) | `src/00_dem_indir.py` indirir |
| `karabuk_osm_ham.json` | OpenStreetMap, Overpass API | Sorgu aşağıda; yollar, binalar, dereler, arazi kullanımı, ormanlar, üniversite, `leisure` |
| `karabuk_katmanlar.json` | Aynı OSM verisi | Tarayıcıda 414×288 ızgaraya çizilip katman başına bit maskesi olarak (gzip + base64) kaydedildi: `bld, water, forest, built, road1-3, uni, agri` |
| `rg_20170930_karabuk_tgb.pdf` | Resmî Gazete 30.09.2017/30196 | resmigazete.gov.tr; ekteki koordinatlar `src/02_teknokent_siniri.py` içine yazıldı |
| `mta_dirifay_32.3_40.85_33.1_41.45_3200x3187.png` | MTA Yer Bilimleri Portalı, katman `mtayb:tdfh_24082026` | WMS GetMap (EPSG:4326); Karabük Fayı geometrisi WMS GetFeatureInfo ile alınıp `src/03_fay_katmani.py` içine yazıldı |
| `teknokent_parsel.json` (**depoda yok**) | TKGM Parsel Sorgu (e-Devlet girişli) | Adayların içindeki 122 noktada sorgulandı. TKGM'nin kullanım koşulları nedeniyle ham veri eklenmedi; özet tablo `sonuclar/parsel_ozet.json` dosyasındadır |
| `teknokent_uydu.json` | Esri World Imagery | Aday çevreleri için z16 karolarından birleştirilmiş JPEG mozaikler (base64) |

## Overpass sorgusu

```
[out:json][timeout:180];
(way["highway"](41.12,32.52,41.28,32.75);
 way["building"](41.12,32.52,41.28,32.75);
 way["waterway"](41.12,32.52,41.28,32.75);
 way["landuse"](41.12,32.52,41.28,32.75);
 way["natural"~"wood|water|scrub"](41.12,32.52,41.28,32.75);
 way["amenity"="university"](41.12,32.52,41.28,32.75);
 way["leisure"](41.12,32.52,41.28,32.75););
out geom;
```

## Kullanım koşulları

OpenStreetMap verisi ODbL lisanslıdır (© OpenStreetMap katkıcıları). Esri ve MTA verileri ilgili kurumların kullanım koşullarına tabidir ve burada yalnızca akademik ders çalışması amacıyla yer almaktadır. TKGM ham verisi depoya eklenmemiştir. MTA verisi bölgesel ölçeklidir ve resmî mühendislik belgesi niteliği taşımaz.
