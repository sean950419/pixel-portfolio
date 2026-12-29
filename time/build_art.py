import numpy as np,glob,sys
from PIL import Image,ImageFilter,ImageDraw,ImageOps
from scipy import ndimage as nd
A='/tmp/art/';O='/home/user/pixel-portfolio/time/art/'
def rot(p): return Image.open(A+p).convert('RGB').rotate(-90,expand=True)
def crop(im,b): w,h=im.size; return im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)))
def save(im,n,w,q=82):
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(O+n+'.webp',quality=q,method=5); print(n,im.size)
def duo(im,ink,pap,lo=.12,hi=.88,g=.95):
    L=np.asarray(im.convert('L'),float)/255; a,b=np.quantile(L,[.01,.985]); L=np.clip((L-a)/(b-a),0,1)**g
    ink,pap=np.array(ink,float),np.array(pap,float); return Image.fromarray((ink+(pap-ink)*L[...,None]).astype('uint8'))
def biggest(m,t=.55):
    a=np.asarray(m,float)/255; lb,n=nd.label(a>t); s=nd.sum(a>t,lb,range(1,n+1)); k=nd.binary_dilation(lb==1+int(np.argmax(s)),iterations=3)
    return a*k
def cut(k,out,w,col=None,edit=None,flip=True,trim=True):
    im=Image.open(f'{A}cut/{k}_src.png').convert('RGB'); a=Image.open(f'{A}cut/{k}_m.png')
    if edit: a=edit(a)
    a=biggest(a); a=np.clip((a-.35)/.5,0,1); 
    if col: im=duo(im,*col)
    im=im.convert('RGBA'); im.putalpha(Image.fromarray((a*255).astype('uint8')))
    if trim: bb=im.getchannel('A').getbbox(); print(k,'bbox',[round(v/s,3) for v,s in zip(bb,im.size*2)]); im=im.crop(bb)
    if flip: im=ImageOps.mirror(im)
    save(im,out,w,86)
SEP=((30,24,34),(244,226,188))
def eb(a):
    a=np.asarray(a).copy(); h,w=a.shape; a[int(.435*h):,int(.455*w):int(.68*w)]=0; return Image.fromarray(a)
def es(a):
    a=np.asarray(a).copy(); h,w=a.shape; return Image.fromarray(a)
if 'cut' in sys.argv:
    cut('anchi','dino',1300,((34,22,30),(246,222,176)),trim=False); cut('stego','stego',1100,((28,34,44),(214,204,172))); cut('bronto','bronto',1200,((34,40,54),(196,196,176)),eb); cut('ptero','ptero',900,((24,22,34),(228,206,170)))
    cut('crowfly','crow',1200,trim=False)
    # perched crow: ink only (drop the grey bamboo)
    im=Image.open(A+'cut/crowsit_src.png').convert('RGB'); m=np.asarray(Image.open(A+'cut/crowsit_m.png'),float)/255; L=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    ink=np.clip((72-L)/14,0,1); body=np.asarray(Image.fromarray((ink*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)),float)/255
    h,w=L.shape; yy,xx=np.mgrid[0:h,0:w]; low=yy/h>.62
    a=np.where(low,body*np.clip((m-.2)/.4,0,1),np.clip((m-.35)/.5,0,1)); lb,n=nd.label(a>.5); s=nd.sum(a>.5,lb,range(1,n+1)); a=a*nd.binary_dilation(lb==1+int(np.argmax(s)),iterations=3)
    im=im.convert('RGBA'); im.putalpha(Image.fromarray((a*255).astype('uint8'))); im=ImageOps.mirror(im.crop(im.getchannel('A').getbbox())); save(im,'crowsit',900,86)
