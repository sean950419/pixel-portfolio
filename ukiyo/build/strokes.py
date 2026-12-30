import cv2,numpy as np
from scipy import ndimage as nd
from skimage import measure
rng=np.random.default_rng(4)
L=np.load('site/seg.npy');im=cv2.imread('site/fuji.jpg');H,W=L.shape
C=np.array([[225,213,185],[90,106,106],[221,129,104],[128,162,141],[28,74,106],[228,167,132],[79,129,147],[187,190,162]])
S=np.array([(0,486),(45,474),(110,452),(180,425),(240,395),(283,377),(340,352),(400,325),(450,295),(500,265),(550,228),(580,192),(610,160),(640,132),(665,107),(675,101),(712,101),(725,115),(745,140),(770,170),(800,200),(840,235),(870,262),(900,285)],float)*[W/900,H/600]
xs=np.arange(0,W,6.);ys=np.interp(xs,S[:,0],S[:,1]);g=cv2.GaussianBlur(im,(0,0),2).astype(float)
def edge(x,y):   # snap to the strongest vertical colour change nearby
    x=int(min(x,W-1));r=range(int(y)-14,int(y)+15);return max(r,key=lambda v:np.abs(g[min(v+4,H-1),x]-g[max(v-4,0),x]).sum()-abs(v-y)*3)
ys=nd.gaussian_filter1d(nd.median_filter(np.array([edge(x,y) for x,y in zip(xs,ys)],float),5),1.2)
yy,xx=np.mgrid[:H,:W];mt=yy>np.interp(np.arange(W),xs,ys)[None]
F=cv2.imread('site/seg.jpg');q=(L==1)&mt&(yy<.53*H);F[q]=(58,64,112);q=(L==1)&~mt&(yy<.32*H);F[q]=(118,88,40);cv2.imwrite('site/segc.png',cv2.medianBlur(F,3))
cart=(xx>.045*W)&(xx<.095*W)&(yy>.05*H)&(yy<.28*H);sig=(xx>.108*W)&(xx<.135*W)&(yy>.15*H)&(yy<.325*H)
light=np.isin(L,[0,7,3]);line=np.zeros((H,W),np.float32);tim=np.ones((H,W),np.float32)
SS=2;LOG=[]
def stroke(p,t0,t1,w,taper=True):
    p=np.asarray(p,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(3,int(d[-1]/2.2));u=np.linspace(0,d[-1],n);q=np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])]
    LOG.append((t0,t1,p[np.linspace(0,len(p)-1,min(len(p),9)).astype(int)]/[W,H]))
    wb=nd.gaussian_filter1d(rng.normal(size=n+40),14)[20:20+n]*4.2;j=nd.gaussian_filter1d(rng.normal(size=(n+40,2)),9,axis=0)[20:20+n]*2.2;q=q+j
    for i in range(n-1):
        k=i/(n-1);r=w*(1+.45*wb[i])*((min(1,k*9+.25)*min(1,(1-k)*7+.15)) if taper else 1);r=max(.75,r);t=t0+(t1-t0)*k
        a=(int(q[i,0]*16),int(q[i,1]*16));b=(int(q[i+1,0]*16),int(q[i+1,1]*16));x0=int(max(0,min(a[0],b[0])/16-8));x1=int(max(a[0],b[0])/16+9);y0=int(max(0,min(a[1],b[1])/16-8));y1=int(max(a[1],b[1])/16+9)
        if x0>=W or y0>=H: continue
        m=np.zeros((min(y1,H)-y0,min(x1,W)-x0),np.uint8)
        if m.size==0: continue
        cv2.line(m,(a[0]-x0*16,a[1]-y0*16),(b[0]-x0*16,b[1]-y0*16),255,max(1,int(round(r))),cv2.LINE_AA,4);m=m/255.
        l=line[y0:y1,x0:x1];T=tim[y0:y1,x0:x1];nw=m>l;T[nw&(m>.15)]=np.minimum(T[nw&(m>.15)],t);l[:]=np.maximum(l,m*min(1,.55+r*.2))
peak=np.argmin(ys);P=np.c_[xs,ys]
stroke(P[:peak+3],0,.20,4.6);stroke(P[peak:],.208,.30,4.4)
def cont(m,mn):
    m=nd.gaussian_filter(m.astype(float),1.6);o=[]
    for c in measure.find_contours(m,.5):
        c=c[:,::-1];ln=np.hypot(*np.diff(c,axis=0).T).sum()
        if ln>mn:o.append((c,ln))
    return o
