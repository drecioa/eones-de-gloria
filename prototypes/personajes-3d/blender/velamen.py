# Velamen: pinta en una sola textura las velas, las banderas y las vergas de un barco. Los emblemas salen de los retratos del propio juego.
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
RETRATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/retratos/')
LADO = 1024
SITIOS = dict(mayor=(4, 4, 604, 564), menor=(620, 4, 1020, 384), lisa=(620, 400, 1020, 780), bandera=(4, 580, 404, 840), gallardete=(4, 856, 404, 936), madera=(424, 580, 484, 1020), bambu=(504, 580, 564, 1020))
ATLAS = {k: tuple((v + d) / LADO for v, d in zip(c, (2, 2, -2, -2))) for k, c in SITIOS.items()}
azar = np.random.default_rng(7)
CRUDO, ROJO, NEGRO, HUESO = (214, 200, 170), (150, 22, 20), (38, 34, 36), (150, 150, 134)

def ruido(w, h, celda, capas=4):
    s = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(capas):
        c = max(1, celda >> i); im = Image.fromarray((azar.random((h // c + 3, w // c + 3)) * 255).astype(np.uint8)).resize((w + 2 * c, h + 2 * c), 3)
        s += a * np.asarray(im, np.float32)[:h, :w] / 255; t += a; a *= .55
    return s / t
def color(im, c): return Image.new('RGB', im.size, c)
def lienzo(w, h, c, dibujo=None, rota=0, paños=9, sucio=.30):
    """Tela cosida a paños, con sus rizos, sus relingas y su mugre. rota: cuánto está hecha jirones."""
    im = Image.new('RGB', (w, h), c)
    if dibujo: dibujo(im)
    a = np.asarray(im, np.float32); y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h
    k = .90 + .16 * ruido(w, h, 90) - sucio * .6 * np.clip(ruido(w, h, 140) * 2.2 - 1.05, 0, 1) - .10 * v
    k *= 1 + .05 * (ruido(w // 2 * 2, h, 3, 1) - .5) * 2
    f = (u * paños) % 1; k *= 1 - .22 * np.exp(-((f - .5) * w / paños / 1.6) ** 2) + .05 * np.exp(-(((f - .56) * w / paños) / 2) ** 2)
    for r in (.24, .46): k *= 1 - .16 * np.exp(-((v - r) * h / 2.2) ** 2)
    borde = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); k *= np.where(borde < 5, .62, 1) * (1 - .10 * np.exp(-borde / 22))
    al = np.full((h, w), 255, np.uint8)
    if rota:
        tira = np.asarray(Image.fromarray((azar.random((3, max(4, w // 22))) * 255).astype(np.uint8)).resize((w, h), 3), np.float32) / 255
        n = ruido(w, h, 60, 5); jiron = (v > 1 - rota * (.10 + .9 * tira) + .10 * (n - .5)); agujero = (n > .80 - .10 * rota) & (borde > 14) & (v > .15)
        canto = np.asarray(Image.fromarray(((jiron | agujero) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255; k *= 1 - .5 * canto; al[jiron | agujero] = 0
        for _ in range(4):  # remiendos
            px, py, pl = int(azar.uniform(.1, .8) * w), int(azar.uniform(.1, .5) * h), int(w * .11); k[py:py + pl, px:px + pl] *= 1.5; k[py:py + pl, px:px + 2] *= .4; k[py:py + 2, px:px + pl] *= .4
    return Image.fromarray(np.dstack([np.clip(a * k[..., None], 0, 255).astype(np.uint8), al]), 'RGBA')

# --- emblemas
def recorte(nombre, esquinas, tam):
    """Endereza un trozo del retrato. esquinas: arriba izquierda, arriba derecha, abajo derecha, abajo izquierda."""
    a, b, c, d = esquinas; return Image.open(f'{RETRATOS}{nombre}.webp').convert('RGB').transform(tam, Image.Transform.QUAD, (*a, *d, *c, *b), 3)
def emblema(nombre, esquinas, clave, zona=(.08, .10, .92, .84), tinta=None, baja=.09):
    """Pasa a la tela solo el dibujo. clave(r, g, b) dice cuánto es dibujo (0 a 1); zona, dónde buscarlo."""
    def f(im):
        w, h = im.size; q = recorte(nombre, esquinas, im.size); r, g, b = (np.asarray(q, np.float32) / 255).transpose(2, 0, 1); m = np.clip(clave(r, g, b), 0, 1); y, x = np.mgrid[0:h, 0:w]
        m *= (x > zona[0] * w) & (x < zona[2] * w) & (y > zona[1] * h) & (y < zona[3] * h); m = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.8))
        im.paste(color(im, tinta) if tinta else q, (0, int(baja * h)), m)
    return f
def encoge(f, caja_):
    """Dibuja f dentro de una caja de la tela (proporciones), sin deformarla a toda la vela."""
    def g(im): w, h = im.size; x0, y0, x1, y1 = (int(v * (w, h)[i % 2]) for i, v in enumerate(caja_)); q = im.crop((x0, y0, x1, y1)); f(q); im.paste(q, (x0, y0))
    return g
def borgoña(im):
    """Aspa de Borgoña: dos troncos con los nudos cortados."""
    w, h = im.size; d = ImageDraw.Draw(im); g = h * .085
    for s in (1, -1):
        a, b = np.array([w * .08, h * (.5 - s * .42)]), np.array([w * .92, h * (.5 + s * .42)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); L = np.linalg.norm(b - a)
        d.polygon([tuple(p) for p in (a + n * g / 2, b + n * g / 2, b - n * g / 2, a - n * g / 2)], fill=(168, 20, 18))
        for i in range(7):
            for l in (1, -1): p = a + t * L * (i + .5 + .2 * l) / 7; d.polygon([tuple(q) for q in (p, p + t * g * .9 * (1 if i > 3 else -1) + n * l * g * 1.15, p + t * g * .55 * (1 if i > 3 else -1) + n * l * g * 1.35, p - t * g * .5 * (1 if i > 3 else -1) + n * l * g * .4)], fill=(168, 20, 18))
def sanjorge(g=.16, flor=False):
    def f(im):
        w, h = im.size; d = ImageDraw.Draw(im); q = g * min(w, h) / 2; c = (165, 24, 22); m = .10 if flor else 0
        d.rectangle((w / 2 - q, h * m, w / 2 + q, h * (1 - m)), fill=c); d.rectangle((w * m, h / 2 - q, w * (1 - m), h / 2 + q), fill=c)
        if flor:
            for x, y in ((w / 2, h * m), (w / 2, h * (1 - m))): d.polygon([(x - q * 2, y), (x + q * 2, y), (x + q, h / 2), (x - q, h / 2)], fill=c)
            for x, y in ((w * m, h / 2), (w * (1 - m), h / 2)): d.polygon([(x, y - q * 2), (x, y + q * 2), (w / 2, y + q), (w / 2, y - q)], fill=c)
    return f
def rayas(n, a):
    def f(im):
        w, h = im.size; d = ImageDraw.Draw(im)
        for i in range(0, n, 2): d.rectangle((w * i / n, 0, w * (i + 1) / n, h), fill=a)
    return f
def triskel(im):
    w, h = im.size; d = ImageDraw.Draw(im); R = min(w, h) * .20
    for k in range(3):
        a0 = k * 2 * math.pi / 3 - math.pi / 2; cx, cy = w * .42 + R * 1.0 * math.cos(a0), h / 2 + R * 1.0 * math.sin(a0); p = [(cx + R * .9 * (1 - t / 60) * math.cos(a0 + math.pi + t * .16), cy + R * .9 * (1 - t / 60) * math.sin(a0 + math.pi + t * .16)) for t in range(56)]; d.line(p, fill=(216, 176, 70), width=max(3, int(R * .24)), joint='curve')

ORO = lambda r, g, b: ((r + g) / 2 - b - .16) * 7
VELAS = {
    'galicia': dict(bandera=(CRUDO, borgoña)),
    'juncorojo': dict(mayor=((158, 24, 20), None), menor=((158, 24, 20), None)),
    'trirreme': dict(mayor=((78, 26, 96), emblema('trirreme', [(141, 207), (395, 171), (374, 370), (159, 358)], ORO, (.10, .08, .90, .80))), bandera=(ROJO, None)),
    'venganza': dict(lisa=((58, 50, 50), None, .26), mayor=((58, 50, 50), None, .22), menor=((58, 50, 50), None, .28), bandera=((20, 18, 20), encoge(emblema('venganza', [(296, 68), (366, 68), (366, 146), (296, 146)], lambda r, g, b: ((r + g + b) / 3 - .38) * 6, (0, 0, 1, 1), baja=0), (.08, .06, .62, .96)), .16)),
    'goldenhind': dict(mayor=(CRUDO, sanjorge(.13, True)), menor=(CRUDO, sanjorge(.14, True)), bandera=(CRUDO, sanjorge(.22))),
    'clewbay': dict(mayor=((26, 84, 40), emblema('clewbay', [(137, 197), (378, 170), (370, 362), (148, 353)], lambda r, g, b: (np.minimum(r, b) - .42) * 6, (.10, .06, .88, .76), (226, 224, 212))), bandera=((26, 84, 40), triskel), gallardete=((30, 96, 46), None)),
    'drakkar': dict(mayor=((222, 210, 188), rayas(11, (160, 26, 22)))),
    'naglfar': dict(mayor=(HUESO, None, .62), menor=(HUESO, None, .72), lisa=(HUESO, None, .72), gallardete=((168, 166, 148), None)),
    'argo': dict(mayor=((226, 214, 188), emblema('argo', [(121, 175), (388, 134), (374, 338), (134, 340)], lambda r, g, b: (r - b - .30) * 6, (.10, .10, .90, .64)))),
    'dromon': dict(mayor=((164, 24, 20), emblema('dromon', [(112, 262), (328, 149), (296, 362), (156, 368)], lambda r, g, b: (g - .34) * 6, (.14, .10, .86, .64))), bandera=(ROJO, None)),
    'barcasolar': dict(mayor=((236, 218, 176), emblema('barcasolar', [(130, 180), (329, 141), (306, 292), (122, 330)], lambda r, g, b: np.maximum((.74 - np.minimum(r, g)) * 5, (r - b - .42) * 5), (.02, .04, .87, .73))), menor=((236, 218, 176), None)),
    'shtandart': dict(bandera=((222, 168, 28), encoge(emblema('shtandart', [(283, 72), (362, 84), (354, 166), (275, 154)], lambda r, g, b: np.maximum((.50 - (r + g + b) / 3) * 8, (r - g - .34) * 6) * (b < r + .08), (.02, .02, .98, .98), baja=0), (.16, .04, .84, .98)))),
}
VELAS['dromon']['menor'] = VELAS['dromon']['mayor']
def pintar(barco, salida):
    hoja = Image.new('RGBA', (LADO, LADO), (90, 70, 45, 255)); telas = {'mayor': (CRUDO, None), 'menor': (CRUDO, None), 'lisa': (CRUDO, None), 'bandera': (ROJO, None), 'gallardete': (ROJO, None), **VELAS[barco]}
    for k, (x0, y0, x1, y1) in SITIOS.items():
        w, h = x1 - x0, y1 - y0
        if k in ('madera', 'bambu'):
            veta = np.asarray(Image.fromarray((azar.random((h // 40, w)) * 255).astype(np.uint8)).resize((w, h), 3), np.float32) / 255; c = np.array((104, 66, 36) if k == 'madera' else (150, 104, 46), np.float32) * (.45 if barco in ('venganza', 'naglfar') else 1)
            q = np.clip(c * (.65 + .6 * veta[..., None]), 0, 255).astype(np.uint8); q[::55, :] = q[::55, :] // 2; q = Image.fromarray(q).convert('RGBA')
        else: c, dib, *rota = telas[k]; q = lienzo(w, h, c, dib, *(rota or [0]), **({} if k in ('mayor', 'menor', 'lisa') else dict(paños=2, sucio=.15)))
        hoja.paste(q, (x0, y0))
    hoja.save(salida)
if __name__ == '__main__':
    import sys
    for b in sys.argv[2:] or VELAS: pintar(b, f'{sys.argv[1]}/velas_{b}.png')
