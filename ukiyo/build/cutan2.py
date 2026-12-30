import numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
C={'carp':(54158,(20,2,245,268),(246,269),[[50,15],[55,7],[61,1.5],[70,.5],[80,.5],[86,4],[91,4.5],[93,8],[90,20],[88.5,26],[95,28],[99.5,32],[97,37],[87,39],[85,55],[80,67],[90,68],[95,73],[91,77],[78,77],[71,76],[68,86],[60,90],[52,92],[45,98],[38,99],[20,98],[0,97],[0,87],[12,89],[16,86],[9,81],[13,78],[24,79],[30,87],[37,82],[44,79.5],[39,77],[42,70],[42,60],[41,52],[44,42],[41,38],[43,30],[46,24]],5),
'katsuo':(55900,(4,24,240,155),(246,172),[[4,91],[12,72],[27,52],[38,40],[48,30],[53,33],[62,28],[64,32],[80,30],[84,18],[85.5,4],[87,9],[86,26],[90,33],[97,38],[88,37],[83,34],[78,46],[70,57],[60,70],[50,82],[38,87],[20,92],[7,96]],5),
'tai':(55909,(4,28,228,150),(246,169),[[4,61],[8,57],[5,52],[7,42],[14,40],[22,38],[35,37],[48,37],[60,46],[72,60],[82,69],[97,68],[93,79],[97,89],[84,81],[72,82],[60,91],[50,95],[42,93],[35,91],[24,85],[14,78],[13,70],[5,64]],4),
'swallow':(54613,(28,155,125,257),(228,310),None,0),
'goose2':(36742,(4,142,80,250),(108,310),[[5,22],[10,24],[21,31],[32,43],[45,42],[56,41],[60,30],[72,20],[86,11],[78,26],[87,27],[86,36],[82,45],[91,49],[87,57],[80,60],[73,60],[60,72],[52,79],[43,82],[36,88],[29,95],[26,92],[27,82],[33,79],[45,78],[49,71],[47,62],[37,57],[26,48],[12,33]],3),
'tombo':(37291,(68,88,125,134),(246,169),None,0),
'cho':(37286,(66,34,112,70),(246,168),None,0)}
A={'tombo':[[21,56],[45,44],[33,60]]}
o=np.zeros((900,2000,3),np.uint8)
def crop(k):
    f,b,(tw,th),p,e=C[k];im=Image.open(f'/tmp/art/an/{f}.jpg').convert('RGB');sx,sy=im.width/tw,im.height/th
    c=im.crop([int(b[0]*sx),int(b[1]*sy),min(im.width,int(b[2]*sx)),min(im.height,int(b[3]*sy))]);c.thumbnail((1100,1100));return np.asarray(c)[...,::-1].copy(),p,e
def poly(sh,p):
    m=np.zeros(sh[:2],np.uint8);cv2.fillPoly(m,[np.array([[x/100*sh[1],y/100*sh[0]] for x,y in p],np.int32)],255);return m
def big(q,n=1):
    k,l,st,_=cv2.connectedComponentsWithStats(q);return np.where(l==1+np.argmax(st[1:,4]),255,0).astype(np.uint8)
def main():
    for i,k in enumerate(C):
        a,p,e=crop(k);H,W=a.shape[:2]
        if k in('tombo','cho'):
            cv2.imwrite(f'/tmp/art/site/raw_{k}.png',a);continue
        if p:
            m=poly(a.shape,p);d=cv2.distanceTransform(m,2,5);D=cv2.distanceTransform(255-m,2,5);r=W/100
            g=np.where(d>e*r,1,np.where(d>0,3,np.where(D<1.2*r,2,0))).astype(np.uint8)
            cv2.grabCut(a,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);q=((g&1)*255).astype(np.uint8);q=nd.binary_fill_holes(q>0).astype(np.uint8)*255
        else: q=cv2.imread(f'/tmp/art/site/a_{k}.png',-1)[...,3];q=cv2.resize(q,(W,H));q=((q>127)*255).astype(np.uint8)
        q=big(q);al=cv2.GaussianBlur(cv2.erode(q,np.ones((3,3))),(0,0),1)
        # bleed colour outwards so edges have no paper halo
        inn=al>250;ix=nd.distance_transform_edt(~inn,return_distances=False,return_indices=True);a=a[ix[0],ix[1]]
        ys,xs=np.where(al>8);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();s=np.dstack([a,al])[y0:y1+1,x0:x1+1]
        cv2.imwrite(f'/tmp/art/site/s_{k}.png',s);print(k,s.shape)
        v=s[...,:3].copy();t=s[...,3:]/255.;v=(v*t+np.array([200,60,200])*(1-t)).astype(np.uint8);h=440/max(v.shape[:2]);v=cv2.resize(v,None,fx=h,fy=h);y,x=i//4*450,i%4*500;o[y:y+v.shape[0],x:x+v.shape[1]]=v
    # insects are line art on paper: body from colour, wings translucent
    for i,k in enumerate(['tombo','cho']):
        v=cv2.imread(f'/tmp/art/site/raw_{k}.png');v=cv2.resize(v,(490,440))
        for t in range(1,10): cv2.line(v,(49*t,0),(49*t,440),(255,0,255));cv2.line(v,(0,44*t),(490,44*t),(255,0,255));cv2.putText(v,str(t*10),(49*t,12),0,.4,(0,0,255));cv2.putText(v,str(t*10),(0,44*t),0,.4,(0,0,255))
        o[450:890,1000+i*500:1490+i*500]=v
    cv2.imwrite('/tmp/art/site/ancut2.jpg',o)
if __name__=='__main__':main()
