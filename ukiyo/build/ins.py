import cv2,numpy as np
from PIL import Image
from scipy import ndimage as nd
def crop(f,b,tw,th):
    im=Image.open(f'/tmp/art/an/{f}.jpg').convert('RGB');sx,sy=im.width/tw,im.height/th
    return np.asarray(im.crop([int(b[0]*sx),int(b[1]*sy),int(b[2]*sx),int(b[3]*sy)]))[...,::-1].copy()
def pm(sh,p):
    m=np.zeros(sh[:2],np.uint8);cv2.fillPoly(m,[np.array([[x/100*sh[1],y/100*sh[0]] for x,y in p],np.int32)],255);return m
def out(n,a,al):
    ys,xs=np.where(al>8);s=np.dstack([a,al])[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(f'/tmp/art/site/s_{n}.png',s);print(n,s.shape);return s
a=crop(37291,(68,88,125,134),246,169)
W=[[[3,52],[10,47],[25,43.5],[38,43],[45,48],[48,55],[40,54],[25,55.5],[10,60],[4,57]],[[6,73],[12,66],[22,59],[33,55],[42,55],[47,59],[43,62],[32,66],[18,75],[9,77]],[[50,49],[57,47],[66,50],[78,58],[91,71],[92,76],[86,78],[75,74],[62,66],[53,60]],[[50,60],[55,59],[65,65],[76,76],[83,88],[81,94],[74,92],[62,81],[53,69]]]
B=[[72.5,14],[71,21],[62,36.5],[55,47],[52.5,55],[53,62],[49,67],[46.5,76],[43,81],[38,79],[35.5,73],[36.5,68],[42,62],[46,55],[48,47],[53,36],[60,26],[68,16]]
w=np.zeros(a.shape[:2],np.uint8)
for p in W:w|=pm(a.shape,p)
b=pm(a.shape,B);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(float);bg=cv2.GaussianBlur(g,(0,0),30);ink=np.clip((225-g)/90,0,1)
al=np.maximum(b/255.,w/255.*(.42+.58*ink));al=cv2.GaussianBlur(al,(0,0),1);out('tombo',np.clip(a*1.0,0,255).astype(np.uint8),(al*255).astype(np.uint8))
a=crop(37286,(68,34,120,72),246,168);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);l=(g<150).astype(np.uint8)*255;l=cv2.morphologyEx(cv2.dilate(l,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((15,15)));k,lb,st,_=cv2.connectedComponentsWithStats(l);l=np.where(lb==1+np.argmax(st[1:,4]),255,0).astype(np.uint8)
f=nd.binary_fill_holes(l>0);f=cv2.erode(f.astype(np.uint8)*255,np.ones((3,3)))
ak=a.astype(float);ak=ak*np.array([1.0,1.0,1.0]);out('cho',np.clip(ak,0,255).astype(np.uint8),cv2.GaussianBlur(f,(0,0),1))
