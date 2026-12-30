"""Ağ analizi: OSM yol ağı üzerinden adaylardan hedeflere en kısa yol mesafesi (Dijkstra).

Kaynak: aday sınırına 400 m içindeki yol düğümleri; hedef: hedef alana 300 m içindeki düğümler.
Çıktı : cikti/ulasim.json
"""
import json, math, heapq, numpy as np
from scipy import ndimage as ndi
from ortak import ham, S, W0, N, E, H, W, NIHAI, MERKEZ, MUH_FAK

R = json.load(open('temel.json')); dy, dx = R['dy'], R['dx']
ILK = np.load('teknokent_ilk.npz'); SON = np.load('teknokent_son.npz')

def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    return 6371000 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))

# --- Yol grafı (yaya yolları hariç), en büyük bağlı bileşen
osm = json.load(open(ham('karabuk_osm_ham.json')))
G, XY = {}, {}
HARIC = {'footway', 'path', 'steps', 'cycleway', 'pedestrian', 'bridleway', 'corridor', 'proposed', 'construction'}
for e in osm['elements']:
    t = e.get('tags', {})
    if 'highway' not in t or t['highway'] in HARIC or 'nodes' not in e: continue
    for (n1, p1), (n2, p2) in zip(zip(e['nodes'], e['geometry']), zip(e['nodes'][1:], e['geometry'][1:])):
        XY[n1] = (p1['lat'], p1['lon']); XY[n2] = (p2['lat'], p2['lon'])
        d = hav(XY[n1], XY[n2]); G.setdefault(n1, []).append((n2, d)); G.setdefault(n2, []).append((n1, d))
gorulen, en_buyuk = set(), []
for n in G:
    if n in gorulen: continue
    bil = [n]; gorulen.add(n); yig = [n]
    while yig:
        u = yig.pop()
        for v, _ in G[u]:
            if v not in gorulen: gorulen.add(v); bil.append(v); yig.append(v)
    if len(bil) > len(en_buyuk): en_buyuk = bil
ids = np.array(en_buyuk); xy = np.array([XY[i] for i in ids])
gi = ((N - xy[:, 0]) / (N - S) * H).astype(int).clip(0, H - 1); gj = ((xy[:, 1] - W0) / (E - W0) * W).astype(int).clip(0, W - 1)

def yakin_dugumler(mask, r):
    d = ndi.distance_transform_edt(~mask, sampling=(dy, dx))[gi, gj]
    return {ids[k]: float(d[k]) for k in np.nonzero(d <= r)[0]}

def cok_kaynakli_dijkstra(kaynak):
    dist = dict(kaynak); pq = [(d, u) for u, d in kaynak.items()]; heapq.heapify(pq)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18) or d > 40000: continue
        for v, w in G[u]:
            if d + w < dist.get(v, 1e18): dist[v] = d + w; heapq.heappush(pq, (d + w, v))
    return dist

def nokta(lat, lon):
    m = np.zeros((H, W), bool); m[int((N - lat) / (N - S) * H), int((lon - W0) / (E - W0) * W)] = True; return m

HEDEF = {'Müh. Fak.': nokta(*MUH_FAK), 'Mevcut teknokent': SON['tgb'], 'Kardemir': SON['kardemir'],
         'OSB': SON['osb'], 'Kent merkezi': nokta(*MERKEZ)}
hedef_d = {k: yakin_dugumler(m, 300) for k, m in HEDEF.items()}
out = {}
for ad, (a, i) in NIHAI.items():
    kaynak = yakin_dugumler(ILK['lab' + a] == i, 400); dist = cok_kaynakli_dijkstra(kaynak)
    out[ad] = {'yola_mesafe_m': int(min(kaynak.values()))}
    for k, dn in hedef_d.items():
        out[ad][k] = round(min(dist.get(u, 1e18) + dd for u, dd in dn.items()) / 1000, 1)
    print(ad, out[ad])
json.dump(out, open('ulasim.json', 'w'), ensure_ascii=False, indent=1)
