import cv2,numpy as np,json
from scipy import ndimage as nd
O='/tmp/art/site/'
def ext(key,al):  # part of key reachable from outside the figure
    k=key|(al<128);k=np.pad(k,2,constant_values=True);l,_=nd.label(k);return (l==l[0,0])[2:-2,2:-2]&key
def load(n): s=cv2.imread(O+f's_{n}.png',-1);return s,s[...,:3].astype(int)
R={'ej_b':'g','ej_c':'g','ej_d':'g','kago':'t','down':'t','kt_b':'w','tombo':'i','kt_s':'s'}
for n,m in R.items():
    s,c=load(n);b,g,r=c[...,0],c[...,1],c[...,2];al=s[...,3].copy();L=(r+g+b)/3
    if m=='g': key=((g-r>5)&(g-b>-9)&(L>70))|((L>165)&(g-r>2)&(g>b))
    elif m=='t': key=((g-r>18)&(b-r>14)&(L>70)&~((b-g>22)&(L<110)))|((abs(r-b)<34)&(abs(r-g)<16)&(L>108)&(L<190)&(r-b<30))
    elif m=='w': key=L>150
    elif m=='s': key=((b-r>4)&(L>100))|(L>165)
    else: key=(L>150)&(r-b<100)&(r-g<62)
    if m=='s':
        H,W=al.shape;yy,xx=np.mgrid[:H,:W];key&=(yy<.80*H);mast=(xx>.42*W)&(xx<.475*W);key&=~mast;hole=ext(key,al)
    else: hole=ext(key,al)
    hole=cv2.morphologyEx(hole.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))>0
    a=np.where(hole,0,al).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats((a>100).astype(np.uint8));keep=[i for i in range(1,k) if st[i,4]>(400 if m!='i' else 900)];a=np.where(np.isin(l,keep)|(cv2.dilate(np.isin(l,keep).astype(np.uint8),np.ones((3,3)))>0),a,0).astype(np.uint8)
    a=cv2.GaussianBlur(a,(0,0),.7);ix=nd.distance_transform_edt(a<200,return_distances=False,return_indices=True) if m!='i' else None
    cc=s[...,:3] if ix is None else s[...,:3][ix[0],ix[1]];cv2.imwrite(O+f'k_{n}.png',np.dstack([cc,a]))
o=np.zeros((760,2000,3),np.uint8);o[:]=(200,120,200)
def put(n,x,y,h):
    s=cv2.imread(O+f'k_{n}.png',-1);k=h/s.shape[0];s=cv2.resize(s,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);a=s[...,3:]/255.;r=o[y:y+s.shape[0],x:x+s.shape[1]];a=a[:r.shape[0],:r.shape[1]];r[:]=r*(1-a)+s[:r.shape[0],:r.shape[1],:3]*a
put('tombo',0,0,360);put('kago',520,0,360);put('down',1000,0,360);put('ej_b',1500,0,360);put('ej_c',0,370,370);put('ej_d',450,370,370);put('kt_s',900,370,380);put('kt_b',1400,370,200);cv2.imwrite(O+'key.jpg',o)
