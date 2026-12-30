"""İki teknokent analizi: AHP ağırlıklandırma + ağırlıklı çakıştırma + aday bölge çıkarımı.

Analiz 1 – Bitişik genişleme: mevcut teknokente yakın alanlar (kriterler: yakınlık, eğim, yol, arazi)
Analiz 2 – Tematik malzeme/demir-çelik Ar-Ge yerleşkesi (kriterler: sanayiye yakınlık, eğim,
           üniversiteye yakınlık, yol, arazi, merkez)

Üç çalıştırma yapılır:
  ilk     : teknokent sınırı henüz bilinmezken kampüs sınırı vekil alındı, Analiz 1 yarıçapı 1 km.
            Nihai aday poligonları ve rapordaki aday numaraları bu çalıştırmadandır.
  son_1km : gerçek teknokent sınırı + diri fay 500 m bandı, Analiz 1 yarıçapı 1 km
  son     : gerçek teknokent sınırı + diri fay 500 m bandı, Analiz 1 yarıçapı 2 km
Çıktı : cikti/teknokent_{ilk,son_1km,son}.npz/.json
"""
import json, numpy as np
from scipy import ndimage as ndi
from matplotlib.path import Path
from ortak import ham, S, W0, N, E, H, W

D = np.load('temel.npz'); R = json.load(open('temel.json'))
dy, dx, ha = R['dy'], R['dx'], R['cell_ha']
slope, cons, uni = D['slope'], D['constraint'], D['uni']
lin = lambda x, g, b: np.clip((b - x) / (b - g), 0, 1)
dist = lambda m: ndi.distance_transform_edt(~m, sampling=(dy, dx))

# --- Sanayi alanları (OSM landuse=industrial): Kardemir, OSB ve tümü
osm = json.load(open(ham('karabuk_osm_ham.json')))
yy, xx = np.mgrid[0:H, 0:W]; lat = N - (yy + .5) / H * (N - S); lon = W0 + (xx + .5) / W * (E - W0)
pts = np.c_[lon.ravel(), lat.ravel()]
def poly_mask(names):
    m = np.zeros(H * W, bool)
    for e in osm['elements']:
        t = e.get('tags', {})
        if t.get('landuse') == 'industrial' and any(n in t.get('name', '') for n in names) and e.get('geometry'):
            m |= Path([(p['lon'], p['lat']) for p in e['geometry']]).contains_points(pts)
    return m.reshape(H, W)
kardemir, osb = poly_mask(['Kardemir']), poly_mask(['Organize Sanayi'])
industrial_all = np.zeros((H, W), bool)
for e in osm['elements']:
    t = e.get('tags', {})
    if t.get('landuse') == 'industrial' and e.get('geometry') and len(e['geometry']) > 3:
        industrial_all |= Path([(p['lon'], p['lat']) for p in e['geometry']]).contains_points(pts).reshape(H, W)

# --- Mevcut teknokent ve fay
tgbp = json.load(open('mevcut_teknokent.geojson'))['features'][0]['geometry']['coordinates'][0]
tgb = Path(tgbp).contains_points(pts).reshape(H, W)
if tgb.sum() == 0:  # 1,5 ha < bir hücre olabilir: merkez hücresini işaretle
    cy, cx = np.mean([p[1] for p in tgbp]), np.mean([p[0] for p in tgbp])
    tgb[int((N - cy) / (N - S) * H), int((cx - W0) / (E - W0) * W)] = True
fay = np.load('fay_izgara.npy')

d_ind, d_cam, d_tgb = dist(kardemir | osb), dist(uni), dist(tgb)
d_kar, d_osb = dist(kardemir), dist(osb)
s_slope, s_road, s_center, s_land, s_campus = D['s_slope'], D['s_road'], D['s_center'], D['s_land'], D['s_campus']


def ahp(M):
    """Saaty özvektör yöntemi: ağırlıklar ve tutarlılık oranı (CR)."""
    M = np.array(M, float); v, V = np.linalg.eig(M); k = np.argmax(v.real); w = np.abs(V[:, k].real); w /= w.sum()
    n = len(M); ri = {3: .58, 4: .9, 5: 1.12, 6: 1.24}[n]
    return w, ((v[k].real - n) / (n - 1)) / ri


