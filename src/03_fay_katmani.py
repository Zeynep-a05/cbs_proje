"""Diri fay katmanı: MTA Türkiye Diri Fay Haritası (2026), Yer Bilimleri Portalı WMS katmanı
mtayb:tdfh_24082026.

- veri/ham/mta_dirifay_...png : WMS GetMap görüntüsü (EPSG:4326, 32.30–33.10 D, 40.85–41.45 K)
- Karabük Fayı'nın vektör geometrisi ve öznitelikleri WMS GetFeatureInfo ile alınmıştır (aşağıda).
Çıktı : cikti/fay_izgara.npy, cikti/karabuk_fayi.geojson
"""
import json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from ortak import ham, S, W0, N, E, H, W

R = json.load(open('temel.json')); dy, dx, ha = R['dy'], R['dx'], R['cell_ha']

# WMS görüntüsündeki fay pikselleri -> analiz ızgarası
im = np.asarray(Image.open(ham('mta_dirifay_32.3_40.85_33.1_41.45_3200x3187.png')).convert('RGBA'))
fm = (im[..., 3] > 0) & (abs(im[..., 0].astype(int) - 128) < 30) & (im[..., 1] < 60) & (abs(im[..., 2].astype(int) - 128) < 30)
ys, xs = np.nonzero(fm); RS, RN, RW, RE = 40.85, 41.45, 32.30, 33.10
lat = RN - (ys + .5) / fm.shape[0] * (RN - RS); lon = RW + (xs + .5) / fm.shape[1] * (RE - RW)
gi = ((N - lat) / (N - S) * H).astype(int); gj = ((lon - W0) / (E - W0) * W).astype(int)
ok = (gi >= 0) & (gi < H) & (gj >= 0) & (gj < W)
fault = np.zeros((H, W), bool); fault[gi[ok], gj[ok]] = True
np.save('fay_izgara.npy', fault)
d_f = ndi.distance_transform_edt(~fault, sampling=(dy, dx))
print('fay hücresi', fault.sum(), '; 500 m bant', round((d_f < 500).sum() * ha), 'ha')

# GetFeatureInfo ile alınan vektör geometri (fay_no 141)
co = [[32.625, 41.2449], [32.6236, 41.2443], [32.6169, 41.2391], [32.6155, 41.237], [32.6133, 41.2324],
      [32.6124, 41.2314], [32.6108, 41.2297], [32.6075, 41.2277], [32.6051, 41.2258], [32.6034, 41.2231],
      [32.6016, 41.2195], [32.5993, 41.2168], [32.5927, 41.2116], [32.5921, 41.2106], [32.5913, 41.2082],
      [32.5906, 41.2069], [32.5851, 41.1999], [32.5828, 41.1965], [32.5807, 41.1912], [32.5788, 41.1873],
      [32.5756, 41.1839], [32.5739, 41.1776], [32.5725, 41.1756], [32.5687, 41.1728], [32.5671, 41.1702],
      [32.5659, 41.1689], [32.5643, 41.1677], [32.55, 41.1602], [32.5458, 41.1573], [32.544, 41.1555],
      [32.5413, 41.1516], [32.538, 41.1463], [32.5323, 41.1386], [32.5308, 41.1353], [32.5302, 41.1305],
      [32.5291, 41.1287], [32.5249, 41.125]]
json.dump(dict(type='FeatureCollection', features=[dict(type='Feature', properties=dict(
    fay_adi='KARABÜK FAYI', fay_tipi='3 (Kuvaterner fayı)', uzunluk_km=30, genel_dogrultu='K30D',
    kaynak='MTA Türkiye Diri Fay Haritası 2026'), geometry=dict(type='LineString', coordinates=co))]),
    open('karabuk_fayi.geojson', 'w'), ensure_ascii=False)
