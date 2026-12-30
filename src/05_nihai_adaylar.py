"""Nihai adayların özet tablosu: alan, AHP puanı, eğim, teknokente / sanayiye / faya uzaklık (kuş uçuşu).

Uydu görüntüsü ve TKGM kontrolüyle elenen adaylar 06 ve 09c betiklerinde gösterilir.
Çıktı : cikti/nihai_adaylar.json
"""
import json, numpy as np
from scipy import ndimage as ndi
from ortak import NIHAI

R = json.load(open('temel.json')); dy, dx = R['dy'], R['dx']
ILK = np.load('teknokent_ilk.npz'); T = json.load(open('teknokent_ilk.json'))
SON = np.load('teknokent_son.npz')
c = {'1': {x['id']: x for x in T['c1']}, '2': {x['id']: x for x in T['c2']}}
dist = lambda m: ndi.distance_transform_edt(~m, sampling=(dy, dx))
d_tgb, d_fay = dist(SON['tgb']), dist(np.load('fay_izgara.npy'))

out = {}
for ad, (a, i) in NIHAI.items():
    m = ILK['lab' + a] == i; k = c[a][i]
    out[ad] = dict(analiz=a, bolge_id=i, ha=k['ha'], puan=k['puan'], egim=k['egim'], kampus_km=k['kampus_km'],
                   tgb_km=round(float(d_tgb[m].mean()) / 1000, 2), kardemir_km=k['kardemir_km'], osb_km=k['osb_km'],
                   faya_en_yakin_km=round(float(d_fay[m].min()) / 1000, 2), lat=k['lat'], lon=k['lon'])
    print(ad, out[ad])
json.dump(out, open('nihai_adaylar.json', 'w'), ensure_ascii=False, indent=1)
