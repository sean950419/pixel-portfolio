"""Crop the three opening prints. Met object ids; files from storage.googleapis.com/gcs-public-data--met/{id}/0.jpg
usage: build_prints.py <folder with the jpgs>"""
import sys
from PIL import Image
for k,b,n,w in [('57007',(.03,.045,.97,.955),'redfuji',2200),('45434',(.004,.012,.994,.985),'wave',2200),('36521',(.085,.135,.915,.915),'shono',2200)]:
    im=Image.open(f'{sys.argv[1]}/{k}.jpg').convert('RGB');W,H=im.size;im=im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)));im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);im.save(f'art/{n}.webp',quality=77,method=5);print(n,im.size)
