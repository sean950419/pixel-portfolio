"""Hand-like stroke paths for the opening, traced from the print itself. Units: x,y in 0..1 of the print, widths in print heights.
kinds: 0 ink, 1 colour (sky), 2 colour (mountain), 3 colour (woods), 4 signature, 5 tapping pass over the woods"""
import cv2,json,numpy as np
from scipy import ndimage as nd
rng=np.random.default_rng(7);R=1.5
L=np.load('site/seg.npy');H,W=L.shape
src=open('strokes.py').read().split('F=cv2.imread')[0];exec(src)         # ridge: xs, ys, mt
ys=nd.gaussian_filter1d(ys,3.0)
light=np.isin(L,[0,7,3]);out=[]
def simp(p,n): 
    p=np.asarray(p,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.linspace(0,d[-1],n);return np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])]
def add(kind,p,w,press,dry,ink=1,n=None):
    """press: pressure at start, middle, end; dry: how dry the brush is at start and end"""
    p=np.asarray(p,float);ln=np.hypot(np.diff(p[:,0])*R,np.diff(p[:,1])).sum();n=n or int(np.clip(ln/.022,5,48))
    q=simp(p*[R,1],n)/[R,1];out.append([kind,round(w,4),press,dry,ink,[round(float(v),4) for v in q.ravel()]]);return ln
P=np.c_[xs/W,ys/H];pk=int(np.argmin(ys))
add(0,P[:pk+4][::-1] if 0 else P[:pk+4],.0125,[1.25,.85,.55],[-.25,.52])
add(0,P[pk+2:],.0135,[.8,1.2,.7],[-.1,.75])
def chains(T,maxd,axis_len):
    """link edge pixels from one column to the next"""
    live=[];done=[]
    for i,c in enumerate(T):
        c=list(c);new=[]
        for ch in live:
            if c:
                j=min(range(len(c)),key=lambda j:abs(c[j]-ch[-1][1]))
                if abs(c[j]-ch[-1][1])<=maxd: ch.append((i,c.pop(j)));new.append(ch);continue
            done.append(ch)
        live=new+[[(i,v)] for v in c]
    return done+live
m=nd.binary_opening(light,iterations=2);sky=~nd.binary_dilation(mt,iterations=6);yy,xx=np.mgrid[:H,:W]
keep=sky&(yy<.70*H)&~((xx<.15*W)&(yy<.33*H))
e=(m&~np.roll(m,-1,0))&keep
C=[np.array(c,float) for c in chains([np.where(e[:,x])[0] for x in range(W)],5,W) if len(c)>.075*W]
C.sort(key=len,reverse=True);sel=[]
for c in C:
    mx,my=c[:,0].mean()/W,c[:,1].mean()/H
    if any(abs(my-b)<.030 and abs(mx-a)<.20 for a,b in sel): continue
    if my<.09: continue
    sel.append((mx,my));c[:,1]=nd.gaussian_filter1d(c[:,1],9);c=c/[W,H]
    add(0,c if rng.random()<.8 else c[::-1],.0042+.0036*min(1,len(c)/400),[.55+.3*rng.random(),1.15,.35],[.05+.15*rng.random(),.62+.16*rng.random()],.26+.20*rng.random())
print('cloud',len(sel))
cl=out[2:];out=out[:2]
# gullies run down from the summit between the snow
for p in[[(903,165),(872,232),(812,292),(768,336)],[(916,160),(893,235),(856,302)],[(931,158),(925,220),(934,290)],[(944,160),(951,240),(950,352)],[(952,162),(985,240),(1003,330),(990,418)],[(966,165),(1008,248),(1048,322)]]:
    c=simp(np.array(p,float),40);c=nd.gaussian_filter1d(c,4,axis=0);add(0,c/[1200,800],.0105,[1.35,.75,.18],[-.15,.62],.95)
# dry side-of-the-brush strokes give the flanks weight
Y=lambda x:float(np.interp(x*W,xs,ys)/H)
for x0,y0,x1,y1,w in[(.71,.40,.55,.62,.030),(.77,.42,.70,.68,.034),(.83,.40,.88,.67,.036),(.88,.45,1.0,.64,.030)]:
    k=np.linspace(0,1,12)[:,None];p=np.array([[x0,y0]])*(1-k)+np.array([[x1,y1]])*k;p[:,1]+=.025*np.sin(k[:,0]*np.pi)*-1;add(0,p,w,[.5,1.1,.7],[.50,.80],.42)
