"""AHP duyarlılık analizi: her ağırlık tek tek ±%20 değiştirilip yeniden normalize edilir,
ayrıca eşit ağırlık senaryosu denenir; nihai adayların ortalama puanı ve sıralaması karşılaştırılır.
Çıktı : cikti/duyarlilik.json, cikti/sekil_6_duyarlilik.png
"""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
from ortak import NIHAI

D = np.load('temel.npz'); R = json.load(open('temel.json')); dy, dx = R['dy'], R['dx']
ILK = np.load('teknokent_ilk.npz'); SON = np.load('teknokent_son.npz'); T = json.load(open('teknokent_son.json'))
dist = lambda m: ndi.distance_transform_edt(~m, sampling=(dy, dx)); lin = lambda x, g, b: np.clip((b - x) / (b - g), 0, 1)

K2 = [lin(dist(SON['kardemir'] | SON['osb']), 500, 6000), D['s_slope'], D['s_campus'], D['s_road'], D['s_land'], D['s_center']]
A2 = ['Sanayi', 'Eğim', 'Üniversite', 'Yol', 'Arazi', 'Merkez']
K1 = [lin(dist(SON['tgb']), 0, 2000), D['s_slope'], D['s_road'], D['s_land']]
A1 = ['Teknokente yakınlık', 'Eğim', 'Yol', 'Arazi']
m1 = {k: ILK['lab1'] == i for k, (a, i) in NIHAI.items() if a == '1'}
m2 = {k: ILK['lab2'] == i for k, (a, i) in NIHAI.items() if a == '2'}

def senaryolar(w0, adlar):
    s = [('Temel', w0)]
    for k, n in enumerate(adlar):
        for f, e in [(1.2, '+%20'), (0.8, '−%20')]:
            w = w0.copy(); w[k] *= f; s.append((f'{n} {e}', w / w.sum()))
    return s + [('Eşit ağırlık', np.ones(len(w0)) / len(w0))]

def calistir(K, w0, adlar, maskeler):
    satir, birinci = [], {k: 0 for k in maskeler}
    for ad, w in senaryolar(np.array(w0), adlar):
        sc = sum(wi * k for wi, k in zip(w, K)); v = {k: float(sc[m].mean()) for k, m in maskeler.items()}
        en = max(v, key=v.get); birinci[en] += 1; satir.append((ad, {k: round(x, 3) for k, x in v.items()}, en))
    return satir, birinci

r1, b1 = calistir(K1, T['w1'], A1, m1); r2, b2 = calistir(K2, T['w2'], A2, m2)
print('Analiz 1 birincilik:', b1, '| Analiz 2 birincilik:', b2)
json.dump(dict(a1=r1, a1_birinci=b1, a2=r2, a2_birinci=b2), open('duyarlilik.json', 'w'), ensure_ascii=False, indent=1)

fig, ax = plt.subplots(figsize=(10, 7.2)); renk = {'T1': '#1a7f37', 'T4': '#e36209', 'T3': '#6e7781'}
for y, r in enumerate(r2[::-1]):
    v = sorted(r[1].values()); ax.plot([v[0], v[-1]], [y, y], c='#d0d7de', lw=1, zorder=1)
for k in ['T1', 'T4', 'T3']:
    ax.scatter([r[1][k] for r in r2][::-1], range(len(r2)), s=70, c=renk[k], label=k, zorder=3, edgecolor='white')
ax.set_yticks(range(len(r2))); ax.set_yticklabels([r[0] for r in r2][::-1]); ax.set_xlim(.795, .9)
ax.set_xlabel('Aday alan içindeki ortalama uygunluk puanı')
ax.set_title('Analiz 2 duyarlılık: T1 ve T4 tüm senaryolarda başa baş, T3 hep geride', loc='left', fontsize=12.5, weight='bold')
ax.legend(loc='upper left', framealpha=.95); ax.grid(axis='x', alpha=.3); ax.spines[['top', 'right']].set_visible(False)
ax.text(0, -.11, f"Birinci gelme sayısı ({len(r2)} senaryo): T4 {b2['T4']}, T1 {b2['T1']}, T3 {b2['T3']}. "
        'Her ağırlık tek tek ±%20 değiştirildi ve yeniden normalize edildi.', transform=ax.transAxes, fontsize=9, color='#555')
plt.savefig('sekil_6_duyarlilik.png', dpi=130, bbox_inches='tight')
