"""QGIS'te açılabilen katmanlar (WGS84 / EPSG:4326).
Çıktı : cikti/qgis/ (GeoJSON + GeoTIFF)
"""
import os, json, shutil, numpy as np, rasterio
from rasterio.transform import from_bounds
from skimage import measure
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union
from ortak import ham, S, W0, N, E, H, W, NIHAI, ELENEN_ORNEK

os.makedirs('qgis', exist_ok=True)
ILK = np.load('teknokent_ilk.npz'); T = json.load(open('teknokent_ilk.json')); SON = np.load('teknokent_son.npz')
c = {'1': {x['id']: x for x in T['c1']}, '2': {x['id']: x for x in T['c2']}}
nihai = json.load(open('nihai_adaylar.json')); ul = json.load(open('ulasim.json')); pz = json.load(open('parsel_ozet.json'))

def poligon(lab, i):
    ps = [Polygon([(round(W0 + (x - 1) / W * (E - W0), 6), round(N - (y - 1) / H * (N - S), 6)) for y, x in cc]).buffer(0)
          for cc in measure.find_contours(np.pad(lab == i, 1).astype(float), .5) if len(cc) >= 4]
    return mapping(unary_union(ps))

durum = {'T1': ('önerilen', ''), 'B3': ('elendi', 'İnce şerit, ağaçlık (uydu)'), 'T2': ('elendi', 'Mevcut depo/ofis binaları (TKGM)')}
ozellikler = []
for ad, (a, i) in {**NIHAI, **ELENEN_ORNEK}.items():
    k = c[a][i]; st, neden = durum.get(ad, ('nihai aday', ''))
    p = dict(aday=ad, analiz=f'Analiz {a}', durum=st, gerekce=neden, alan_ha=k['ha'], ahp_puani=k['puan'],
             ort_egim_yuzde=k['egim'], kardemir_km=k['kardemir_km'], osb_km=k['osb_km'])
    if ad in nihai: p.update(teknokent_km=nihai[ad]['tgb_km'], faya_en_yakin_km=nihai[ad]['faya_en_yakin_km'])
    if ad in ul: p.update({'yol_' + h.replace(' ', '_').replace('.', '') + '_km': v for h, v in ul[ad].items() if h != 'yola_mesafe_m'})
    if ad in pz: p.update(sorgulanan_parsel=pz[ad]['tekil_parsel'], tarim_parseli_medyan_ha=pz[ad]['tarim_parseli_medyan_ha'],
                          **{'pay_' + n: v for n, v in pz[ad]['kesisim_payi_yuzde'].items()})
    ozellikler.append(dict(type='Feature', properties=p, geometry=poligon(ILK['lab' + a], i)))
json.dump(dict(type='FeatureCollection', features=ozellikler), open('qgis/teknokent_adaylar.geojson', 'w'), ensure_ascii=False)

if os.path.exists(ham('teknokent_parsel.json')):  # TKGM ham verisi depoda yok (bkz. veri/README.md)
  P = json.load(open(ham('teknokent_parsel.json')))
  json.dump(dict(type='FeatureCollection', features=[dict(type='Feature', properties=dict(
      aday=r[0], mahalle=r[3], ada=r[4], parsel=r[5], nitelik=r[6], alan_m2=r[7] if r[4] else None),
      geometry=dict(type='Point', coordinates=[r[2], r[1]])) for r in P]), open('qgis/tkgm_sorgu_noktalari.geojson', 'w'), ensure_ascii=False)
  tekil = {}
  for r in P:
      if r[8]: tekil[(r[3], r[4], r[5])] = dict(type='Feature', properties=dict(aday=r[0], mahalle=r[3], ada=r[4], parsel=r[5],
                                                                               nitelik=r[6], alan_m2=r[7]), geometry=r[8])
  json.dump(dict(type='FeatureCollection', features=list(tekil.values())), open('qgis/tkgm_parseller.geojson', 'w'), ensure_ascii=False)

tr = from_bounds(W0, S, E, N, W, H)
for ad, dizi in [('uygunluk_analiz1_bitisik_2km.tif', SON['suit1']), ('uygunluk_analiz2_tematik.tif', SON['suit2'])]:
    with rasterio.open('qgis/' + ad, 'w', driver='GTiff', height=H, width=W, count=1, dtype='float32',
                       crs='EPSG:4326', transform=tr, nodata=-9999) as d:
        d.write(np.nan_to_num(dizi, nan=-9999).astype('float32'), 1)
for f in ['mevcut_teknokent.geojson', 'karabuk_fayi.geojson']: shutil.copy(f, 'qgis/' + f)
print('QGIS katmanları:', sorted(os.listdir('qgis')))
