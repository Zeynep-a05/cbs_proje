"""Şekil 1: aday haritası (mevcut teknokent, Kardemir, OSB, Karabük Fayı, nihai ve elenen adaylar)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import ham  # noqa
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from skimage import measure
S,W0,N,E=41.12,32.52,41.28,32.75;H,W=288,414;EXT=[W0,E,S,N];ASP=1/np.cos(np.radians(41.2))
D=np.load('temel.npz');R=json.load(open('temel.json'));V1=np.load('teknokent_ilk.npz');T1=json.load(open('teknokent_ilk.json'));K=np.load('teknokent_son.npz')
elev=D['elev'];gy,gx=np.gradient(elev,R['dy'],R['dx']);sl=np.arctan(np.hypot(gx,gy));asp=np.arctan2(-gx,gy)
hs=np.sin(np.radians(45))*np.cos(sl)+np.cos(np.radians(45))*np.sin(sl)*np.cos(np.radians(315)-asp)
c1={c['id']:c for c in T1['c1']};c2={c['id']:c for c in T1['c2']}
KEEP={('1',28):'B1',('1',25):'B2',('2',104):'T1',('2',155):'T4',('2',189):'T3'}
REJ={'1':[17,11,22,12,24,23],'2':[52,74,55,19,62,156,181,54,168]}
def cont(lab,i):
    m=np.pad(lab==i,1);return [(W0+(c[:,1]-1)/W*(E-W0),N-(c[:,0]-1)/H*(N-S)) for c in measure.find_contours(m.astype(float),.5)]
fig,ax=plt.subplots(figsize=(12,10.5))
ax.imshow(hs,extent=EXT,cmap='gray',vmin=-.2,vmax=1.1,aspect=ASP)
for k,col in [('kardemir','#8c510a'),('osb','#bf812d')]:
    ax.imshow(np.where(K[k],1,np.nan),extent=EXT,cmap=matplotlib.colors.ListedColormap([col]),alpha=.75,aspect=ASP,interpolation='nearest')
ax.imshow(np.where(D['uni'],1,np.nan),extent=EXT,cmap=matplotlib.colors.ListedColormap(['#1b4f9c']),alpha=.45,aspect=ASP,interpolation='nearest')
tgb=json.load(open('mevcut_teknokent.geojson'))['features'][0]['geometry']['coordinates'][0]
ax.fill([p[0] for p in tgb],[p[1] for p in tgb],c='#ff00ff',ec='black',lw=1,zorder=5)
ax.plot(32.65685,41.21368,marker='o',ms=16,mfc='none',mec='#ff00ff',mew=2.5,zorder=5)
for a,ids in REJ.items():
    for i in ids:
        for x,y in cont(V1['lab1'] if a=='1' else V1['lab2'],i): ax.plot(x,y,c='#ff2d2d',lw=.9,ls='--')
for (a,i),n in KEEP.items():
    lab=V1['lab1'] if a=='1' else V1['lab2'];c=(c1 if a=='1' else c2)[i];col='#00e5ff' if a=='1' else '#39ff14'
    for x,y in cont(lab,i): ax.plot(x,y,c=col,lw=2.3 if n!='T1' else 3.2)
    ax.annotate(n,(c['lon'],c['lat']),xytext=(10,4) if n!='B2' else (12,-14),textcoords='offset points',fontsize=11,weight='bold',bbox=dict(boxstyle='round,pad=.25',fc=col,ec='black' if n=='T1' else 'white',lw=1.5 if n=='T1' else 1))
for nm,(la,lo),off in [('Mevcut teknokent',(41.2137,32.6569),(-12,10)),('Kardemir',(41.1825,32.6317),(-6,-16)),('OSB',(41.1354,32.6371),(-6,-16))]:
    ax.annotate(nm,(lo,la),xytext=off,textcoords='offset points',ha='right',fontsize=9,weight='bold',bbox=dict(fc='white',ec='none',alpha=.85))
fay=json.load(open('karabuk_fayi.geojson'))['features'][0]['geometry']['coordinates']
from PIL import Image as _I
im=np.asarray(_I.open(ham('mta_dirifay_32.3_40.85_33.1_41.45_3200x3187.png')).convert('RGBA'))
fm=(im[...,3]>0)&(im[...,1]<60)
ys,xs=np.nonzero(fm);la=41.45-(ys+.5)/fm.shape[0]*0.6;lo=32.30+(xs+.5)/fm.shape[1]*0.8
ax.scatter(lo,la,s=.6,c='#d12bbf',lw=0,zorder=4)
ax.annotate('Karabük Fayı\n(Kuvaterner, MTA 2026)',(32.585,41.199),xytext=(-14,0),textcoords='offset points',ha='right',fontsize=8.5,weight='bold',color='#8b0a7a',bbox=dict(fc='white',ec='none',alpha=.85))
ax.set_xlim(32.52,32.72);ax.set_ylim(41.12,41.245)
ax.legend(handles=[Patch(fc='#ff00ff',label='Mevcut teknokent (1,5 ha, BKK 2017/10807)'),Patch(fc='#1b4f9c',alpha=.5,label='KBÜ kampüsü'),Patch(fc='#8c510a',label='Kardemir'),Patch(fc='#bf812d',label='Karabük OSB'),
 Line2D([],[],c='#00e5ff',lw=2.5,label='Analiz 1 – bitişik genişleme adayı'),Line2D([],[],c='#39ff14',lw=2.5,label='Analiz 2 – tematik yerleşke adayı'),
 Line2D([],[],c='#ff2d2d',lw=1,ls='--',label='Uydu / parsel kontrolünde elenen'),Line2D([],[],c='#d12bbf',lw=2,label='Diri fay (MTA Türkiye Diri Fay Haritası 2026)')],loc='upper right',fontsize=8.5,framealpha=.93)
ax.set_title('KBÜ Teknokent gelişme alanı adayları',loc='left',fontsize=14,weight='bold')
ax.set_xlabel('Boylam (°D)');ax.set_ylabel('Enlem (°K)')
ax.text(.995,.005,'Veri: OpenStreetMap, Copernicus GLO-30, Esri World Imagery, TKGM, Resmî Gazete 30.09.2017/30196, MTA',transform=ax.transAxes,ha='right',va='bottom',fontsize=7,bbox=dict(fc='white',ec='none',alpha=.8))
plt.savefig('sekil_1_aday_haritasi.png',dpi=130,bbox_inches='tight')
