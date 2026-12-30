"""TKGM parsel analizi ve parsel etkileşim haritası.

Girdi : veri/ham/teknokent_parsel.json – her adayın içinden düzenli aralıklarla seçilen 122 noktada
        TKGM Parsel Sorgu (megsiswebapi, e-Devlet girişli) yanıtları:
        [aday, enlem, boylam, mahalle, ada, parsel, nitelik, alan, geometri]
        veri/ham/teknokent_uydu.json – adayların Esri World Imagery mozaikleri (z16)
Çıktı : cikti/parsel_ozet.json, cikti/sekil_5_parsel_etkilesim.png

NOT: TKGM ham sorgu verisi kullanım koşulları nedeniyle depoya eklenmemiştir. Dosya yoksa bu adım
yalnızca depodaki özet tabloyu (sonuclar/parsel_ozet.json) kullanır ve haritayı yeniden üretmez.
"""
import json, base64, io, collections, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Patch
from matplotlib.lines import Line2D
from PIL import Image
from skimage import measure
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union, transform
from pyproj import Transformer
from ortak import ham, S, W0, N, E, H, W, NIHAI, KOK
import os, shutil, sys

if not os.path.exists(ham('teknokent_parsel.json')):
    shutil.copy(os.path.join(KOK, 'sonuclar', 'parsel_ozet.json'), 'parsel_ozet.json')
    print('TKGM ham verisi depoda yok; özet tablo (sonuclar/parsel_ozet.json) kullanıldı, şekil 5 yeniden üretilmedi.')
    sys.exit(0)

ILK = np.load('teknokent_ilk.npz')
P = json.load(open(ham('teknokent_parsel.json')))
U = {o['name']: o for o in json.load(open(ham('teknokent_uydu.json')))}

def kategori(n):
    n = n.strip()
    if n.startswith('Arsa'): return 'Arsa'
    if n in ('Tarla', 'Bağ', 'Bahçe', 'Orman', 'Mera'): return n
    if any(k in n.lower() for k in ['bina', 'depo', 'ev', 'ofis', 'işyeri']): return 'Yapılı'
    return 'Diğer'

# --- Aday poligonu (metrik projeksiyonda) ile parsellerin kesişim alanları
tr = Transformer.from_crs('EPSG:4326', 'EPSG:5255', always_xy=True).transform
def aday_poligonu(lab, i):
    ps = [Polygon([(W0 + (x - 1) / W * (E - W0), N - (y - 1) / H * (N - S)) for y, x in c]).buffer(0)
          for c in measure.find_contours(np.pad(lab == i, 1).astype(float), .5) if len(c) >= 4]
    return transform(tr, unary_union(ps))

ozet = {}
for ad, (a, i) in NIHAI.items():
    satirlar = [r for r in P if r[0] == ad]; bulunan = [r for r in satirlar if r[4]]
    tekil = {(r[3], r[4], r[5]): r for r in bulunan}
    C = aday_poligonu(ILK['lab' + a], i)
    kes, tarim = collections.Counter(), []
    for r in tekil.values():
        if not r[8]: continue
        g = transform(tr, shape(r[8]).buffer(0)); kes[kategori(r[6])] += g.intersection(C).area
        if kategori(r[6]) in ('Tarla', 'Bağ', 'Bahçe'): tarim.append(g.area)
    ozet[ad] = dict(sorgu=len(satirlar), bulunan=len(bulunan), tekil_parsel=len(tekil),
                    nitelik_sayilari=dict(collections.Counter(r[6].strip() for r in bulunan).most_common()),
                    mahalleler=sorted({r[3] for r in bulunan}), aday_ha=round(C.area / 1e4, 1),
                    kesisim_payi_yuzde={k: round(v / C.area * 100) for k, v in kes.most_common()},
                    tarim_parseli_medyan_ha=round(float(np.median(tarim)) / 1e4, 2) if tarim else None)
    print(ad, ozet[ad])
json.dump(ozet, open('parsel_ozet.json', 'w'), ensure_ascii=False, indent=1)

# --- Parsel etkileşim haritası
tx = lambda lon: (lon + 180) / 360 * 2 ** 16
ty = lambda lat: (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / np.pi) / 2 * 2 ** 16
dec = lambda o: Image.open(io.BytesIO(base64.b64decode(o['data'].split(',')[1])))
RENK = {'Tarla': '#f2c14e', 'Bağ': '#9b5de5', 'Bahçe': '#43aa8b', 'Orman': '#1b5e20', 'Mera': '#b5e48c',
        'Arsa': '#ef476f', 'Yapılı': '#d00000', 'Diğer': '#8d99ae'}
fig, axs = plt.subplots(2, 3, figsize=(21, 14)); axs = axs.ravel()
for ax, (ad, (a, i)) in zip(axs, NIHAI.items()):
    o = U[ad]; im = dec(o); x0, y0 = o['x0'], o['y0']; ax.imshow(im)
    tekil = {}
    for r in P:
        if r[0] == ad and r[8]: tekil.setdefault((r[3], r[4], r[5]), r)
    for r in tekil.values():
        g = r[8]; halkalar = [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
        for h in halkalar:
            ax.add_patch(MP([((tx(p[0]) - x0) * 256, (ty(p[1]) - y0) * 256) for p in h], closed=True,
                            fc=RENK[kategori(r[6])], ec='white', lw=1.2, alpha=.45))
    for cc in measure.find_contours(np.pad(ILK['lab' + a] == i, 1).astype(float), .5):
        la = N - (cc[:, 0] - 1) / H * (N - S); lo = W0 + (cc[:, 1] - 1) / W * (E - W0)
        ax.plot((tx(lo) - x0) * 256, (ty(la) - y0) * 256, c='#00e5ff', lw=2.5)
    for r in P:
        if r[0] == ad: ax.plot((tx(r[2]) - x0) * 256, (ty(r[1]) - y0) * 256, '.', ms=4, c='black' if r[4] else 'red')
    ax.set_xlim(0, im.size[0]); ax.set_ylim(im.size[1], 0); ax.axis('off')
    say = collections.Counter(kategori(r[6]) for r in tekil.values())
    ax.set_title(f'{ad}: {len(tekil)} parsel kesişiyor — ' + ', '.join(f'{k} {v}' for k, v in say.most_common()), fontsize=11.5, weight='bold')
axs[-1].axis('off')
axs[-1].legend(handles=[Patch(fc=c, alpha=.6, label=k) for k, c in RENK.items()] +
               [Line2D([], [], c='#00e5ff', lw=2.5, label='Aday sınırı'), Line2D([], [], marker='.', ls='', c='black', label='Sorgu noktası'),
                Line2D([], [], marker='.', ls='', c='red', label='Parsel bulunamadı')],
               loc='center', fontsize=13, title='TKGM parsel niteliği', title_fontsize=14, frameon=False)
fig.suptitle('Parsel etkileşim haritası – aday alanlarla kesişen TKGM parselleri', fontsize=16, weight='bold', x=.01, ha='left')
plt.tight_layout(); plt.savefig('sekil_5_parsel_etkilesim.png', dpi=75, bbox_inches='tight')
