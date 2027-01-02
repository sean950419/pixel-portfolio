import sys,numpy as np,cv2
sys.path.insert(0,'/tmp/art')
import onnxruntime as ort
from PIL import Image
s=ort.InferenceSession('/tmp/art/isnet.onnx',providers=['CPUExecutionProvider']);inp=s.get_inputs()[0].name
def mask(im):
    a=np.asarray(im.resize((1024,1024)),np.float32)/255-.5;m=s.run(None,{inp:a.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min());return np.asarray(Image.fromarray((m*255).astype('uint8')).resize(im.size,3))
C={'swallow':(54613,(28,155,125,257),(228,310)),'sw2':(56944,(30,38,108,115),(113,310)),'sw3':(56944,(6,140,78,238),(113,310)),'sw4':(56944,(26,100,90,155),(113,310)),
'goose':(36742,(26,62,108,152),(108,310)),'goose2':(36742,(4,142,80,250),(108,310)),'carp':(54158,(20,2,245,268),(246,269)),'katsuo':(55900,(4,24,240,155),(246,172)),'tai':(55909,(4,28,228,150),(246,169)),'bora':(55898,(2,35,240,145),(246,169)),
'tombo':(37291,(80,88,125,134),(246,169)),'cho':(37286,(68,36,106,68),(246,168)),'tombo2':(37286,(126,18,168,62),(246,168))}
o=np.zeros((3*400,5*400,3),np.uint8)
for i,(k,(f,b,(tw,th))) in enumerate(C.items()):
    im=Image.open(f'an/{f}.jpg').convert('RGB');sx,sy=im.width/tw,im.height/th;c=im.crop([int(b[0]*sx),int(b[1]*sy),min(im.width,int(b[2]*sx)),min(im.height,int(b[3]*sy))]);c.thumbnail((1300,1300))
    m=mask(c);a=np.asarray(c)[...,::-1].copy();g=np.where(m>200,1,np.where(m>90,3,np.where(m>12,2,0))).astype(np.uint8)
    cv2.grabCut(a,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);q=((g&1)*255).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(q);q=np.where(l==1+np.argmax(st[1:,4]),255,0).astype(np.uint8)
    cv2.imwrite(f'site/a_{k}.png',np.dstack([a,q]));v=a.copy();v[q==0]=(200,60,200);h=400/max(v.shape[:2]);v=cv2.resize(v,None,fx=h,fy=h);y,x=i//5*400,i%5*400;o[y:y+v.shape[0],x:x+v.shape[1]]=v[:400,:400];cv2.putText(o,k,(x+5,y+390),0,.8,(255,255,255),2)
cv2.imwrite('site/ancut.jpg',o)
