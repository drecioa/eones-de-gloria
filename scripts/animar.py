#!/usr/bin/env python3
# Prepara las imágenes de las animaciones de batalla: recorta el margen transparente y las deja en 256 px de lado mayor.
# Uso: python3 scripts/animar.py <carpeta con los PNG> public/animaciones
import glob, os, sys
from PIL import Image

T = 256
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.png'))):
    im = Image.open(f).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
    k = T / max(im.size)
    im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).save(
        os.path.join(sys.argv[2], os.path.basename(f)[:-4] + '.webp'), quality=88)