if 'bg' in sys.argv:
    save(crop(Image.open(A+'met/56893.jpg').convert('RGB'),(.24,.1,.955,.925)),'katada',2200,78)
    save(crop(Image.open(A+'met/55735.jpg').convert('RGB'),(.14,.025,.965,.97)),'ejiri',2200,76)
    save(crop(Image.open(A+'met/37093.jpg').convert('RGB'),(.03,.03,.965,.965)),'hanabi',1700,76)
    save(crop(Image.open(A+'met/73551.jpg').convert('RGB'),(.03,.09,.972,.95)),'train',1880,80)
    f=Image.open(A+'dino/arch.webp').convert('RGB'); f=crop(f,(.11,.15,.885,.73)); save(duo(f,(24,18,26),(226,190,140),g=1.15),'fossil',1300,74)
    # Tokyo photo -> flat woodblock colours with an ink key block
    p=Image.open(glob.glob(A+'tk/79_*')[0]).convert('RGB').resize((2048,1536),Image.LANCZOS)
    for _ in range(3): p=p.filter(ImageFilter.MedianFilter(7))
    a=np.asarray(p,float); L=a@[.3,.59,.11]
    lv=6; q=np.round(nd.gaussian_filter(L,1)/255*lv)/lv*255; r=a*(q/np.maximum(L,8))[...,None]; r=np.clip(r,0,255)
    g=r.mean(2,keepdims=True); r=np.clip(g+(r-g)*1.75,0,255)
    d=nd.gaussian_filter(L,1.2)-nd.gaussian_filter(L,3.2); key=np.clip((-d-2.2)/5,0,1)[...,None]
    pap=np.array([250,236,208.])/255; r=(26+r*.9)*pap; r=r*(1-key*.8)+np.array([34,30,52])*key*.8
    y=np.linspace(0,1,1536)[:,None,None]; sky=np.clip((L-205)/30,0,1)[...,None]*np.clip(1-y/.62,0,1); top=np.array([36,92,140.])*np.clip(1-y/.34,0,1)+np.array([247,205,160.])*np.clip(y/.34,0,1); r=r*(1-sky)+top*sky
    save(Image.fromarray(np.clip(r,0,255).astype('uint8')),'tokyo',2048,78)
if 'jur' in sys.argv:
    W,H=3000,1500; ink=np.ones((H,W))
    def lay(p,b,x,y,w,fe=(.12,.12,.12,.12),pw=1.):
        global ink
        c=crop(rot(p),b).convert('L'); h=round(c.height*w/c.width); c=np.asarray(c.resize((w,h),Image.LANCZOS),float); bg=np.quantile(c,.93); t=np.clip(c/bg,0,1)**pw
        gx=np.linspace(0,1,w);gy=np.linspace(0,1,h); f=lambda v,a,b:np.clip(v/max(a,1e-3),0,1)*np.clip((1-v)/max(b,1e-3),0,1)
        m=f(gx,fe[0],fe[1])[None]*f(gy,fe[2],fe[3])[:,None]; m=m*m*(3-2*m); t=1-(1-t)*m
        x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H); ink[y0:y1,x0:x1]*=t[y0-y:y1-y,x0-x:x1-x]
    lay('dino/p96_0092.webp',(.1,.06,.62,.40),60,330,1500,(.15,.1,.3,.25),1.15)
    lay('dino/p96_0108.webp',(.11,.27,.40,.46),1150,610,760,(.3,.35,.2,.25),1.3)
    lay('dino/c_0218.webp',(.575,.085,.918,.46),1760,70,1300,(.22,.01,.1,.16),1.4)
    lay('dino/p96_0108.webp',(.80,.10,.95,.47),1230,210,480,(.35,.3,.12,.2),1.4)
    lay('dino/c_0218.webp',(.68,.53,.918,.80),-120,980,1000,(.02,.35,.3,.02),1.5)
    lay('dino/c_0218.webp',(.68,.60,.918,.80),1000,1130,900,(.35,.35,.4,.02),1.4)
    y=np.linspace(0,1,H); ks=[0,.12,.34,.52,.60,.605,.75,1]; cs=[(22,44,92),(38,96,140),(150,186,176),(244,214,160),(232,120,74),(226,180,120),(214,176,112),(150,104,70)]
    col=np.stack([np.interp(y,ks,[c[i] for c in cs]) for i in range(3)],1)[:,None,:]
    rng=np.random.default_rng(3); grain=nd.gaussian_filter(rng.normal(size=(H,W)),(1.2,5)); grain=1+grain/grain.std()*.018
    I=np.array([26,22,40.]); out=I+(col-I)*ink[...,None]; out*=grain[...,None]
    save(Image.fromarray(np.clip(out,0,255).astype('uint8')),'jurassic',2400,80)
if 'fern' in sys.argv:
    c=crop(rot('dino/c_0218.webp'),(.70,.545,.918,.80)); L=np.asarray(c.convert('L'),float); L=L/np.quantile(L,.95); h,w=L.shape
    ink=np.clip((.86-nd.gaussian_filter(L,1.2))/.2,0,1); fill=nd.gaussian_filter(nd.grey_closing(ink,size=(17,17)),2)
    x=np.linspace(-1,1,w)[None];y=np.linspace(0,1,h)[:,None]; wob=nd.gaussian_filter(np.random.default_rng(2).normal(size=(h,w)),22); wob/=wob.std()
    top=.20+.42*np.abs(x)**2.2+.05*wob; m=np.clip((y-top)/.10,0,1)*np.clip((1-np.abs(x)-.02+.03*wob)/.12,0,1)*np.clip((1-y)/.22,0,1)
    a=np.clip(fill*1.15,0,1)*m; im=duo(c,(38,30,38),(206,168,104)).convert('RGBA'); im.putalpha(Image.fromarray((a*255).astype('uint8'))); save(im,'fern',900,86)
