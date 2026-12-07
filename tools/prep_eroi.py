#!/usr/bin/env python3
# Sprite e ritratti degli eroi (ZIP di ChatGPT) -> assets/h_<nome>.webp (9x2 celle 112x96) e assets/hr_<nome>.webp (ritratto 256x320)
# Uso: python3 prep_eroi.py <cartella png> <cartella assets>
import sys,os
from PIL import Image
src,dst=sys.argv[1:3]
N=['bettinzone','fabbro','duca','stria','astario','custode','ecia','spada','ascia','martello','lancia','arco','fionda','bastone']
for n in N:
    s=Image.open(os.path.join(src,'eroe-%s-sprite.png'%n)).convert('RGBA')
    if s.size!=(2016,384): s=s.resize((2016,384),Image.LANCZOS)
    s.resize((1008,192),Image.LANCZOS).save(os.path.join(dst,'h_%s.webp'%n),quality=85,method=6)
    r=Image.open(os.path.join(src,'eroe-%s-ritratto.png'%n)).convert('RGB').resize((256,320),Image.LANCZOS)
    r.save(os.path.join(dst,'hr_%s.webp'%n),quality=80,method=6)
print('ok')
