# Uso: python3 scripts/enmarcar.py <carpeta con los PNG> public/ilustraciones   (necesita Pillow)
# Reduce cada imagen a 256 px y le pone el mismo marco de esquinas redondas que el resto de iconos:
# dorado, o azul claro en las pasivas (`-pasiva`), para distinguirlas de las habilidades que se pulsan.
import sys, glob, os
from PIL import Image, ImageDraw
T, S = 256, 4
N = T * S
k = N / 100
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    im = Image.open(f).convert('RGB').resize((N, N), Image.LANCZOS)
    mascara = Image.new('L', (N, N), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([1 * k, 1 * k, 99 * k, 99 * k], radius=18 * k, fill=255)
    im.putalpha(mascara)
    ImageDraw.Draw(im).rounded_rectangle([1 * k, 1 * k, 99 * k, 99 * k], radius=18 * k, outline='#8fc1ff' if f.endswith('-pasiva.png') else '#e2b23c', width=round(4 * k))
    im = im.resize((T, T), Image.LANCZOS)
    im.save(os.path.join(sys.argv[2], os.path.basename(f)[:-4] + '.webp'), quality=88)
