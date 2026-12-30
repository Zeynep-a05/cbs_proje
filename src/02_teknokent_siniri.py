"""Mevcut teknokent sınırı: Resmî Gazete 30.09.2017/30196, BKK 2017/10807 ekindeki 35 köşe noktası.

Koordinatlar ITRF96, 3 derecelik TM, orta meridyen 33 (EPSG:5255) sisteminde (Sağa, Yukarı)
olarak okunmuş ve WGS84'e dönüştürülmüştür. Alan kontrolü: resmî alan 15.023,20 m².
Çıktı : cikti/mevcut_teknokent.geojson
"""
import json
from pyproj import Transformer

# (Yukarı, Sağa) – kararın ekindeki sırayla
P = [(471087.49, 4564428.42), (471171.84, 4564404.89), (471243.53, 4564386.71), (471271.10, 4564374.63),
     (471270.99, 4564370.93), (471271.01, 4564370.55), (471271.09, 4564370.18), (471271.22, 4564369.82),
     (471271.41, 4564369.49), (471271.65, 4564369.19), (471271.94, 4564368.93), (471272.26, 4564368.72),
     (471272.61, 4564368.57), (471274.48, 4564367.89), (471277.91, 4564366.34), (471281.23, 4564364.53),
     (471284.39, 4564362.48), (471287.39, 4564360.20), (471290.22, 4564357.70), (471292.84, 4564354.99),
     (471295.25, 4564352.09), (471323.99, 4564317.23), (471326.14, 4564313.53), (471276.42, 4564290.16),
     (471195.19, 4564355.03), (471172.74, 4564367.16), (471147.89, 4564359.22), (471148.41, 4564352.44),
     (471149.04, 4564344.21), (471138.44, 4564343.66), (471104.02, 4564342.09), (471093.71, 4564342.56),
     (471068.48, 4564342.17), (471067.64, 4564355.99), (471072.05, 4564374.21)]
from ortak import CIKTI  # noqa: E402  (çalışma klasörünü cikti/ yapar)

alan = 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))))
print(f'Koordinatlardan hesaplanan alan: {alan:,.2f} m² (resmî: 15.023,20 m²)')

t = Transformer.from_crs('EPSG:5255', 'EPSG:4326', always_xy=True)
ll = [t.transform(y, x) for y, x in P]
geo = dict(type='FeatureCollection', features=[dict(
    type='Feature', properties=dict(ad='KBÜ Teknoloji Geliştirme Bölgesi (BKK 2017/10807)', alan_m2=15023.2),
    geometry=dict(type='Polygon', coordinates=[[[round(a, 7), round(b, 7)] for a, b in ll + [ll[0]]]]))])
json.dump(geo, open('mevcut_teknokent.geojson', 'w'), ensure_ascii=False)
print('Merkez:', round(sum(p[1] for p in ll) / len(ll), 5), round(sum(p[0] for p in ll) / len(ll), 5))