# snow running down the summit
for c,ln in sorted(cont(light&mt&(yy<.53*H),26),key=lambda z:z[0][:,0].min()):
    x=(c[:,0].mean()/W-.6)/.28;i=np.argmin(c[:,1]);c=np.roll(c[:-1],-i,0);t=.31+.12*np.clip(x,0,1);stroke(c,t,t+.03+ln/9000,2.3)
# clouds, each brushed from its left end; the sky fills from the summit side outwards
for c,ln in cont(light&~mt&~cart&~sig&~nd.binary_dilation(mt,iterations=5)&(yy<.70*H),46):
    if np.allclose(c[0],c[-1]): i=np.argmin(c[:,0]);c=np.roll(c[:-1],-i,0)
    c=c[c[:,1]<.688*H]
    if len(c)<12: continue
    y=c[:,1].min()/H;t=.36+.38*np.clip(y/.68,0,1)+rng.random()*.05;dur=.04+ln/16000
    if np.allclose(c[0],c[-1],atol=3) or ln>120:   # upper and lower edge are two strokes that start together
        k=np.argmax(c[:,0]);
        if 6<k<len(c)-6: stroke(c[:k+1],t,t+dur,2.5);stroke(c[k:][::-1],t+.012,t+.012+dur,2.5);continue
    stroke(c,t,t+dur,2.4)
# trees: short upright ticks
dark=(L==1)&mt&(yy>.6*H);pts=[]
occ=np.zeros((H,W),bool)
for _ in range(26000):
    x,y=int(rng.random()*W),int((.6+.4*rng.random())*H)
    if y<H and dark[y,x] and not occ[max(0,y-6):y+7,max(0,x-5):x+6].any(): occ[y,x]=1;pts.append((x,y))
print('ticks',len(pts))
for x,y in pts:
    h=5+rng.random()*6;t=.58+.36*(x/W)/.9+rng.random()*.04;stroke([(x+rng.normal()*1.2,y-h),(x,y),(x+rng.normal(),y+h*.6)],t,t+.006,2.6)
# the title and signature keep their own ink
gr=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float);bg=cv2.GaussianBlur(gr,(0,0),12)
inner=(xx>.0565*W)&(xx<.085*W)&(yy>.062*H)&(yy<.272*H);R=[(.0522,.0567),(.0889,.0567),(.0889,.2783),(.0522,.2783)]
for i in range(4):
    a,b=np.array(R[i])*[W,H],np.array(R[(i+1)%4])*[W,H];stroke([a,(a+b)/2,b],.84+i*.012,.852+i*.012,2.4,False)
ink=np.clip((bg-gr-14)/45,0,1)*(inner|sig);tt=np.where(cart,.86+.10*(yy/H-.05)/.23,.94+.05*(yy/H-.15)/.18);u=ink>line;tim[u&(ink>.1)]=tt[u&(ink>.1)];line=np.maximum(line,ink)
ix=nd.distance_transform_edt(line<.12,return_distances=False,return_indices=True);tim=tim[ix[0],ix[1]]
out=np.zeros((H,W,3),np.uint8);out[...,2]=line*255;out[...,1]=np.clip(tim,0,1)*255
cv2.imwrite('site/redfuji_l.png',out)
v=[]
for t in(.12,.3,.5,.7,.85,1.01):
    a=(line*(tim<t))[...,None];v.append(cv2.resize((np.array([200,231,244])*(1-a)+np.array([38,26,33])*a).astype(np.uint8),(825,550)))
cv2.imwrite('site/st.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:4]),np.hstack(v[4:])]))

# where the brush is at every moment: follow one stroke to its end, then lift and go on to the next
K=[];t=0
while t<.97:
    c=[z for z in LOG if z[0]>=t-1e-6 and z[1]-z[0]>.004]
    if not c: break
    z=min(c,key=lambda z:z[0]-(z[1]-z[0])*.35);t0,t1,p=z
    for i,q in enumerate(p): K.append([round(t0+(t1-t0)*i/(len(p)-1),4),round(q[0],3),round(q[1],3),1])
    t=t1+.006
K=[k for i,k in enumerate(K) if i==0 or k[0]>K[i-1][0]]
import json;open('site/path.json','w').write(json.dumps([v for k in K for v in k[:3]],separators=(',',':')));print('keys',len(K))
