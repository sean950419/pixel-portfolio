import cv2,numpy as np,sys
SRC='/home/user/pixel-portfolio/ukiyo/art/'
import json
P=json.load(open('/tmp/art/figs.json'))
def run(only=None):
    prev=[]
    for name,(f,poly,exp) in P.items():
        if only and f not in only: continue
        im=cv2.imread(SRC+f+'.webp');H,W=im.shape[:2]
        p=np.array([[x/100*W,y/100*H] for x,y in poly],np.int32)
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[p],255)
        x0,y0=np.maximum(p.min(0)-40,0);x1,y1=np.minimum(p.max(0)+40,[W,H])
        c=im[y0:y1,x0:x1];mm=m[y0:y1,x0:x1]
        g=np.full(mm.shape,cv2.GC_BGD,np.uint8);g[mm>0]=cv2.GC_PR_FGD
        core=cv2.erode(mm,cv2.getStructuringElement(2,(exp*2+1,)*2));g[core>0]=cv2.GC_FGD
        b=np.zeros((1,65));fm=np.zeros((1,65));cv2.grabCut(c,g,None,b,fm,6,cv2.GC_INIT_WITH_MASK)
        a=((g==1)|(g==3)).astype(np.uint8)*255
        a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));n,l,s,_=cv2.connectedComponentsWithStats(a);k=[i for i in range(1,n) if s[i,4]>200];a=np.where(np.isin(l,k),255,0).astype(np.uint8)
        cv2.imwrite(f'/tmp/art/site/m_{name}.png',np.dstack([a]*3))
        np.save(f'/tmp/art/site/{name}.npy',np.array([x0,y0,x1,y1]))
        v=c.copy();v[a==0]=(200,60,200);prev.append(cv2.resize(v,(int(v.shape[1]*360/v.shape[0]),360)))
    rows=[];r=[];w=0
    for v in prev:
        if w+v.shape[1]>1600: rows.append(r);r=[];w=0
        r.append(v);w+=v.shape[1]
    rows.append(r);o=np.zeros((360*len(rows),1700,3),np.uint8)
    for j,r in enumerate(rows):
        x=0
        for v in r: 
            v=v[:,:1700-x];o[j*360:j*360+360,x:x+v.shape[1]]=v;x+=v.shape[1]
    cv2.imwrite('/tmp/art/site/cuts.png',o)
run(sys.argv[1:])
