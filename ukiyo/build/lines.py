import cv2,numpy as np
from scipy import ndimage as nd
from skimage import measure
im=cv2.imread('/tmp/art/orig/redfuji.webp');im=cv2.resize(im,(1650,1101),interpolation=cv2.INTER_AREA);H,W=im.shape[:2]
s=cv2.pyrMeanShiftFiltering(im,9,22);s=cv2.bilateralFilter(s,9,30,7)
Z=cv2.cvtColor(s,cv2.COLOR_BGR2Lab).reshape(-1,3).astype(np.float32);rng=np.random.default_rng(1);cv2.setRNGSeed(2)
_,l,c=cv2.kmeans(Z[rng.choice(len(Z),60000)],8,None,(3,40,.5),4,cv2.KMEANS_PP_CENTERS)
L=np.argmin(((Z[:,None]-c[None])**2).sum(2),1).reshape(H,W).astype(np.uint8)
cc=cv2.cvtColor(c[None].astype(np.uint8),cv2.COLOR_Lab2BGR)[0];print(cc[:,::-1].tolist())
L=cv2.medianBlur(L,7)
cv2.imwrite('site/seg.jpg',cc[L]);np.save('site/seg.npy',L);cv2.imwrite('site/fuji.jpg',im)
