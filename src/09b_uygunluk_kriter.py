"""Şekil 2–3: Analiz 2 kriter katmanları ve iki analizin uygunluk haritaları."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import ham  # noqa
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from skimage import measure
from scipy import ndimage as ndi
S,W0,N,E=41.12,32.52,41.28,32.75;H,W=288,414;EXT=[W0,E,S,N];ASP=1/np.cos(np.radians(41.2))
D=np.load('temel.npz');R=json.load(open('temel.json'));dy,dx=R['dy'],R['dx']
F=np.load('teknokent_son.npz');K2=np.load('teknokent_son.npz');V1=np.load('teknokent_ilk.npz');T1=json.load(open('teknokent_ilk.json'))
elev=D['elev'];gy,gx=np.gradient(elev,dy,dx);sl=np.arctan(np.hypot(gx,gy));asp=np.arctan2(-gx,gy)
hs=np.sin(np.radians(45))*np.cos(sl)+np.cos(np.radians(45))*np.sin(sl)*np.cos(np.radians(315)-asp)
c1={c['id']:c for c in T1['c1']};c2={c['id']:c for c in T1['c2']}
KEEP={('1',28):'B1',('1',25):'B2',('2',104):'T1',('2',155):'T4',('2',189):'T3'}
tgb=json.load(open('mevcut_teknokent.geojson'))['features'][0]['geometry']['coordinates'][0]
fay=json.load(open('karabuk_fayi.geojson'))['features'][0]['geometry']['coordinates']
def cont(lab,i):
    m=np.pad(lab==i,1);return [(W0+(c[:,1]-1)/W*(E-W0),N-(c[:,0]-1)/H*(N-S)) for c in measure.find_contours(m.astype(float),.5)]
def base(ax,t):
    ax.imshow(hs,extent=EXT,cmap='gray',vmin=-.2,vmax=1.1,aspect=ASP);ax.set_title(t,loc='left',fontsize=12,weight='bold');ax.tick_params(labelsize=7)
def deco(ax,which):
    ax.fill([p[0] for p in tgb],[p[1] for p in tgb],c='#ff00ff',ec='black',lw=.8,zorder=5)
    ax.plot([p[0] for p in fay],[p[1] for p in fay],c='#d12bbf',lw=1.6,zorder=4)
    for (a,i),n in KEEP.items():
        if a not in which: continue
        lab=V1['lab1'] if a=='1' else V1['lab2'];c=(c1 if a=='1' else c2)[i]
        for x,y in cont(lab,i): ax.plot(x,y,c='black',lw=1.6)
        ax.annotate(n,(c['lon'],c['lat']),xytext=(8,3),textcoords='offset points',fontsize=10,weight='bold',bbox=dict(boxstyle='round,pad=.2',fc='white',ec='black',lw=.8))
# --- uygunluk haritaları
fig,axs=plt.subplots(1,2,figsize=(18,8.2))
base(axs[0],'Analiz 1 – Bitişik genişleme uygunluğu (teknokente ≤ 2 km)')
im=axs[0].imshow(K2['suit1'],extent=EXT,cmap='RdYlGn',vmin=.3,vmax=1,alpha=.75,aspect=ASP);deco(axs[0],'1')
axs[0].set_xlim(32.60,32.71);axs[0].set_ylim(41.18,41.245)
base(axs[1],'Analiz 2 – Tematik (malzeme/demir-çelik) yerleşke uygunluğu')
axs[1].imshow(np.where(F['kardemir']|F['osb'],1,np.nan),extent=EXT,cmap=matplotlib.colors.ListedColormap(['#8c510a']),alpha=.8,aspect=ASP,interpolation='nearest')
axs[1].imshow(F['suit2'],extent=EXT,cmap='RdYlGn',vmin=.3,vmax=1,alpha=.75,aspect=ASP);deco(axs[1],'2')
axs[1].set_xlim(32.52,32.72);axs[1].set_ylim(41.12,41.245)
cb=fig.colorbar(im,ax=list(axs),shrink=.75,pad=.015);cb.set_label('Uygunluk puanı (AHP ağırlıklı çakıştırma); renksiz = kısıt alanı')
axs[1].legend(handles=[Line2D([],[],c='black',lw=1.6,label='Nihai aday'),Line2D([],[],c='#d12bbf',lw=1.6,label='Karabük Fayı'),
  matplotlib.patches.Patch(fc='#ff00ff',label='Mevcut teknokent'),matplotlib.patches.Patch(fc='#8c510a',label='Kardemir / OSB')],loc='upper right',fontsize=8,framealpha=.92)
plt.savefig('sekil_3_uygunluk_haritalari.png',dpi=120,bbox_inches='tight');plt.close()
# --- Analiz 2 kriter paneli
dist=lambda m:ndi.distance_transform_edt(~m,sampling=(dy,dx))
lin=lambda x,g,b:np.clip((b-x)/(b-g),0,1)
crit=[(lin(dist(F['kardemir']|F['osb']),500,6000),'Sanayiye yakınlık (%27,6)'),(D['s_slope'],'Eğim (%27,6)'),(D['s_campus'],'Üniversiteye yakınlık (%15,6)'),
      (D['s_road'],'Ana yola erişim (%14,5)'),(D['s_land'],'Arazi örtüsü (%8,0)'),(D['s_center'],'Merkeze yakınlık (%6,8)')]
cm=LinearSegmentedColormap.from_list('s',['#b2182b','#f7f7b5','#1a9850'])
fig,axs=plt.subplots(2,3,figsize=(17,10.5));axs=axs.ravel()
for ax,(a,t) in zip(axs,crit):
    base(ax,t);im=ax.imshow(a,extent=EXT,cmap=cm,vmin=0,vmax=1,alpha=.65,aspect=ASP)
    ax.fill([p[0] for p in tgb],[p[1] for p in tgb],c='#ff00ff',zorder=5)
cb=fig.colorbar(im,ax=list(axs),orientation='horizontal',shrink=.5,pad=.06,aspect=40);cb.set_label('Kriter puanı (0 = uygun değil, 1 = çok uygun)')
fig.suptitle('Analiz 2 – Kriter katmanları ve AHP ağırlıkları',fontsize=15,weight='bold',x=.02,ha='left')
plt.savefig('sekil_2_kriter_haritalari.png',dpi=110,bbox_inches='tight')
