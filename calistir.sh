#!/usr/bin/env bash
# Tüm analizi baştan sona çalıştırır. Çıktılar cikti/ klasörüne, şekiller ayrıca sonuclar/ klasörüne yazılır.
set -e
cd "$(dirname "$0")"
for s in 00_dem_indir 01_temel_katmanlar 02_teknokent_siniri 03_fay_katmani 04_teknokent_analizi \
         05_nihai_adaylar 06_parsel_analizi 07_ulasim 08_duyarlilik \
         09a_aday_haritasi 09b_uygunluk_kriter 09c_uydu_dogrulama 10_qgis_paketi; do
  echo "=== $s"
  python src/$s.py
done
mkdir -p sonuclar
cp cikti/sekil_*.png sonuclar/
cp cikti/nihai_adaylar.json cikti/parsel_ozet.json cikti/ulasim.json cikti/duyarlilik.json sonuclar/
rm -rf sonuclar/qgis && cp -r cikti/qgis sonuclar/qgis
echo "Bitti. Şekiller: sonuclar/"
