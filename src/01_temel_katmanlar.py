"""Temel katmanlar: eğim, uzaklıklar, kısıtlar ve ortak kriter puanları.

Girdi : veri/ham/karabuk_katmanlar.json (OSM katmanları, ızgaraya işlenmiş)
        veri/ham/Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif
Çıktı : cikti/temel.npz, cikti/temel.json
"""
import json, base64, gzip
import numpy as np, rasterio
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
from ortak import ham, S, W0, N, E, H, W, MERKEZ, MUH_FAK

lat_c = (S + N) / 2
dy = (N - S) / H * 111320.0
dx = (E - W0) / W * 111320.0 * np.cos(np.radians(lat_c))
cell_ha = dx * dy / 1e4

# --- OSM katmanları (tarayıcıda Overpass API'den alınıp ızgaraya çizildi, bkz. veri/README.md)
L = json.load(open(ham('karabuk_katmanlar.json')))
def layer(k):
    b = gzip.decompress(base64.b64decode(L['layers'][k]))
    return np.unpackbits(np.frombuffer(b, np.uint8), bitorder='little')[:H * W].reshape(H, W).astype(bool)
bld, water, forest, built, r1, r2, r3, uni, agri = [layer(k) for k in
    ['bld', 'water', 'forest', 'built', 'road1', 'road2', 'road3', 'uni', 'agri']]

# --- DEM (1") -> eğim (%), sonra 2" ızgaraya ortalama
with rasterio.open(ham('Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif')) as r:
    win = from_bounds(W0, S, E, N, r.transform)
    dem = r.read(1, window=win, out_shape=(H * 2, W * 2)).astype(float)
gy, gx = np.gradient(dem, dy / 2, dx / 2)
slope_f = np.hypot(gx, gy) * 100
agg = lambda a: a.reshape(H, 2, W, 2).mean(axis=(1, 3))
slope, elev = agg(slope_f), agg(dem)

def rc(lat, lon): return int((N - lat) / (N - S) * H), int((lon - W0) / (E - W0) * W)
def dist_to(mask): return ndi.distance_transform_edt(~mask, sampling=(dy, dx))
def dist_pt(lat, lon):
    m = np.zeros((H, W), bool); m[rc(lat, lon)] = True; return dist_to(m)

d_center, d_campus = dist_pt(*MERKEZ), dist_pt(*MUH_FAK)
d_road = dist_to(r1 | r2)          # birincil + ikincil yollar
d_water = dist_to(water)
d_bld = dist_to(bld)

# --- Ortak kısıtlar (True = elenir)
c_slope = slope > 25
c_water = d_water < 100
c_forest = forest
c_built = built | uni | (d_bld < 50)
constraint = c_slope | c_water | c_forest | c_built

# --- Ortak kriter puanları (0 = uygun değil, 1 = çok uygun), doğrusal azalan
lin = lambda x, good, bad: np.clip((bad - x) / (bad - good), 0, 1)
s_slope = lin(slope, 5, 25)
s_campus = lin(d_campus, 1000, 10000)
s_road = lin(d_road, 200, 2000)
s_center = lin(d_center, 2000, 12000)
s_land = np.where(agri, 0.6, 1.0)  # tarım arazisi korunan kategori -> düşük puan

np.savez('temel.npz', slope=slope, elev=elev, constraint=constraint, c_slope=c_slope, c_water=c_water,
         c_forest=c_forest, c_built=c_built, s_slope=s_slope, s_campus=s_campus, s_road=s_road,
         s_center=s_center, s_land=s_land, bld=bld, water=water, forest=forest, r1=r1, r2=r2, r3=r3, uni=uni)
json.dump(dict(cell_ha=cell_ha, dx=dx, dy=dy, MERKEZ=MERKEZ, MUH_FAK=MUH_FAK,
               elenen_yuzde=dict(egim=float(c_slope.mean() * 100), dere=float(c_water.mean() * 100),
                                 orman=float(c_forest.mean() * 100), yapilasma=float(c_built.mean() * 100),
                                 toplam=float(constraint.mean() * 100))),
          open('temel.json', 'w'), ensure_ascii=False, indent=1)
print(f'hücre {dx:.1f} x {dy:.1f} m ({cell_ha:.3f} ha); kot {elev.min():.0f}-{elev.max():.0f} m')
print('elenen %:', {k: round(v, 1) for k, v in json.load(open('temel.json'))['elenen_yuzde'].items()})