def regions(suit, minha, pct):
    """Uygunluğu en yüksek %(100-pct) dilimdeki, minha'dan büyük bitişik bölgeler."""
    thr = np.nanpercentile(suit, pct); lab, n = ndi.label(np.nan_to_num(suit) >= thr, structure=np.ones((3, 3)))
    out = []
    for i in range(1, n + 1):
        m = lab == i; a = m.sum() * ha
        if a < minha: continue
        y, x = np.nonzero(m)
        out.append(dict(id=i, ha=round(a, 1), puan=round(float(np.nanmean(suit[m])), 3), egim=round(float(slope[m].mean()), 1),
                        kampus_km=round(float(d_cam[m].mean()) / 1000, 2), tgb_km=round(float(d_tgb[m].mean()) / 1000, 2),
                        sanayi_km=round(float(d_ind[m].mean()) / 1000, 2), kardemir_km=round(float(d_kar[m].mean()) / 1000, 2),
                        osb_km=round(float(d_osb[m].mean()) / 1000, 2),
                        lat=round(N - (y.mean() + .5) / H * (N - S), 5), lon=round(W0 + (x.mean() + .5) / W * (E - W0), 5)))
    out.sort(key=lambda c: -c['puan']); return lab, out


# AHP ikili karşılaştırma matrisleri (Saaty 1–9 ölçeği)
# Analiz 1 sırası: teknokente yakınlık, eğim, yol, arazi
M1 = [[1, 2, 3, 3], [1/2, 1, 2, 2], [1/3, 1/2, 1, 1], [1/3, 1/2, 1, 1]]
# Analiz 2 sırası: sanayiye yakınlık, eğim, üniversiteye yakınlık, yol, arazi, merkez
M2 = [[1, 1, 2, 2, 3, 4], [1, 1, 2, 2, 3, 4], [1/2, 1/2, 1, 1, 2, 3], [1/2, 1/2, 1, 1, 2, 2],
      [1/3, 1/3, 1/2, 1/2, 1, 1], [1/4, 1/4, 1/3, 1/2, 1, 1]]
w1, cr1 = ahp(M1); w2, cr2 = ahp(M2)
s_ind = lin(d_ind, 500, 6000)


def calistir(ad, referans, yaricap, fay_bandi):
    ref_d = d_cam if referans == 'kampus' else d_tgb
    cons2 = cons | industrial_all
    if referans == 'tgb': cons2 = cons2 | tgb
    if fay_bandi: cons2 = cons2 | (dist(fay) < 500)
    # Analiz 1
    score1 = w1[0] * lin(ref_d, 0, yaricap) + w1[1] * s_slope + w1[2] * s_road + w1[3] * s_land
    dis = cons2 | (ref_d > yaricap) | ((ref_d == 0) if referans == 'kampus' else False)
    suit1 = np.where(dis, np.nan, score1)
    lab1, c1 = regions(suit1, 3, 50)
    # Analiz 2
    score2 = w2[0] * s_ind + w2[1] * s_slope + w2[2] * s_campus + w2[3] * s_road + w2[4] * s_land + w2[5] * s_center
    suit2 = np.where(cons2, np.nan, score2)
    lab2, c2 = regions(suit2, 5, 95)
    np.savez(f'teknokent_{ad}.npz', tgb=tgb, suit1=suit1, suit2=suit2, lab1=lab1, lab2=lab2,
             kardemir=kardemir, osb=osb, industrial=industrial_all)
    json.dump(dict(w1=w1.tolist(), cr1=cr1, w2=w2.tolist(), cr2=cr2, c1=c1, c2=c2),
              open(f'teknokent_{ad}.json', 'w'), ensure_ascii=False, indent=1)
    print(f'[{ad}] Analiz 1: {len(c1)} aday | Analiz 2: {len(c2)} aday')


print('Analiz 1 ağırlıkları %', np.round(w1 * 100, 1), 'CR =', round(cr1, 3))
print('Analiz 2 ağırlıkları %', np.round(w2 * 100, 1), 'CR =', round(cr2, 3))
calistir('ilk', 'kampus', 1000, False)
calistir('son_1km', 'tgb', 1000, True)
calistir('son', 'tgb', 2000, True)
