"""Copernicus GLO-30 yükseklik modelini (N41 E032 karosu, ~35 MB) indirir.

Dosya depoya eklenmedi; bu betik onu veri/ham/ klasörüne indirir.
"""
import os
import urllib.request
from ortak import ham

AD = 'Copernicus_DSM_COG_10_N41_00_E032_00_DEM'
URL = f'https://copernicus-dem-30m.s3.amazonaws.com/{AD}/{AD}.tif'
hedef = ham(AD + '.tif')
if os.path.exists(hedef):
    print('Zaten var:', hedef)
else:
    print('İndiriliyor:', URL)
    urllib.request.urlretrieve(URL, hedef)
    print('Kaydedildi:', hedef)
