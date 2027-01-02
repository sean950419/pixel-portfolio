import cv2,numpy as np,json
from PIL import Image
from scipy import ndimage as nd
O='/tmp/art/site/';A='/home/user/pixel-portfolio/ukiyo/art/'
def sv(im,n,q=82,mx=None,**k):
    if mx and max(im.size)>mx: im.thumbnail((mx,mx),Image.LANCZOS)
    im.save(A+n+'.webp',quality=q,method=5,**k)
Image.open(O+'redfuji_l.png').save(A+'redfuji_l.webp',lossless=True,method=6)
sv(Image.open(O+'seg.jpg'),'redfuji_f',70,1200)
for f in ['shono','ejiri','hanabi','katada']: sv(Image.open(O+f'p_{f}.png'),f,77)
def L(p): return Image.open(p).convert('RGBA')
for n,m in dict(carp=900,katsuo=760,tai=620,swallow=620,goose2=760,cho=420).items(): sv(L(O+f's_{n}.png'),'an_'+n.rstrip('2'),82,m)
s=cv2.imread(O+'s_tombo.png',-1);k=cv2.imread(O+'k_tombo.png',-1);s[...,3]=np.where(s[...,3]>250,k[...,3],s[...,3]);cv2.imwrite(O+'t.png',s);sv(L(O+'t.png'),'an_tombo',84,640)
for n in ['kago','down','kt_s']: sv(L(O+f'k_{n}.png'),'fg_'+n,82)
for n in ['ej_b','ej_c','ej_d','kt_b']: sv(L(O+f's_{n}.png'),'fg_'+n,82)
h=[cv2.imread(O+f's_hb_{c}.png',-1) for c in 'yabcdef'];Wd=max(x.shape[1] for x in h);y=0;at={};im=np.zeros((sum(x.shape[0]+4 for x in h),Wd,4),np.uint8)
for c,x in zip('yabcdef',h): im[y:y+x.shape[0],:x.shape[1]]=x;at[c]=[0,round(y/im.shape[0],4),round(x.shape[1]/Wd,4),round(x.shape[0]/im.shape[0],4)];y+=x.shape[0]+4
cv2.imwrite(O+'t.png',im);sv(L(O+'t.png'),'fg_boats',84);json.dump(at,open(O+'boats.json','w'));print(at,im.shape)
# the brush (Met 39678)
b=Image.open('/tmp/art/an/39678.jpg').convert('RGB');w,hh=b.size;b=b.crop((int(.32*w),int(.10*hh),int(.45*w),int(.90*hh)));a=np.asarray(b).astype(float);bg=np.median(a[:, :12].reshape(-1,3),0);d=np.abs(a-bg).max(2);d2=a.max(2)-a.min(2);m=(d2>30)|(a.mean(2)<150);m=nd.binary_fill_holes(nd.binary_closing(m,iterations=3));l,k=nd.label(m);z=nd.sum(m,l,range(1,k+1));m=l==1+int(np.argmax(z));ys,xs=np.where(m);print('brush',b.size,ys.min(),ys.max(),xs.min(),xs.max())
yy=np.arange(a.shape[0])[:,None,None]/ys.max();dk=np.clip((yy-.86)/.06,0,1);a=a*(1-dk*.86);al=nd.gaussian_filter(m.astype(float),1)*255
im=Image.fromarray(np.dstack([a,al]).astype('uint8'),'RGBA').crop((xs.min()-2,ys.min()-2,xs.max()+3,ys.max()+3));sv(im,'brush',86,900);Image.open(A+'brush.webp').rotate(90,expand=True).save(O+'t2.png')
