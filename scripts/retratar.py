# Uso: python3 scripts/retratar.py <carpeta con los <id>-retrato.png> public/retratos   (necesita Pillow)
# De cada retrato vertical saca dos archivos: <id>.webp, el torso para el detalle, y <id>-medallon.webp,
# la cabeza recortada en círculo con el aro del color de su papel, igual que los medallones dibujados.
import sys, glob, os, re
from PIL import Image, ImageDraw
COLOR_PAPEL = {'Apoyo': '#4f8fe6', 'Atacante': '#e05a4f', 'Tanque': '#9aa7b8', 'Control': '#a070d8', 'Sanadora': '#58b98a'}
TINTA = '#15131f'
# Centro de la cara (x, y) y lado del recorte, en fracciones del ancho. Solo para quien no encaja en el recorte normal.
RECORTE = {'anubis': (0.47, 0.37, 0.62), 'medusa': (0.44, 0.38, 0.62), 'odin': (0.5, 0.37, 0.62), 'tomoe': (0.55, 0.36, 0.6),
           # Los de tocado alto tienen la cara más abajo: con el recorte normal el medallón acababa en el mentón.
           'batu': (0.5, 0.44, 0.62), 'subotai': (0.52, 0.45, 0.62), 'khutulun': (0.5, 0.44, 0.62), 'chamana': (0.5, 0.54, 0.62),
           'moctezuma': (0.5, 0.53, 0.62), 'cuauhtemoc': (0.51, 0.53, 0.62), 'jaguar': (0.5, 0.53, 0.62), 'huitzilopochtli': (0.5, 0.53, 0.62),
           'quetzalcoatl': (0.5, 0.55, 0.62), 'tezcatlipoca': (0.5, 0.55, 0.62), 'zeus': (0.5, 0.42, 0.62)}
aqui = os.path.dirname(os.path.abspath(__file__))
PAPEL = dict(re.findall(r"h\('(\w+)', '[^']*', '[^']*', '(\w+)'", open(os.path.join(aqui, '../src/reglas/heroes.ts'), encoding='utf-8').read()))
T, S = 256, 4
N = T * S
k = N / 100
for f in sorted(glob.glob(sys.argv[1] + '/*-retrato.png')):
    id = os.path.basename(f)[:-len('-retrato.png')]
    im = Image.open(f).convert('RGB')
    w = im.width
    im.resize((512, round(512 * im.height / w)), Image.LANCZOS).save(os.path.join(sys.argv[2], id + '.webp'), quality=85)
    cx, cy, lado = RECORTE.get(id, (0.5, 0.33, 0.6))
    x, y, l = (cx - lado / 2) * w, max(0, (cy - lado / 2) * w), lado * w
    cara = im.resize((round(84 * k), round(84 * k)), Image.LANCZOS, box=(x, y, x + l, y + l))
    m = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.ellipse([1 * k, 1 * k, 99 * k, 99 * k], fill=TINTA)
    d.ellipse([3 * k, 3 * k, 97 * k, 97 * k], fill=COLOR_PAPEL[PAPEL[id]])
    d.ellipse([7 * k, 7 * k, 93 * k, 93 * k], fill=TINTA)
    mascara = Image.new('L', cara.size, 0)
    ImageDraw.Draw(mascara).ellipse([1 * k, 1 * k, 83 * k, 83 * k], fill=255)
    m.paste(cara, (round(8 * k), round(8 * k)), mascara)
    m.resize((T, T), Image.LANCZOS).save(os.path.join(sys.argv[2], id + '-medallon.webp'), quality=88)
