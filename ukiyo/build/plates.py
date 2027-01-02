import sys,cv2,numpy as np,json,os
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
SRC='/tmp/art/orig/';OUT='/tmp/art/site/'
P=json.load(open('/tmp/art/figs.json'));SK={'wv_b1','wv_b2'}
def one(f):
    im=cv2.imread(SRC+f+'.webp');H,W=im.shape[:2];hole=np.zeros((H,W),np.uint8);info={}
    for n,(ff,poly,e) in P.items():
        if ff!=f or n in SK: continue
        x0,y0,x1,y1=[int(v) for v in np.load(OUT+n+'.npy')];a=cv2.imread(OUT+f'm_{n}.png',0);c=im[y0:y1,x0:x1].astype(int);b,g,r=c[...,0],c[...,1],c[...,2]
        full=a.copy()
        if n.startswith('hb'):  # keep only the ink and lantern colours, not the river between them
            key=((b-r)>28)&(b>95);a=np.where(key,0,a).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((3,3)));k,l,st,_=cv2.connectedComponentsWithStats(a);a=np.where(np.isin(l,[i for i in range(1,k) if st[i,4]>60]),255,0).astype(np.uint8)
        hole[y0:y1,x0:x1]|=cv2.dilate(full if not n.startswith('hb') else a,np.ones((19,19)))
        al=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))) if not n.startswith('hb') else a,(0,0),.9)
        ix=nd.distance_transform_edt(a<200,return_distances=False,return_indices=True);cc=c[ix[0],ix[1]].astype(np.uint8)
        ys,xs=np.where(al>8);Y0,Y1,X0,X1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        s=np.dstack([cc,al])[Y0:Y1,X0:X1];cv2.imwrite(OUT+f's_{n}.png',s);info[n]=[round(v,5) for v in ((x0+X0)/W,(y0+Y0)/H,(X1-X0)/W,(Y1-Y0)/H)]
    for n,(ff,poly,e) in P.items():
        if ff==f and n not in SK and f!='shono':
            t=np.zeros((H,W),np.uint8);cv2.fillPoly(t,[np.array([[x/100*W,y/100*H] for x,y in poly],np.int32)],255);hole|=cv2.dilate(t,np.ones((23,23)))
    E={'hanabi':[[66,84.2],[71,85],[77,85.8],[80,88.8],[69,88.8]],'katada':[[17,83],[32,85],[35,62],[37.5,50.5],[40,50.5],[47,72],[52,87],[57,85],[57,97],[33,95],[18,87]]}.get(f)
    if E: cv2.fillPoly(hole,[np.array([[x/100*W,y/100*H] for x,y in E],np.int32)],255)
    if 0: hole[int(.80*H):int(.965*H),int(.19*W):int(.62*W)]=np.maximum(hole[int(.80*H):int(.965*H),int(.19*W):int(.62*W)],0)
    ys,xs=np.where(hole>0);k=.5;sm=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);hm=cv2.resize(hole,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    lab=cv2.cvtColor(sm,cv2.COLOR_BGR2Lab);dst=np.zeros_like(lab)
    cv2.setRNGSeed(5);cv2.xphoto.inpaint(lab,255-hm,dst,cv2.xphoto.INPAINT_SHIFTMAP);r=cv2.resize(cv2.cvtColor(dst,cv2.COLOR_Lab2BGR),(W,H),interpolation=cv2.INTER_CUBIC)
    if f=='hanabi':
        a,b=int(.02*W),int(.18*W);st=im[:,a:b];t=np.hstack([st,st[:,::-1]]*5)[:,:W];r[int(.825*H):]=t[int(.825*H):]
    w=cv2.GaussianBlur(cv2.dilate(hole,np.ones((5,5))),(0,0),2)[...,None]/255.;o=(im*(1-w)+r*w).astype(np.uint8);cv2.imwrite(OUT+f'p_{f}.png',o);return info
if __name__=='__main__':
    os.makedirs('/tmp/art/orig',exist_ok=True)
    if not os.path.exists(SRC+'shono.webp'): os.system('cp /home/user/pixel-portfolio/ukiyo/art/{shono,ejiri,hanabi,katada,redfuji}.webp /tmp/art/orig/') or os.system("bash -c 'cp /home/user/pixel-portfolio/ukiyo/art/{shono,ejiri,hanabi,katada,redfuji}.webp /tmp/art/orig/'")
    I=json.load(open(OUT+'info.json'))
    with ProcessPoolExecutor(4) as ex:
        for i in ex.map(one,sys.argv[1:]): I.update(i)
    json.dump(I,open(OUT+'info.json','w'));print(I)
    v=[cv2.imread(OUT+f'p_{f}.png') for f in ['shono','ejiri','katada','hanabi']];v[3]=v[3][int(v[3].shape[0]*.6):];v=[cv2.resize(x,(900,620)) for x in v];cv2.imwrite(OUT+'plates.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
