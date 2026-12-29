import numpy as np, onnxruntime as ort
from PIL import Image,ImageFilter
from scipy import ndimage as nd
s=ort.InferenceSession('/tmp/art/isnet.onnx',providers=['CPUExecutionProvider']); inp=s.get_inputs()[0].name
def mask(im):
    a=np.asarray(im.convert('RGB').resize((1024,1024)),np.float32)/255-.5
    m=s.run(None,{inp:a.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    return Image.fromarray((m*255).astype('uint8')).resize(im.size,3)
def rot(p): return Image.open(p).convert('RGB').rotate(-90,expand=True)
A='/tmp/art/'
src={'anchi':(rot(A+'dino/c_0218.webp'),(.13,.1,.92,.88)),
'stego':(rot(A+'dino/c_0270.webp'),(.16,.1,.86,.86)),
'ptero':(rot(A+'dino/c_0312.webp'),(.13,.3,.9,.8)),
'bronto':(rot(A+'dino/p96_0108.webp'),(.1,.08,.92,.84)),
'crowfly':(Image.open(A+'met/54640.jpg').convert('RGB'),(.04,.1,.96,.82)),
'crowsit':(Image.open(A+'met/54618.jpg').convert('RGB'),(.03,.08,.98,.78)),
'loco':(Image.open(A+'met/73551.jpg').convert('RGB'),(.14,.35,.88,.93)),
'lantern':(Image.open(A+'met/56689.jpg').convert('RGB'),(.02,.04,.98,.42)),
'arch':(Image.open(A+'dino/arch.webp').convert('RGB'),(0,0,1,1))}
for k,(im,b) in src.items():
    w,h=im.size; c=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))); m=mask(c); print(k,c.size)
    c.save(f'{A}cut/{k}_src.png'); m.save(f'{A}cut/{k}_m.png')
c=Image.new('RGB',(1800,1500),(230,60,60))
for i,k in enumerate(src):
    im=Image.open(f'{A}cut/{k}_src.png');im.putalpha(Image.open(f'{A}cut/{k}_m.png'));im.thumbnail((590,490));c.paste(im,(i%3*600,i//3*500),im)
c.save(A+'cuts.png')
