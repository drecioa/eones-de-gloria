# Uso: python3 scripts/piezas.py <carpeta con los PNG> public/piezas   (necesita Pillow)
# Reduce cada pieza (`<tipo>-<grado>.png`) a 192 px, la recorta en círculo y le pone el aro del color de su grado.
import sys, glob, os
from PIL import Image, ImageDraw
# Los mismos colores que GRADOS en src/arte/medallon.ts.
COLORES = ['#6f7a8c', '#c8703a', '#e9eef5', '#25c2c9', '#2c47c4', '#cfa3ff', '#d8358c', '#f6c42b', '#ff7a1a', '#fff3cf']
T, S = 192, 4
N = T * S
k = N / 100
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    nombre = os.path.basename(f)[:-4]
    im = Image.open(f).convert('RGB').resize((N, N), Image.LANCZOS)
    mascara = Image.new('L', (N, N), 0)
    ImageDraw.Draw(mascara).ellipse([1 * k, 1 * k, 99 * k, 99 * k], fill=255)
    im.putalpha(mascara)
    ImageDraw.Draw(im).ellipse([1 * k, 1 * k, 99 * k, 99 * k], outline=COLORES[int(nombre.split('-')[1]) - 1], width=round(6 * k))
    im.resize((T, T), Image.LANCZOS).save(os.path.join(sys.argv[2], nombre + '.webp'), quality=88)
