"""Cut the page furniture out of Met photographs: scroll brocades and gold paper (54779, 727181), noren (44576), folding fan (49002).
usage: build_mounts.py <folder with {id}.jpg>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D=sys.argv[1]
def L(k): return Image.open(f'{D}/{k}.jpg').convert('RGB')
def crop(im,x0,y0,x1,y1,w,h):  # coordinates on a 600-wide view
    s=im.width/600; return im.crop([int(v*s) for v in (x0,y0,x1,y1)]).resize((w,h),Image.LANCZOS)
def save(im,n,q=80): im.save(f'art/{n}.webp',quality=q,method=5); print(n,im.size)
def clean(im,cream,mix):
    """lift the poem off the gold paper: fill ink strokes from the paper around them"""
    a=np.asarray(im,float); l=a.mean(2); bg=nd.gaussian_filter(l,40); ink=(l<bg-16)|(l<118); ink=nd.binary_dilation(ink,iterations=7); w=(~ink).astype(float); f=a.copy()
    for g in (60,24,10,5):
        n=np.maximum(nd.gaussian_filter(w,g),1e-6)[...,None]; e=np.dstack([nd.gaussian_filter(a[...,c]*w,g) for c in range(3)])/n; ok=(n>.06)
        f=np.where(ink[...,None]&ok,e,f)
    rng=np.random.default_rng(3); f+=nd.gaussian_filter(rng.normal(size=l.shape),.8)[...,None]*5*ink[...,None]
    f=f*(1-mix)+np.array(cream)*mix; return Image.fromarray(np.clip(f,0,255).astype('uint8'))
for k,n,(x0,y0,x1,y1),(px0,py0,px1,py1),gold in [('54779','a',(84,130,519,686),(100,204,500,640),(90,136,512,190)),('727181','b',(88,126,517,684),(100,196,508,636),(94,130,512,186))]:
    im=L(k); save(crop(im,0,y0-60,600,y0-2,960,93),n+'_top'); save(crop(im,0,y1+3,600,y1+53,960,80),n+'_bot'); save(crop(im,x0-32,0,x0-2,800,48,1280),n+'_l'); save(crop(im,x1+3,0,x1+33,800,48,1280),n+'_r')
    save(crop(im,*gold,844,108),n+'_gold'); save(clean(crop(im,px0,py0,px1,py1,900,980),(247,232,200),.42),n+'_paper',76)
# noren: loops and plain cloth from the top, waves and hem from the bottom, six flaps evened out
im=L('44576'); X=(29,118,211,302,392,484,570); fl=[]
for i in range(6):
    t=np.asarray(crop(im,X[i],13,X[i+1],80,180,134),float); b=np.asarray(crop(im,X[i],482,X[i+1],552,180,140),float); r=np.linspace(0,1,24)[:,None,None]
    fl.append(np.vstack([t[:-24],t[-24:]*(1-r)+b[:24]*r,b[24:]]))
a=np.hstack(fl); l=a.mean(2); yy=np.arange(l.shape[0])[:,None]; teal=(a[...,1]-a[...,0]>14)&(l<130); low=nd.binary_fill_holes(nd.gaussian_filter(l,1.2)<142); m=np.where(yy<62,teal,low); m=nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=2); lb,k=nd.label(m); z=nd.sum(m,lb,range(1,k+1)); m=np.isin(lb,1+np.where(z>4000)[0]); al=np.clip(nd.gaussian_filter(m.astype(float),1)*1.6-.45,0,1)
g=a.mean(2,keepdims=True); a=(g+(a-g)*1.9)*np.array([.74,.86,1.02]); hi=np.clip((l-128)/50,0,1)[...,None]; a=a*(1-hi)+np.array([236,226,200])*hi
no=Image.fromarray(np.dstack([np.clip(a,0,255),al*255]).astype('uint8'),'RGBA'); no.save('art/noren.webp',quality=84,method=5); print('noren',no.size)
c=np.asarray(crop(im,492,120,560,170,480,353),float); g=c.mean(2,keepdims=True); c=(g+(c-g)*1.9)*np.array([.74,.86,1.02]); save(Image.fromarray(np.clip(c,0,255).astype('uint8')),'cloth')
# fan: lift the painted peony by taking, along every rib direction, the bright paper tone
im=L('49002').resize((1400,1050),Image.LANCZOS); a=np.asarray(im,float); s=1400/640; cx,cy=320*s,400*s; yy,xx=np.mgrid[0:1050,0:1400]; dx,dy=xx-cx,yy-cy; R=np.hypot(dx,dy)/s; T=np.degrees(np.arctan2(dx,-dy))
sat=a.max(2)-a.min(2); th=np.linspace(-66,66,1600); rr=np.linspace(128,292,120); X_=cx+np.sin(np.radians(th))[:,None]*rr*s; Y_=cy-np.cos(np.radians(th))[:,None]*rr*s
pol=np.dstack([nd.map_coordinates(a[...,c],[Y_,X_],order=1) for c in range(3)]); prof=np.quantile(pol,.86,axis=1); prof=nd.gaussian_filter1d(prof,1.5,axis=0)
pr=np.dstack([np.interp(T,th,prof[:,c]) for c in range(3)]); q=np.clip((R-122)/4,0,1)*np.clip((297-R)/4,0,1)*np.clip((61-np.abs(T))/1.,0,1); out=a*(1-q[...,None])+pr*q[...,None]
bg=np.median(a[:120].reshape(-1,3),0); d=np.abs(a-bg).max(2); leaf=(R>118)&(R<318)&(np.abs(T)<66)&((d>14)|(q>.5)); st=(R<=124)&(sat>34); m=nd.binary_closing(leaf|st,iterations=2); m=nd.binary_fill_holes(m&(R>118))|st|(m&(R<=124)); lb,k=nd.label(m); z=nd.sum(m,lb,range(1,k+1)); m=lb==1+int(np.argmax(z)); al=np.clip(nd.gaussian_filter(m.astype(float),1.1)*1.7-.45,0,1)
f=Image.fromarray(np.dstack([np.clip(out*np.array([1.09,1.02,.88]),0,255),al*255]).astype('uint8'),'RGBA'); f=f.crop(f.getchannel('A').getbbox()); f=f.resize((700,round(f.height*700/f.width)),Image.LANCZOS); f.save('art/fan.webp',quality=84,method=5); print('fan',f.size)