cl.sort(key=lambda z:(z[5][1]//.12,z[5][0]));flip=0
# clouds in boustrophedon order, so the brush does not jump about
rows={}
for z in cl: rows.setdefault(int(np.mean(z[5][1::2])//.13),[]).append(z)
for i,r in enumerate(sorted(rows)): out+=sorted(rows[r],key=lambda z:z[5][0],reverse=i%2==1)
# woods: three tapping passes, each leaving its trees
dark=(L==1)&mt&(yy>.6*H);PA=[[(.0,.80),(.20,.71),(.40,.66)],[(.62,.86),(.35,.80),(.0,.89)],[(.0,.97),(.40,.94),(.92,.97)]];first=len(out);tk=[];occ=np.zeros((H,W),bool)
for p in PA: add(5,p,.02,[1,1,1],[0,0],n=20)
for _ in range(30000):
    x,y=int(rng.random()*W),int((.6+.4*rng.random())*H)
    if dark[min(y,H-1),x] and not occ[max(0,y-17):y+18,max(0,x-10):x+11].any():
        occ[y,x]=1;b=(9,0,0)
        for i,p in enumerate(PA):
            q=simp(np.array(p)*[R,1],80);d=np.hypot(q[:,0]-x/W*R,(q[:,1]-y/H)*1.6);j=int(d.argmin());b=min(b,(float(d[j]),i,j/79))
        tk+= [round(x/W,3),round(y/H,3),b[1],round(b[2],3)]
print('trees',len(tk)//4)
# colour, laid with a wide brush: sky in level sweeps, mountain down the slopes, woods across
row=0
for y in np.arange(.035,.80,.082):
    lo=min(1,next((x for x in np.linspace(0,1,400) if Y(x)<y+.0),1)+.02);w=.056
    k=np.linspace(-.03,lo,14);p=np.c_[k,y+.006*np.sin(k*9+row)+.012*(k-.5)]
    if lo-(-.03)>.06: add(1,p if row%2==0 else p[::-1],w,[1,1.05,.95],[-.2,.42]);row+=1
    hi=next((x for x in np.linspace(1,0,400) if Y(x)<y),1)
    if lo<.97 and hi<.97: add(1,np.c_[np.linspace(1.02,hi-.02,6),np.full(6,y)],w,[1,1.05,.9],[-.2,.35])
top=(.768,.165)
for x1,y1,w in[(.50,.42,.040),(.36,.66,.062),(.50,.76,.070),(.64,.80,.070),(.78,.84,.072),(.92,.84,.070),(1.03,.72,.066),(1.03,.55,.048)]:
    k=np.linspace(0,1,14)[:,None];p=np.array([top])*(1-k)+np.array([[x1,y1]])*k;p[:,1]+=.05*np.sin(k[:,0]*np.pi)*(1 if x1<.5 or x1>1 else 0)*.9;add(2,p,w,[.45,1.0,1.42],[-.25,.40])
for i,(a,b,c,d) in enumerate([(.10,.76,1.03,.765),(1.03,.85,.05,.83),(-.03,.90,1.03,.93),(1.03,.985,-.03,.975)]): add(3,[(a,b),((a+c)/2,(b+d)/2+.01),(c,d)],.055,[1,1.1,1],[-.2,.35],n=14)
add(4,[(.070,.045),(.0705,.16),(.070,.285)],.030,[1,1,.9],[-.3,.1],n=8);add(4,[(.120,.155),(.1205,.24),(.120,.33)],.024,[1,1,.8],[-.3,.1],n=8)
json.dump({'s':out,'k':tk},open('site/strokes.json','w'),separators=(',',':'))
mk=cv2.GaussianBlur((yy>np.interp(np.arange(W),xs,ys)[None]).astype(np.float32)*255,(0,0),1.5);cv2.imwrite('site/mask.png',cv2.resize(mk,(825,550),interpolation=cv2.INTER_AREA))
from PIL import Image;Image.open('site/mask.png').convert('RGB').save('site/redfuji_m.webp',quality=70)
import os;print(len(out),os.path.getsize('site/strokes.json'),os.path.getsize('site/redfuji_m.webp'))
v=cv2.resize(im,(1200,800))//3+160
for kd,w,*_,q in out:
    if kd in(0,5,4): cv2.polylines(v,[(np.array(q).reshape(-1,2)*[1200,800]).astype(np.int32)],False,[(0,0,0),0,0,0,(0,0,255),(0,140,0)][kd],max(1,int(w*800)),cv2.LINE_AA)
cv2.imwrite('/tmp/shots/b.png',v)
