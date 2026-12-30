"""Şekil 4: adayların uydu görüntüsü (Esri World Imagery, z16) ile doğrulanması."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ortak import ham  # noqa
import json, base64, io, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from skimage import measure
S,W0,N,E=41.12,32.52,41.28,32.75;H,W=288,414
K=np.load('teknokent_ilk.npz');T=json.load(open('teknokent_ilk.json'))
c1={c['id']:c for c in T['c1']};c2={c['id']:c for c in T['c2']}
KEEP={'B1':('1',28),'B2':('1',25),'B3':('1',23),'T1':('2',104),'T2':('2',168),'T4':('2',155),'T3':('2',189)}
ST={'B1':'ADAY – açık tepe, büyük tarla parselleri','B2':'ADAY – boş yamaç, 12 tarla parseli','B3':'ELENDİ – ince şerit, ağaçlık','T1':'ADAY (önerilen) – açık düzlük','T2':'ELENDİ – depo/ofis binaları (TKGM)','T4':'ADAY – vadi tabanı, bahçe/tarla','T3':'ADAY – tarla/bağ, OSB yanı'}
tx=lambda lon,z:(lon+180)/360*2**z
ty=lambda lat,z:(1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/np.pi)/2*2**z
imgs={o['name']:(Image.open(io.BytesIO(base64.b64decode(o['data'].split(',')[1]))),o['x0'],o['y0']) for o in json.load(open(ham('teknokent_uydu.json')))}
fig,axs=plt.subplots(2,4,figsize=(24,12.5));axs=axs.ravel();axs[-1].axis('off')
for ax,(n,(a,i)) in zip(axs,KEEP.items()):
    im,x0,y0=imgs[n];lab=K['lab1'] if a=='1' else K['lab2'];c=(c1 if a=='1' else c2)[i]
    ax.imshow(im)
    for cc in measure.find_contours(np.pad(lab==i,1).astype(float),.5):
        la=N-(cc[:,0]-1)/H*(N-S);lo=W0+(cc[:,1]-1)/W*(E-W0)
        ax.plot((tx(lo,16)-x0)*256,(ty(la,16)-y0)*256,c='#ffd400',lw=2)
    ax.axis('off');ax.set_title(f"{n}: {ST[n]}\n{c['ha']} ha · eğim %{c['egim']}",fontsize=12.5,weight='bold',color='#b3001b' if 'ELENDİ' in ST[n] else '#0a7d2c')
fig.suptitle('Teknokent adaylarının uydu görüntüsü ile doğrulanması (sarı: aday sınırı; Esri World Imagery)',fontsize=15,weight='bold',x=.01,ha='left',y=1.01)
plt.tight_layout();plt.savefig('sekil_4_uydu_dogrulama.png',dpi=80,bbox_inches='tight')
