import numpy as np
from PIL import Image
a=np.asarray(Image.open('/tmp/art/site/redfuji_l.png').convert('RGB')).copy();a[...,0]=np.round(a[...,0]/17.)*17;a[...,1]=np.round(a[...,1]/3.)*3;a[...,2]=0
z=(a[...,0]==0);
# far from any line the time does not matter: flatten it so the file is small
from scipy import ndimage as nd
d=nd.distance_transform_edt(z);a[d>4]=(0,255,0)
Image.fromarray(a).save('/home/user/pixel-portfolio/ukiyo/art/redfuji_l.webp',lossless=True,method=6)
