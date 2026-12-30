# Viste a Blas de Lezo según las vistas de Diego: casaca azul bordada de hojas de roble, chaleco y correas cruzadas, faja roja, tricornio, peluca con lazo, parche, pata de palo, pistola de chispa y la espada en su vaina a la cadera derecha.
from ropero import *
from mathutils import noise
from PIL import Image, ImageDraw
PX = ZO / 1403  # metros por píxel de la vista de frente: ojos en la fila 97 y suela en la 1500, con el centro en la columna 510
alt = lambda y: (1500 - y) * PX
interp = lambda *t: lambda y: interpola(t, y)[0]
AZUL, ORO_T = ((.006, .009, .032), (.015, .021, .074)), (.74, .345, .038)
material('pano_l', 'tela', *AZUL); material('pano_i', 'tela', *AZUL, limpio=True); material('calzon_l', 'tela', (.005, .008, .027), (.013, .018, .062)); material('oro_l', 'metal', (.46, .24, .045), (.92, .60, .17)); material('lienzo_l', 'tela', (.46, .41, .34), (.80, .74, .64))
for n in ('delante', 'detras', 'vuelta', 'chaleco', 'pieza', 'ala'): material('b_' + n, 'tela', *AZUL, dibujo=n, tinta=ORO_T, borde='CLIP', realce=3., brillo=1)
material('faja_l', 'tela', (.17, .008, .013), (.43, .026, .038)); material('correa_l', 'cuero', (.026, .014, .011), (.082, .044, .033)); material('bota_l', 'cuero', (.013, .013, .014), (.060, .058, .060), rug=(.30, .46)); material('suela_l', 'cuero', (.012, .010, .009), (.040, .032, .028)); material('parche_l', 'cuero', (.008, .008, .009), (.020, .019, .021), rug=(.46, .60))
material('roble_l', 'madera', (.080, .030, .010), (.29, .135, .048)); material('nogal_l', 'madera', (.050, .016, .006), (.18, .062, .024)); material('acero_l', 'metal', (.34, .35, .38), (.74, .75, .78)); material('hierro_l', 'metal', (.11, .11, .12), (.33, .33, .35)); material('vaina_l', 'cuero', (.022, .011, .009), (.080, .040, .031)); material('sangre_l', 'laca', (.16, .004, .004), (.34, .010, .008)); material('borla_l', 'tela', (.42, .22, .040), (.82, .50, .13))
ACABADO['detalle'] = (1.7, ['b_' + n for n in ('delante', 'detras', 'vuelta', 'chaleco', 'pieza', 'ala')]); ACABADO['piel'] = dict(valor=.84, sat=1.06, tinte=(1., .84, .72)); ACABADO['cejas'] = (.55, .52, .50); ACABADO['ojos'] = (.62, .52, .44)
CANAS = (.36, .325, .285); O_ = 'oro_l'; random.seed(11)
def linea(nombre, P, mat, r=.0013, peso=lana, cierra=False, lados=5): return pesar(tubo(nombre, P, r, mat, cierra, lados), peso)

# --- bordados: se dibujan en blanco y negro y hornear.py los pasa a hilo de oro
class Lienzo:
    def __init__(s, n, w, h): s.n, s.w, s.h = n, w, h; s.im = Image.new('L', (w * 2, h * 2)); s.d = ImageDraw.Draw(s.im)
    def fin(s): s.im.resize((s.w, s.h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{s.n}.png')
    def hoja(s, x, y, a, L, W):
        """Hoja de roble que nace en (x, y) y crece hacia el ángulo a, con sus lóbulos y el nervio."""
        q = lambda t, w: ((x + math.cos(a) * L * t - math.sin(a) * w) * 2, (y + math.sin(a) * L * t + math.cos(a) * w) * 2); T_ = [i / 36 for i in range(37)]
        an = lambda t: W * (.14 + math.sin(math.pi * min(1, .06 + t * .94)) ** .7) * (.34 + .66 * abs(math.sin(math.pi * (3 * t + .10))) ** .7) * (t < .999); P = [q(t, an(t)) for t in T_] + [q(t, -an(t)) for t in reversed(T_)]
        s.d.line(P + P[:1], fill=0, width=9, joint='curve'); s.d.polygon(P, fill=255); s.d.line([q(.05, 0), q(.72, 0)], fill=90, width=3)  # el filo oscuro separa las hojas que se pisan
    def rama(s, P, n, L, W, abre=.72, punta=True, lados=(1, -1), t0=.05):
        Q = [(tramo([p[0] for p in P], i / 60), tramo([p[1] for p in P], i / 60)) for i in range(61)]; X, Y = (suave([q[k] for q in Q], 12) for k in (0, 1)); s.d.line([(x * 2, y * 2) for x, y in zip(X, Y)], fill=235, width=max(4, round(W * .45)), joint='curve')
        for i in range(n):
            t = mezcla(t0, .93, i / max(1, n - 1)); k = min(59, int(t * 60)); a = math.atan2(Y[k + 1] - Y[k], X[k + 1] - X[k]); e = L * (1 - .22 * t)
            for j, l in enumerate(lados): kk = min(59, k + (30 // n) * j); s.hoja(X[kk], Y[kk], a + abre * l, e, W * e / L)
        if punta: s.hoja(X[59], Y[59], math.atan2(Y[60] - Y[57], X[60] - X[57]), L * .95, W * .95)
AP = interp((180, 46), (276, 52), (415, 72), (538, 94), (645, 116), (860, 134), (1010, 146))  # del centro al borde de la casaca, en píxeles
dl = Lienzo('delante', 1020, 1536)
for s in (1, -1):
    X = lambda y, d: 510 + s * (AP(y) + d); dl.rama([(X(y, 66), y) for y in (640, 580, 500, 420, 350, 296)], 6, 44, 13); dl.rama([(X(y, 62 + 26 * max(0, (y - 860) / 130) ** 2), y) for y in (985, 930, 860, 780, 700, 655)], 7, 46, 13); dl.rama([(X(975, 60), 978), (X(960, 95), 972), (X(940, 150), 945), (X(905, 190), 905)], 4, 44, 12)
dl.fin(); dt = Lienzo('detras', 1020, 1536)
for s in (1, -1):
    dt.rama([(510 + s * x, y) for x, y in ((66, 566), (64, 500), (72, 430), (92, 365), (104, 312))], 6, 48, 14); dt.rama([(510 + s * x, y) for x, y in ((62, 985), (92, 940), (98, 860), (82, 780), (66, 700))], 6, 52, 15); dt.rama([(510 + s * x, y) for x, y in ((66, 985), (120, 968), (170, 930), (196, 880))], 4, 48, 14)
dt.rama([(510, 570), (510, 520), (510, 470)], 3, 46, 14, .8); dt.fin()
b = Lienzo('vuelta', 512, 160)
for x in (4, 132, 260, 388): b.rama([(x, 120), (x + 40, 84), (x + 78, 78), (x + 112, 46)], 3, 44, 13)
b.fin(); b = Lienzo('chaleco', 1020, 1536)
for s in (1, -1): b.rama([(510 + s * x, y) for x, y in ((24, 585), (44, 556), (50, 520), (34, 484))], 3, 34, 10); b.rama([(510 + s * x, y) for x, y in ((34, 832), (62, 800), (80, 750), (84, 705))], 4, 48, 13); b.rama([(510 + s * x, y) for x, y in ((40, 836), (80, 828), (112, 806))], 2, 40, 11)
b.fin(); b = Lienzo('pieza', 256, 128); b.rama([(24, 64), (90, 64), (150, 64), (206, 64)], 4, 46, 14); b.fin()
b = Lienzo('ala', 1024, 200)  # el ala del tricornio desplegada: u da la vuelta desde el centro de delante
for c, s in ((0, 1), (1024, -1), (512, 1), (512, -1)): b.rama([(c + s * x, y) for x, y in ((206, 128), (170, 104), (130, 74), (94, 62), (66, 74))], 6, 36, 11)
b.fin()
def sitio(o, f):
    """Apunta en cada esquina de las caras su sitio en el dibujo: f(cara, punto) -> (x, y) de 0 a 1, con la y hacia abajo."""
    ca = o.data.color_attributes.get('dibujo') or o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER')
    for c in o.data.polygons:
        for q in c.loop_indices: x, y = f(c, o.data.vertices[o.data.loops[q].vertex_index].co); ca.data[q].color = (x, 1 - y, 0, 1)
def bordada(nombre, S, nu, nv, mat, peso, uv=lambda u, v: (u, v), g=.004, cierra=False):
    """Paño S(u, v) con el dibujo repartido por sus dos medidas."""
    o = rejilla(nombre, S, nu, nv, mat, cierra); k = KDTree((nu + 1) * (nv + 1)); [k.insert(S(i / nu, j / nv), i * (nv + 1) + j) for i in range(nu + 1) for j in range(nv + 1)]; k.balance()
    def f(c, p):
        i, j = divmod(k.find(p)[1], nv + 1); ic = divmod(k.find(c.center)[1], nv + 1)[0]; i += (nu if i - ic < -nu / 2 else -nu if i - ic > nu / 2 else 0); return uv(i / nu, j / nv)
    sitio(o, f); grosor(o if cierra else saca(o), g); pesar(o, peso); return o
def por_talle(detras):
    """Como de_frente, pero midiendo sobre la tela: en los costados el dibujo no se estira."""
    def f(c, p): y = 1500 - p.z / PX; q = math.hypot(p.x, p.y); a = abs(math.atan2(p.x, p.y if detras else -p.y)); m = 0 if detras else min(q * .98, AP(y) * PX); x = m + q * (a - math.asin(m / q)); return (.5 + math.copysign(x, p.x) * (-1 if detras else 1) / PX / 1020, y / 1536)
    return f
de_frente = lambda c, p: (.5 + p.x / PX / 1020, (1500 - p.z / PX) / 1536)

# --- calzón ceñido bajo la rodilla
def vuelo(c, n): y = 1500 - c.z / PX; return .020 * math.exp(-((y - 1045) / 62) ** 2) + (.004 * math.sin((c.z + .35 * abs(c.x) * (1 if c.y < 0 else -1)) * 88 + 40 * c.y) + .012 * noise.noise(V((c.x * 9, c.y * 9, c.z * 24)))) * paso(900, 1000, y) * (1 - paso(1110, 1140, y)) + .004 * noise.noise(c * 11)
prenda('calzones', 'calzon_l', alt(1152), alt(690), .012, -9, (.085, .10), 7, vuelo); CZ_ = bpy.data.objects['calzones']; ZK = H['calf_l'].z
kc = lambda y: H['calf_l'].lerp(H['foot_l'], (H['calf_l'].z - alt(y)) / (H['calf_l'].z - H['foot_l'].z))
pesar(rejilla('puno_c', lambda u, v: (lambda y, r: V((kc(y).x + r * math.sin(2 * math.pi * u), kc(y).y - r * math.cos(2 * math.pi * u), alt(y))))(*((1104, .066), (1106, .075), (1112, .0775), (1130, .0765), (1149, .0755), (1154, .072), (1154, .040))[round(v * 6)]), 36, 6, 'calzon_l', True), en('calf_l'))
for y in (1062, 1092): k = superficie('calzones')[0].ray_cast(V((.30, H['calf_l'].y - .055, alt(y))), V((-1, 0, 0))); [esfera('boton', k[0] + k[1] * .002, .0105, O_, fijo(k[0]), (1, 1, 1)) if k[0] else 0]

# --- pata de palo
k, t = H['calf_l'], H['foot_l']; Z0 = alt(1140); eje = lambda z: V((mezcla(t.x, k.x, z / k.z), mezcla(t.y, k.y, z / k.z), z)); wp = en('calf_l')
pata = [(1140, .049), (1150, .049), (1165, .0485), (1200, .0465), (1240, .0445), (1280, .0420), (1320, .0395), (1360, .0370), (1400, .0345), (1435, .0320), (1465, .0300), (1485, .0290), (1494, .0275), (1499, .0240), (1500, .017)]
def palo(u, v): y, r = pata[min(14, round(v * 15))] if v < 1 else (1500, 0); a = 2 * math.pi * u; c = eje(alt(y)); return c + V((math.sin(a), -math.cos(a), 0)) * r * (1 + (.035 * noise.noise(V((c.x + math.sin(a) * 3, math.cos(a) * 3, y * .004))) if 1160 < y < 1490 else 0))
pesar(rejilla('pata', palo, 20, 15, 'roble_l', True), wp)

# --- bota de la pierna derecha, con la vuelta de la caña y la correa del empeine
l, s = 'r', -1; ejeb = lambda z: H['calf_r'].lerp(H['foot_r'], max(0, min(1., (H['calf_r'].z - z) / (H['calf_r'].z - H['foot_r'].z)))); wb = lambda p: {'calf_r': (q := paso(H['foot_r'].z - .01, H['foot_r'].z + .07, p.z)), 'foot_r': 1 - q}
def cano(y0, y1, sep, ancho, arruga=1, nu=40, nv=30):
    G = []
    for i in range(nu):
        a = 2 * math.pi * i / nu; d = V((math.sin(a), -math.cos(a), 0)); f = []
        for j in range(nv + 1):
            y = mezcla(y0, y1, j / nv); c = ejeb(alt(y)); r = arbol.ray_cast(c, d); r = min(.095, r[3] if r[0] else .06); q = arruga * paso(1225, 1280, y) * (1 - paso(1385, 1405, y)); f.append(c + d * (max(r + sep, ancho(y)) + q * (.0060 * math.sin(y * .115 + 1.6 * math.sin(a + 1)) + .003 * noise.noise(V((d.x * 2, d.y * 2, y * .06))))))
        G.append(f)
    for _ in range(2): G = [[(G[i - 1][j] + G[(i + 1) % nu][j] + G[i][j] * 2) / 4 for j in range(nv + 1)] for i in range(nu)]
    return lisa(G, lambda p: p - ejeb(p.z))
S = cano(1105, 1440, .012, interp((1105, .072), (1200, .064), (1300, .052), (1400, .053), (1440, .056))); chapa('bota', S, 'bota_l', wb, 40, 30, g=.008); S = cano(1096, 1172, .030, interp((1096, .090), (1172, .083)), 0, nv=8); chapa('campana', S, 'bota_l', wb, 40, 8, g=.007); linea('campana_r', [S(i / 40, 1) for i in range(40)], 'bota_l', .0032, wb, True); linea('campana_r', [S(i / 40, 0) for i in range(40)], 'bota_l', .0040, wb, True)
escarpe('r', 'bota_l', 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.30, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.22, 1.35, paso(-.05, .02, v.co.y))))
ES = superficie('escarpe_r')[0]; sandalia('r', 'suela_l', False)
for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.05, 1.16, paso(-.13, -.21, v.co.y)), v.co.y * 1.05 - .002, v.co.z))
bloque('tacon', 'suela_l', Matrix.Translation((H['foot_r'].x, max(v.co.y for v in PI) - .036, 0)), (.066, .070, .032), en('foot_r'), .006)
BO = [ES, superficie('bota')[0]]; co = lambda a: H['foot_r'] + V((0, -.030 - .02 * math.cos(a), .050 + .022 * math.cos(a))); Pc = []
for i in range(40): a = 2 * math.pi * i / 40; c = co(a); d = V((math.sin(a), -math.cos(a) * .9, .25 * math.cos(a))); m = min(((c + d * .16 - k[0]).length for x in BO if (k := x.ray_cast(c + d * .16, -d))[0]), default=.09); Pc.append((c, d, .16 - m))
for _ in range(4): Pc = [(c, d, max(r, (Pc[i - 1][2] + r + Pc[(i + 1) % 40][2]) / 3)) for i, (c, d, r) in enumerate(Pc)]
f = lambda u, v: (lambda q: q[0] + q[1] * (q[2] + .005) + V((0, .25, 1)) * (v - .5) * .030)(Pc[round(u * 40) % 40]); o = rejilla('correa_b', f, 40, 3, 'bota_l', True); grosor(o, .005); pesar(o, en('foot_r')); marco_h(f(.04, .5) + V((0, -.007, .003)), V((-.1, -1, .45)), V((1, 0, 0)), .021, .023, O_, en('foot_r'), .0040)

# --- camisa, chaleco abotonado y sus dos faldones
def talle_(c, n): return .004 * noise.noise(V((c.x * 12, c.y * 12, c.z * 18)))
CHZ = (alt(700), ZN - .012); prenda('chaleco', 'pano_l', *CHZ, .008, .04, (.070, .085), 8, talle_); cha = bpy.data.objects['chaleco']; teñir(cha, 'b_chaleco', lambda p: p.y < -.02 and alt(700) < p.z < alt(455) and abs(p.x) < 115 * PX); sitio(cha, de_frente); CH = superficie('chaleco')[0]
def cara(sup, signo=-1):
    """Superficie de una prenda vista de frente (o de espaldas): (x, y) en píxeles desde el centro."""
    return lambda x, y, mas=0: ante(sup, x * PX, alt(y), mas, signo)
SC = cara(CH); relieve('tapeta', SC, [(0, y) for y in range(440, 600, 10)], .015, O_, lana, .005)
for y in (468, 505, 545): p = SC(13, y, .001); esfera('boton', p, .0095, O_, fijo(p), (1, .7, 1))
def faldita(s):
    def f(u, v):
        x = s * mezcla(mezcla(9, 24, v), mezcla(128, 150, v), u); y = mezcla(690, 852, v); q = V((x * PX, -.7, max(alt(y), alt(760)))); r = superficie_cz.ray_cast(q, V((0, 1, 0))); return V((x * PX, (r[0].y if r[0] else -.08) - .016 - .016 * v - .010 * math.sin(math.pi * u), alt(y)))
    o = bordada('faldita', f, 14, 12, 'b_chaleco', tronco, g=.005); sitio(o, de_frente); R = lisa([[f(i / 14, j / 12) for j in range(13)] for i in range(15)], lambda p: V((0, -1, 0)), False)
    relieve('faldita_r', R, [(.05, j / 12) for j in range(12)] + [(.05, .955)] + [(i / 14, .955) for i in range(2, 15)], .016, O_, tronco, .0055)
superficie_cz = superficie('calzones')[0]; faldita(1); faldita(-1)
for s in (1, -1):  # correas cruzadas con su hebilla en rombo
    CO = [(s * mezcla(-116, 116, i / 24), mezcla(560, 330, i / 24)) for i in range(25)]; relieve('correa', lambda x, y, m=0, s=s: SC(x, y, .003 + .005 * (s > 0) + m), CO, .040, 'correa_l', lana, .006)
p = SC(0, 447, .018); marco_h(p, V((0, -1, 0)), V((1, 0, 1)), .032, .032, O_, fijo(p), .0052)
cuello_alto('lienzo_l', .062, None, .010, -.024)
def corbata(u, v, n=0): a = 2 * math.pi * u; c = H['neck_01'].lerp(H['head'], mezcla(-.42, .44, v)); d = V((math.sin(a), -math.cos(a), 0)); r = arbol.ray_cast(c, d); return c - V((0, 0, .030 * math.cos(a) * (1 - v))) + d * (min(mezcla(.078, .070, v), r[3] if r[0] else .055) + .015 + .0055 * abs(math.sin(math.pi * (v * 3.4 + .7 * math.sin(a + 1)))))
o = rejilla('corbata', corbata, 44, 12, 'lienzo_l', True); pesar(o, en('neck_01', 'spine_03'))
def chorrera(y0, y1, a0, a1, h, n, fase):  # caída de encaje: pliegues que se abren hacia abajo
    def f(u, v):
        x = (2 * u - 1) * mezcla(a0, a1, v ** .7); y = mezcla(y0, y1, v) + 8 * math.cos(2 * math.pi * n * u + fase) * v * v - 14 * abs(2 * u - 1) ** 2 * v; p = SC(x * .8, max(y, 262), 0); return V((x * PX, min(p.y, -.075) - h - .012 * v * (1 - abs(2 * u - 1)) - (.003 + .012 * v) * (1 + math.sin(2 * math.pi * n * u + fase)), alt(y)))
    o = rejilla('chorrera', f, 60, 12, 'lienzo_l'); grosor(saca(o), .003); pesar(o, rigido)
chorrera(262, 404, 10, 48, .020, 4, 0); chorrera(255, 356, 12, 66, .034, 5, 1.2); p = V((0, SC(0, 270).y - .034, alt(252)))
pesar(rejilla('nudo', lambda u, v: p + V((.024 * math.sin(math.pi * v) ** .7 * math.cos(2 * math.pi * u), -.017 * math.sin(math.pi * v) ** .7 * math.sin(2 * math.pi * u), -.023 * math.cos(math.pi * v))) * (1 + .10 * math.sin(6 * math.pi * u + 5 * v)), 20, 10, 'lienzo_l', True), rigido)

# --- casaca: abierta por delante, con la manga izquierda corta y la derecha entera
MANGA = {1: .60, -1: 1.86}
def arruga(c, n):
    b_ = por_brazo(c); y = 1500 - c.z / PX
    if b_ < .15: return .004 * noise.noise(V((c.x * 12, c.y * 12, c.z * 20))) * paso(400, 520, y) + .010 * math.exp(-((y - 590) / 60) ** 2)
    return .010 * paso(.10, .5, b_) + .007 * noise.noise(V((c.x * 16, c.y * 9, c.z * 30))) * (1 + 1.5 * math.exp(-((b_ - 1) / .28) ** 2))
Z1 = alt(612); cu = lambda c: 1 - math.sqrt((c.x / .078) ** 2 + ((c.y + .02) / .10) ** 2 + ((c.z - ZN) / .058) ** 2); ma = lambda c: por_brazo(c) - MANGA[1 if c.x > 0 else -1]; hueco = lambda c: AP(1500 - c.z / PX) * PX - abs(c.x) if c.y < 0 else -1
bm = trozo(lambda c: Z1 - .04 < c.z < ZN + .06 and ma(c) < .25, [cu, ma, lambda c: Z1 - c.z, hueco, lambda c: min(c.z - ZN + .030, .122 - math.hypot(c.x, c.y))], .024, 7, arruga); cas = objeto('casaca', bm, 'pano_l'); pesar(cas, lana); JA = superficie('casaca')[0]
sitio(cas, lambda c, p: por_talle(c.normal.y > 0)(c, p)); cas.data.materials.append(sastre.MATS['b_delante']); cas.data.materials.append(sastre.MATS['b_detras'])
for c in cas.data.polygons:
    if por_brazo(c.center) < .12 and c.center.z < alt(268): c.material_index = 1 if c.normal.y < -.12 else 2 if c.normal.y > .12 else 0
bm = bmesh.new(); bm.from_mesh(cas.data); h_, c_ = H['upperarm_l'], H['lowerarm_l']; bmesh.ops.delete(bm, geom=[x for x in bm.faces if (q := x.calc_center_median()).x > .20 and (q - h_).dot(c_ - h_) / (c_ - h_).length_squared > .70], context='FACES'); bm.to_mesh(cas.data); bm.free()
grosor(cas, .005); pesar(cas, lana); JF, JT = cara(JA), cara(JA, 1)
borde = lambda y, d=0: AP(y) + d
for s in (1, -1):
    relieve('galon', lambda x, y, m=0: JF(x, y, .002 + m), [(s * borde(y, 9), y) for y in range(262, 616, 8)], .017, O_, lana, .006)
    for y in range(292, 612, 45): p = JF(s * borde(y, 31), y, .006); n_ = V((s * .25, -1, 0)); pesar(torno('boton', [(0, .0080), (.008, .0072), (.0125, .0046), (.0140, .0052), (.0158, .0020), (.0158, -.004)], 14, O_, mira(p, n_)), fijo(p))

# --- faldones: dos paños que cuelgan del talle, abiertos por delante y con raja detrás
def fuera_j(a, z): d = V((math.sin(a), -math.cos(a), 0)); k = JA.ray_cast(d * .6 + V((0, 0, z)), -d); return .6 - k[3] if k[0] and k[3] < .55 else None
RB = [max([r for y in (570, 580, 590, 600, 608) if (r := fuera_j(2 * math.pi * i / 72, alt(y)))] or [0]) for i in range(72)]
for _ in range(20): RB = [r or max(RB[i - 1], RB[(i + 1) % 72]) for i, r in enumerate(RB)]
for _ in range(3): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1)
def r_falda(a, v): c, s = math.cos(a), abs(math.sin(a)); return rb(a) - .001 + (mezcla(.105, .055, max(0, c)) if c > 0 else mezcla(.105, .120, -c)) * v ** .9 + .040 * s * v ** .9 + v * (.010 * math.sin(7 * abs(a) + 1.5) * (1 if c < .55 else .2) + .006 * noise.noise(V((c * 2.2, s * 2.2, v * 1.2))))
def falda(s):
    def f(u, v, mas=0):
        y = mezcla(604, 1006, v); m = AP(y) * PX; a0 = .5
        for _ in range(8): a0 = math.asin(min(.98, m / r_falda(a0, v)))
        a = mezcla(a0, math.pi - .035 * v + .02 * (s > 0), u); return cen(s * a, r_falda(a, v) + mas + .006 * (s > 0) * paso(.85, 1, u), alt(y))
    return f
TELA = {}
for s in (1, -1):
    f = falda(s); TELA[s] = f; o = rejilla('faldon', f, 56, 18, 'pano_l'); saca(o); sitio(o, lambda c, p: por_talle(c.normal.y > 0)(c, p)); o.data.materials.append(sastre.MATS['b_delante']); o.data.materials.append(sastre.MATS['b_detras'])
    for c in o.data.polygons: c.material_index = 1 if c.normal.y < 0 else 2
    grosor(o, .006); pesar(o, tronco); cam = [(.018, i / 20) for i in range(20)] + [(.018, .975)] + [(i / 60, .975) for i in range(2, 59)] + [(.985, .975)] + [(.985, 1 - i / 20) for i in range(1, 20)]
    relieve('galon_f', lambda u, v, m=0, f=f: f(u, v, m + .004), cam, .018, O_, tronco, .0065)
    for y in range(655, 960, 46): v = (y - 604) / 402; p = f(.045, v, .008); q = f(.05, v, .02) - f(.05, v); pesar(torno('boton', [(0, .0080), (.008, .0072), (.0125, .0046), (.0140, .0052), (.0158, .0020), (.0158, -.004)], 14, O_, mira(p, q)), fijo(p, tronco))
    for y in (700, 752, 804): v = (y - 604) / 402; p = f(.925, v, .008); q = f(.925, v, .02) - f(.925, v); pesar(torno('boton', [(0, .0080), (.008, .0072), (.0125, .0046), (.0140, .0052), (.0158, .0020), (.0158, -.004)], 14, O_, mira(p, q)), fijo(p, tronco))
FA = superficie(*[o.name for o in piezas if o.name.startswith('faldon')])

# --- cuello alto, charreteras y vueltas
CUE = [min(.080, k[3]) if (k := arbol.ray_cast(V((0, H['neck_01'].y + .004, ZN - .005)), V((math.sin(a), -math.cos(a), 0))))[0] else .06 for a in [2 * math.pi * i / 72 for i in range(72)]]; CUE = suave(CUE, 6, True)
def cuello(u, v):
    g = mezcla(36, 324, u); a = math.radians(g); d = V((math.sin(a), -math.cos(a), 0)); return V((0, H['neck_01'].y + .004, mezcla(ZN - .058, ZN + .006 + .012 * max(0, -math.cos(a)), v) - .016 * max(0, math.cos(a)) * (1 - v))) + d * (tramo(CUE + CUE[:1], g / 360) + .030 + .010 * (1 - v) ** 2 + .008 * v)
wc = lambda p: {'spine_03': .8, 'neck_01': .2}; bordada('cuello', cuello, 48, 6, 'b_pieza', wc, lambda u, v: ((u * 4) % 1 if (u * 4) % 1 or not u else 1, v * 1.1), .005); LC = lisa([[cuello(i / 48, j / 6) for j in range(7)] for i in range(49)], lambda p: V((p.x, p.y, 0)), False)
relieve('cuello_r', LC, [(.012, j / 6) for j in range(6)] + [(i / 48, .95) for i in range(1, 48)] + [(.988, 1 - j / 6) for j in range(1, 7)], .012, O_, wc, .005)
def hombro_(x, y): return V((x, y, caer(x, y, .010, [JA])))
for s in (1, -1):
    X0, X1 = .108, .276; wh = lambda p, s=s: {'spine_03': 1 - (q := .65 * paso(.10, .20, abs(p.x))), f"clavicle_{'l' if s > 0 else 'r'}": q}
    an = lambda u: interpola([(0, .032), (.42, .038), (.60, .054), (.80, .064), (.92, .056), (1, .030)], u)[0]
    f = lambda u, v, m=0, s=s: hombro_(s * min(.236, mezcla(X0, X1, u)), -.016 + (2 * v - 1) * an(u)) + V((s * max(0, mezcla(X0, X1, u) - .236), 0, .010 + m - .22 * max(0, mezcla(X0, X1, u) - .22) - .006 * (2 * v - 1) ** 2))
    bordada('charretera', f, 18, 8, 'b_pieza', wh, lambda u, v: (u, v), .008); R = lisa([[f(i / 18, j / 8) for j in range(9)] for i in range(19)], lambda p: V((0, 0, 1)), False)
    relieve('charretera_r', R, [(i / 24, .02) for i in range(24)] + [(.99, j / 8) for j in range(9)] + [(1 - i / 24, .98) for i in range(1, 25)], .021, O_, wh, .012)
S = cana('r', 'lowerarm', 'hand', .56, .97, .030, lambda t: .004 + .012 * t); wv = en('lowerarm_r'); bordada('vuelta', S, 40, 14, 'b_vuelta', wv, lambda u, v: (u, .04 + .92 * v), .006, True)
for v in (.05, .95): relieve('vuelta_r', S, vuelta(v, 40), .016, O_, wv, .0065, True)
aro('puno_r', 'r', 'lowerarm', 'hand', .93, 1.05, .010, 'lienzo_l', None, .004)
S = cana('l', 'upperarm', 'lowerarm', .55, .93, .020, lambda t: .008 * math.sin(math.pi * t)); o = rejilla('remangado', lambda u, v: S(u, v, .020 * abs(math.sin(math.pi * (3.6 * v + .45 * math.sin(2 * math.pi * u)))) ** .7 * math.sin(math.pi * mezcla(.10, .90, v)) ** .4 - .008 * (v in (0, 1)) + .004 * noise.noise(V((math.cos(2 * math.pi * u) * 2, math.sin(2 * math.pi * u) * 2, v * 6)))), 40, 26, 'lienzo_l', True); grosor(o, .004); pesar(o, en('upperarm_l'))

# --- faja roja: por delante sobre el chaleco, por detrás sobre la casaca, con el nudo y las caídas a su izquierda
ZF0, ZF1 = alt(576), alt(700); wf = lambda p: rigido(p) if p.z > ZC + .02 else {'pelvis': 1}
def ropa(a, z, sups): d = V((math.sin(a), -math.cos(a), 0)); return max([.6 - k[3] for t_ in sups if (k := t_.ray_cast(d * .6 + V((0, 0, z)), -d))[0] and k[3] < .55], default=.12)
pliegue = lambda a, v, n=4.6: abs(math.sin(math.pi * (n * v + .55 * math.sin(a * 1.5 + .6) + .25 * math.sin(3 * a)))) ** .75
def banda_f(a0, a1, sups, g, nu, borde_):
    A = [mezcla(a0, a1, i / nu) for i in range(nu + 1)]; K = [[ropa(a, mezcla(ZF0, ZF1, k / 4), sups) for a in A] for k in range(5)]; K = [suave([max(R[max(0, i - 2):i + 3]) for i in range(nu + 1)], 4) for R in K]
    def f(u, v): i = round(u * nu); e = borde_(u); m = math.sin(math.pi * mezcla(.06, .94, v)) ** .5; return cen(A[i], tramo([R[i] for R in K], v) + (.002 + g * m) * e - .024 * (1 - e) + .010 * pliegue(A[i], v) * m * e, mezcla(ZF0, ZF1, mezcla(.5, v, mezcla(.82, 1, e))))
    return f
f = banda_f(-1.18, 1.18, (CH, superficie_cz), .016, 60, lambda u: paso(0, .20, u) * paso(1, .80, u)); o = rejilla('faja', f, 60, 26, 'faja_l'); pesar(saca(o), wf); FD = superficie('faja')
f = banda_f(1.75, 2 * math.pi - 1.75, (JA, *FA), .012, 50, lambda u: paso(0, .22, u) * paso(1, .78, u)); o = rejilla('faja_t', f, 50, 26, 'faja_l'); pesar(saca(o), wf); FT = superficie('faja_t')
cn = V((88 * PX, 0, alt(632))); cn.y = FD[0].ray_cast(V((cn.x, -.7, cn.z)), V((0, 1, 0)))[0].y - .006
pesar(rejilla('nudo_f', lambda u, v: cn + V((.036 * math.sin(math.pi * v) ** .6 * math.cos(2 * math.pi * u), -.022 * math.sin(math.pi * v) ** .6 * math.sin(2 * math.pi * u), -.046 * math.cos(math.pi * v))) * (1 + .09 * math.sin(8 * math.pi * u + 7 * v)), 26, 14, 'faja_l', True), wf)
delante_de = (*FD, superficie_cz, *superficie(*[o.name for o in piezas if o.name.startswith('faldita')]))
def caida(x0, x1, an0, an1, y1, sep, n, borla, fase):
    P = [(lambda y, x: (x, y, min([k[0].y for t_ in delante_de if (k := t_.ray_cast(V((x * PX, -.7, alt(y))), V((0, 1, 0))))[0]], default=-.10)))(mezcla(640, y1, j / 20), mezcla(x0, x1, (j / 20) ** .8)) for j in range(21)]; Y = suave([min(p[2] for p in P[:j + 1]) if j < 9 else mezcla(min(p[2] for p in P[:9]), P[j][2], .35) for j, p in enumerate(P)], 3)
    def f(u, v): j = round(v * 20); x, y, _ = P[j]; w = mezcla(an0, an1, v ** .6); return V(((x + (2 * u - 1) * w) * PX, Y[j] - sep - (.004 + .009 * v) * (1 + math.sin(2 * math.pi * n * u + fase + 1.2 * v)) + .008 * abs(2 * u - 1) ** 3, alt(y + 5 * math.sin(2 * math.pi * n * u + fase) * v)))
    o = rejilla('caida', f, 26, 20, 'faja_l'); grosor(saca(o), .004); pesar(o, tronco)
    if borla:
        R = lisa([[f(i / 26, j / 20) for j in range(21)] for i in range(27)], lambda p: V((0, -1, 0)), False)
        for v in (.945, .985): relieve('caida_r', R, [(i / 26, v) for i in range(27)], .007, O_, tronco, .005)
        for i in range(9): u = (i + .5) / 9; p = f(round(u * 26) / 26, 1); pesar(tubo('fleco', [p + V((.0015 * math.sin(3 * i), -.002, .006)), p + V((.002 * math.sin(2 * i), -.003, -.022)), p + V((.004 * math.sin(5 * i), -.002, -.052 - .006 * (i % 2)))], .0062, 'borla_l', False, 6, [.0040, .0066, .0050]), tronco)
caida(92, 118, 22, 50, 1105, .012, 2.5, False, .5); caida(82, 66, 16, 25, 965, .036, 1.5, True, 0); caida(94, 112, 16, 25, 925, .040, 1.5, True, 2)

# --- tricornio
ZB_ = interp((0, .046), (40, .038), (90, .004), (140, -.012), (180, -.018)); BX, BY = CX + .024, CY + .022
def g_(u): return abs(((u * 360 + 180) % 360) - 180)
FUE = interp((0, .040), (18, .046), (45, .070), (72, .118), (92, .152), (110, .118), (135, .070), (162, .044), (180, .040)); SUB = interp((0, .058), (12, .066), (26, .118), (40, .138), (58, .112), (78, .040), (92, .000), (106, .040), (126, .118), (146, .138), (160, .098), (172, .070), (180, .064))
NA = 120; F_ = suave([FUE(g_(i / NA)) for i in range(NA)], 3, True); S_ = suave([SUB(g_(i / NA)) for i in range(NA)], 3, True)
def ala_t(u, v, m=0):
    a = 2 * math.pi * u; k = (u * NA) % NA; q = lambda l: mezcla(l[int(k) % NA], l[(int(k) + 1) % NA], k % 1); z = ZO + ZB_(g_(u)); sube = q(S_); r = q(F_) * (1 - (1 - v) ** 2.2) + m * .6
    return V(((BX + r) * math.sin(a), CR.y + .004 - (BY + r) * math.cos(a), z + sube * v ** 1.7 - .006 * math.sin(math.pi * v) - m * .3))
o = bordada('ala', ala_t, NA, 12, 'b_ala', cabeza, lambda u, v: (u, 1 - v), .006, True); AL = lisa([[ala_t(i / NA, j / 12) for j in range(13)] for i in range(NA)], lambda p: V((p.x, p.y - CR.y, -.6 * math.hypot(p.x, p.y - CR.y))))
relieve('ala_g', lambda u, v, m=0: AL(u, v, m + .0065), [(i / NA, .945) for i in range(NA)], .024, O_, cabeza, .006, True); pesar(tubo('ala_r', [ala_t(i / NA, 1) for i in range(NA)], .0072, O_, True, 8), cabeza)
def copa(u, v): a = 2 * math.pi * u; t = v * math.pi / 2; k = math.sin(t) ** .72; zb = ZO + ZB_(g_(u)) - .002; return V((k * (BX + .002) * math.sin(a), CR.y + .004 - k * (BY + .002) * math.cos(a), zb + (ZO + .156 - zb) * max(0, math.cos(t)) ** .80))
o = rejilla('copa', copa, 60, 14, 'pano_l', True); pesar(o, cabeza)

# --- peluca de rizos: nace bajo el sombrero, cae ondulada hasta los hombros y en punta por la espalda, recogida con un lazo
m = tinte_pelo(tuple(x * .62 for x in CANAS)); concha('casquete', m, lambda g: ZO + interpola([(0, .078), (56, .070), (66, .020), (84, -.020), (110, -.075), (180, -.090)], abs(g))[0], .009, .06)
TO = (JA, *superficie(*[o.name for o in piezas if o.name.startswith(('cuello', 'charretera'))]))
def aparta(p, sep):
    for t_ in TO:
        q, n, _, d = t_.find_nearest(p)
        if q and d < .06 and (h := (p - q).dot(n)) < sep and n.z > -.3: p = p + n * (sep - h)
    return p
for capa_, (nm, hueco_, sep, brio) in enumerate(((19, 60, .004, .8), (20, 64, .016, 1), (21, 68, .028, 1.1))):  # rizos de tres a cinco mechas, que ondulan juntas y se cierran en la punta
    for i in range(nm):
        g = mezcla(hueco_, 360 - hueco_, (i + .5 + random.uniform(-.2, .2)) / nm); a = math.radians(g); at = 1 - abs(g - 180) / 180; y0 = .012 + random.uniform(-.008, .012); L = mezcla(.225, .285, paso(.35, .55, at)) + .11 * paso(.78, 1, at) - .030 * (capa_ == 2) + random.uniform(-.022, .022); tono = random.uniform(.78, 1.12); fase = 3.2 * noise.noise(V((g * .035, capa_ * 7., 0))) + capa_ * 1.9 + random.uniform(-.35, .35); om = random.uniform(19, 23); e_ = .0125 * random.uniform(.9, 1.15)
        for lt, ra, k_ in ((-1, 0, 1), (1, 0, 1), (0, .75, 1), (-.45, .5, .8), (.5, .5, .8))[:3 + capa_]:
            l_ = []; f_ = fase + .30 * lt + random.uniform(-.12, .12); M_ = 14; Lm = L * random.uniform(.97, 1.02)
            for j in range(M_ + 1):
                t = j / M_; ab = .030 * math.sin(math.pi * min(1, t * .9)) * (1.25 - .6 * paso(.6, 1, at)); am = .0088 * brio * paso(0, .25, t) * (1 + .7 * t); q = om * t ** 1.08 + f_; ci = e_ * mezcla(.8, 1, paso(0, .3, t)) * (1 - .72 * paso(.62, 1, t)); aa = a + (math.pi - a) * .30 * paso(.35, 1, t) * paso(.45, .7, at); T_, N_ = V((math.cos(aa), math.sin(aa), 0)), V((math.sin(aa), -math.cos(aa), 0))
                p = V(((CX + sep + ab) * math.sin(aa), CR.y - (CY + sep + ab) * math.cos(aa) + .030 * t * paso(.5, .9, at), ZO + y0 - Lm * t)) + T_ * (am * math.sin(q) + lt * ci) + N_ * (am * .55 * math.cos(q) + ra * ci); l_.append(aparta(p, .007 + .005 * capa_ + ra * ci) if p.z < ZN + .07 else p)
            mechon('rizo', l_, .0082 * k_ * random.uniform(.9, 1.1), cuello_, tuple(x * tono for x in CANAS), .10, lados=6 if capa_ == 2 else 4)
yb = max(v.co.y for o in piezas if o.name.startswith('crin_rizo') for v in o.data.vertices if abs(v.co.x) < .02 and abs(v.co.z - ZO + .115) < .02) + .006; L0 = V((0, yb, ZO - .115))
for s in (1, -1):
    lazo = lambda u, v, s=s: L0 + V((s * .078 * math.sin(math.pi * v) ** .7, .006 + .014 * math.sin(2 * math.pi * v) + .003 * math.sin(4 * math.pi * u) * math.sin(math.pi * v), (u - .5) * mezcla(.018, .050, math.sin(math.pi * v)) + .010 * math.sin(math.pi * v)))
    o = rejilla('lazo', lazo, 6, 18, 'pano_i'); grosor(o, .003); pesar(o, cuello_)
    cinta_l = lambda u, v, s=s: L0 + V((s * (.006 + .036 * v) + (u - .5) * mezcla(.014, .034, v), .004 + .010 * v + .004 * math.sin(3 * math.pi * u + 2 * v) + .006 * math.sin(5 * v), -.105 * v - .016 * (s * (u - .5)) * v)); o = rejilla('lazo_c', cinta_l, 5, 12, 'pano_i'); grosor(o, .003); pesar(o, cuello_)
esfera('lazo_n', L0 + V((0, .008, 0)), .014, 'pano_i', cuello_, (1, .8, 1.1))

# --- parche, cinta y la herida de la mejilla
oj = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x > 0]; c = sum(oj, V()) / len(oj); roza = lambda x, z, sep=0: (lambda k: k[0] + k[1] * sep if k[0] else V((x, CR.y - CY + .03, z)))(arbol.ray_cast(V((x * 1.35, -.6, z)), (V((x * .95, CR.y - .05, z)) - V((x * 1.35, -.6, z))).normalized()))
fr = min(roza(c.x + dx, c.z + dz).y for dx in (-.02, 0, .02) for dz in (-.025, 0, .02))
def parche(u, v, m=0):
    a = 2 * math.pi * u; w = .0275 * (1 + .10 * math.sin(a)) * (1 - .14 * max(0, -math.sin(a)) ** 2 * abs(math.cos(a))); h = .0235 if math.sin(a) > 0 else .0295; x, z = c.x + .003 + w * math.cos(a) * v, c.z - .002 + h * math.sin(a) * v; p = roza(x, z, .0035); return V((x, min(p.y, mezcla(fr - .004, p.y, v ** 2.2)) - m, z))
o = rejilla('parche', parche, 32, 8, 'parche_l', True); grosor(saca(o), .003); pesar(o, cabeza); pesar(tubo('parche_r', [parche(i / 32, 1, .002) for i in range(32)], .0021, 'parche_l', True, 6), cabeza)
CI = []
for i in range(97):  # del parche, por la frente, sube a la sien derecha, rodea la nuca bajo la peluca y vuelve por la otra oreja
    g = mezcla(math.degrees(math.atan2(c.x - .008, .1)), -300, i / 96); a = math.radians(g); z = ZO + interpola([(-300, .004), (-180, .02), (-95, .070), (-45, .062), (-10, .026), (30, .012)], g)[0]; k_ = arbol.ray_cast(V((0, CR.y, z)) + V((math.sin(a), -math.cos(a), 0)) * .3, V((-math.sin(a), math.cos(a), 0))); CI.append((k_[0] if k_[0] else V((CX * math.sin(a), CR.y - CY * math.cos(a), z))) + V((math.sin(a), -math.cos(a), 0)) * .0048)
CI = [sum(CI[max(0, i - 2):i + 3], V()) / len(CI[max(0, i - 2):i + 3]) for i in range(97)]; pesar(tubo('cinta_p', CI, .0030, 'parche_l', False, 6), cabeza)
HE = [(-.033, -.021), (-.040, -.030), (-.0445, -.038), (-.050, -.046), (-.0515, -.056), (-.0560, -.064), (-.0560, -.074), (-.0600, -.084), (-.0590, -.094)]; pesar(tubo('herida', [roza(x, ZO + z, .0002) for x, z in HE], .0016, 'sangre_l', False, 6, [.0006, .0014, .0020, .0024, .0019, .0023, .0017, .0020, .0008]), cabeza)
for i, dz in ((2, -.012), (4, -.014), (7, -.012)): x, z = HE[i]; pesar(tubo('herida_g', [roza(x - .001, ZO + z, .0002), roza(x - .0025, ZO + z + dz * .5, .0002), roza(x - .002, ZO + z + dz, .0002)], .0010, 'sangre_l', False, 5, [.0010, .0013, .0009]), cabeza)

# --- espada: se modela apartada del cuerpo, para que no la ensucie la sombra de la vaina, y animar.py la lleva a la vaina o a la mano izquierda. Eje z de F: del pomo a la punta; x: el aro que guarda los dedos
an = -1.02
def por_fuera(a, z, sep): return cen(a, max(ropa(a, z + d, (JA, *FA)) for d in (-.03, 0, .03)) + sep, z)
G0 = por_fuera(an, alt(690), .034); G1 = por_fuera(an - .10, alt(1000), .032); ab = (G1 - G0).normalized(); G0 = G0 - ab * ((G0.z - alt(612)) / ab.z)  # centro del puño de la espada envainada
xv = V((-.80, .60, 0)); xv = (xv - ab * xv.dot(ab)).normalized(); F = Matrix.Translation(G0) @ Matrix((xv, ab.cross(xv), ab)).transposed().to_4x4(); LEJOS = V((-1.1, 0, .25)); E = Matrix.Translation(LEJOS) @ F; we, wn = en('arma'), en('vaina')
def rueda(q, nombre, perfil, mat, w, seg=20, chato=1.): return pesar(rejilla(nombre, lambda u, v: q @ (lambda r, z: V((r * math.cos(2 * math.pi * u), chato * r * math.sin(2 * math.pi * u), z)))(*perfil[round(v * (len(perfil) - 1))]), seg, len(perfil) - 1, mat, True), w)
rueda(E, 'puno_e', [(0, -.050)] + [(.0142 + .0022 * (i % 2), -.050 + .0072 * i) for i in range(15)] + [(0, .052)], 'correa_l', we, 16, .85)
rueda(E, 'pomo', [(0, -.104), (.0055, -.102), (.0065, -.097), (.0045, -.092), (.012, -.089), (.0220, -.080), (.0250, -.070), (.0225, -.061), (.0160, -.056), (.0180, -.052), (.0165, -.047), (0, -.047)], O_, we)
rueda(E, 'guarda', [(0, .050), (.0175, .050), (.0185, .054), (.026, .057), (.040, .060), (.0465, .065), (.0465, .070), (.041, .074), (.028, .079), (.0215, .082), (.0215, .090), (0, .090)], O_, we, 28, .78)
for i in range(14): a = 2 * math.pi * i / 14; pesar(tubo('guarda_h', [E @ V((r * math.cos(a), .78 * r * math.sin(a), z)) for r, z in ((.028, .0565), (.037, .0585), (.045, .064))], .0024, O_, False, 5, [.0012, .0026, .0018]), we)
pesar(tubo('aro_g', [E @ V((.014 + .052 * math.sin(math.pi * t_) ** .75, 0, mezcla(-.066, .062, t_))) for t_ in [i / 18 for i in range(19)]], .0052, O_, False, 8), we)
SH = ((1, 0), (.62, .55), (.16, .80), (0, 1), (-.16, .80), (-.62, .55)); HOJA = .66
def acero(u, v): k_ = round(u * 12) % 12; x, y = SH[k_] if k_ < 6 else (lambda p: (-p[0], -p[1]))(SH[k_ - 6]); w = mezcla(.0185, .0125, v / .9) if v < .9 else .0125 * ((1 - v) / .1) ** .8; return E @ V((w * x, .0048 * (1 - .5 * v) * y * (1 if v < .99 else .2), mezcla(.086, .086 + HOJA, v)))
pesar(rejilla('hoja_e', acero, 12, 20, 'acero_l', True), we)
for cara_ in (1, -1):  # el roleo dorado del recazo
    pesar(tubo('roleo', [E @ V((.0038 * math.sin(i * .9), cara_ * .0042, .096 + .0062 * i)) for i in range(26)], .0016, O_, False, 4, [.0017 * (1 - i / 30) for i in range(26)]), we)
c0 = E @ V((.050, 0, .060)); br = [c0 + (E.to_3x3() @ V((.012 * math.sin(t_ * 1.5), .004 * math.sin(22 * t_), .060 * t_))) for t_ in [i / 16 for i in range(17)]]; pesar(tubo('cordon', br, .0055, 'borla_l', False, 6, [.0045 + .0016 * abs(math.sin(i * 1.3)) for i in range(17)]), we); B0 = Matrix.Translation(br[-1]) @ E.to_quaternion().to_matrix().to_4x4()
rueda(B0, 'borla', [(0, -.004), (.008, 0), (.0125, .008), (.0100, .016), (.0110, .020), (.0145, .040), (.0170, .064), (0, .064)], 'borla_l', we, 14)

# --- vaina de cuero con brocal, contera y dos abrazaderas, colgada de su correa
rueda(F, 'vaina', [(.0225, .098), (.0222, .30), (.0205, .55), (.0190, .700)], 'vaina_l', wn, 20, .55); rueda(F, 'brocal', [(.018, .096), (.0262, .092), (.0272, .097), (.0250, .101), (.0250, .134), (.0272, .138), (.0262, .143), (.020, .145)], O_, wn, 24, .58); rueda(F, 'contera', [(.0200, .690), (.0232, .690), (.0232, .698), (.0215, .701), (.0185, .745), (.0100, .782), (.0035, .792), (0, .793)], O_, wn, 20, .60)
for z in (.185, .240, .480): rueda(F, 'abrazadera', [(.0215, z - .010), (.0248, z - .009), (.0258, z), (.0248, z + .009), (.0215, z + .010)], O_, wn, 20, .60)
for cara_ in (1, -1):
    for i in range(9): z = .275 + .046 * i + (.02 if i > 3 else 0); [pesar(tubo('roleo_v', [F @ V((0, cara_ * .0125, z + .030)), F @ V((s * .007, cara_ * .0118, z + .012)), F @ V((s * .012, cara_ * .0100, z))], .0014, 'vaina_l', False, 4), wn) for s in (1, -1)]
sc['envaina'] = [*LEJOS]; sc['vaina'] = [*(F @ V((0, 0, .10))), *ab]; sc['espada'] = [*LEJOS + G0, *ab, *xv]
zc = alt(696); TA = (JA, *FA); cinto_ = [cen(a_, ropa(a_, zc + .012 * math.sin(a_), TA) + .004, zc + .05 * (abs(a_) - 1) * .3) for a_ in [mezcla(-.72, -2.7, i / 24) for i in range(25)]]
R = lambda u, v, m=0: (lambda p: p + V((p.x, p.y, 0)).normalized() * m)(cinto_[max(0, min(24, round(u)))]); relieve('cinto', R, [(i, 0) for i in range(25)], .024, 'correa_l', tronco, .006); p = R(2, 0, .009); marco_h(p, V((p.x, p.y, 0)), V((1, 0, 0)), .012, .015, O_, fijo(p, tronco), .0030)

# --- pistola de chispa en el puño izquierdo; los puntos son píxeles de su vista de perfil
Rm = .39 / 454; qi = agarre('l'); up = (qi.to_3x3() @ V((0, 0, 1))).normalized(); dr = (H['middle_01_l'] - H['hand_l']).normalized(); dr = (dr - up * dr.dot(up)).normalized(); lt = dr.cross(up); C0 = qi.translation; ws = en('pistola'); e = lambda x, y, z=0: C0 + dr * (x - 78) * Rm + up * (243 - y) * Rm + lt * z
def losa(nombre, P, g, mat, bisel=.0010, z=0):
    bm = bmesh.new(); A, B = [[bm.verts.new(e(x, y, z + s * g)) for x, y in P] for s in (1, -1)]; bm.faces.new(A); bm.faces.new(B[::-1]); n = len(P)
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > .5], offset=bisel, segments=1, affect='EDGES'); return pesar(objeto(nombre, bm, mat, False), ws)
CAJA = [(47, 334, 26, .0165), (50, 318, 27, .0165), (56, 298, 25, .0155), (66, 272, 23, .0145), (82, 246, 22, .0145), (104, 222, 22, .0150), (134, 207, 20, .0160), (170, 203, 20, .0165), (220, 203, 17, .0150), (270, 203, 14, .0130), (330, 202, 11, .0110), (400, 200, 9, .0100), (424, 200, 8, .0095)]  # (x, y, medio alto, medio grueso)
def madera(u, v):
    k_ = round(v * 12); x, y, h, g = CAJA[k_]; a0, b0 = CAJA[max(0, k_ - 1)], CAJA[min(12, k_ + 1)]; tx, ty = b0[0] - a0[0], b0[1] - a0[1]; m_ = math.hypot(tx, ty); a = 2 * math.pi * u; ca, sa = math.cos(a), math.sin(a); return e(x + ty / m_ * h * ca, y - tx / m_ * h * ca, g * math.copysign(abs(sa) ** .8, sa))
pesar(rejilla('caja', madera, 16, 12, 'nogal_l', True), ws); esfera('cantonera', e(47, 325), .0215, O_, ws, (1, 1, 1)); ej_ = lambda x, y: Matrix.Translation(e(x, y)) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4()
pesar(torno('canon', [(0, 0), (.0125, 0), (.0130, .004), (.0108, .070), (.0098, 236 * Rm), (.0062, 236 * Rm), (.0062, 210 * Rm), (0, 210 * Rm)], 16, 'hierro_l', ej_(190, 188)), ws); pesar(torno('boca', [(.0100, 0), (.0160, .001), (.0165, .005), (.0148, .008), (.0148, .030), (.0168, .033), (.0168, .040), (.0085, .041), (.0066, .034)], 18, O_, ej_(422, 190)), ws)
losa('pletina', [(118, 210), (124, 200), (150, 194), (200, 192), (250, 200), (272, 208), (262, 216), (220, 217), (170, 224), (134, 225)], .0025, 'hierro_l', z=.0155); losa('contrapletina', [(190, 206), (214, 198), (262, 204), (280, 209), (262, 214), (214, 214)], .0018, O_, z=-.0145)
losa('gatillo_p', [(166, 206), (158, 186), (170, 172), (158, 158), (154, 146), (164, 142), (170, 150), (196, 152), (200, 158), (178, 164), (186, 178), (182, 206)], .0036, 'hierro_l', z=.0215); pesar(tubo('tornillo', [e(178, 154, .0215), e(178, 130, .0215)], .0026, 'hierro_l', False, 6, [.0026, .0040]), ws); losa('rastrillo', [(196, 196), (200, 184), (214, 180), (236, 142), (242, 145), (224, 186), (222, 198)], .0052, 'hierro_l', z=.0170); esfera('perno', e(168, 208, .0190), .0052, 'hierro_l', ws)
pesar(tubo('guardamonte', [e(116, 224), e(124, 252), e(142, 274), e(164, 276), e(184, 262), e(188, 240), e(206, 236)], .0030, O_, False, 6), ws); pesar(tubo('disparador', [e(150, 224), e(148, 244), e(156, 260)], .0024, 'hierro_l', False, 5), ws); pesar(tubo('baqueta', [e(330, 219), e(440, 217)], .0030, 'hierro_l', False, 6, [.0028, .0036]), ws); esfera('baqueta_p', e(443, 217), .0052, O_, ws); pesar(tubo('fleje', [e(378, 204), e(396, 204)], .0148, O_, False, 14), ws)
for z in (1, -1): [pesar(tubo('hoja_c', [e(x0, y0, z * .0160), e(x1, y1, z * .0165)], .0026, O_, False, 5, [.0034, .0008]), ws) for x0, y0, x1, y1 in ((44, 306, 50, 276), (54, 306, 66, 276), (62, 312, 80, 292), (38, 310, 38, 288))]
sc['boca'] = [(464 - 78) * Rm, (243 - 190) * Rm]
# dónde queda la pistola metida en la faja: centro del puño, hacia dónde va el cañón y hacia dónde lo alto del arma
cd = V((.45 * -1, .22, -1)).normalized(); pg = V((-.020, FD[0].ray_cast(V((-.03, -.7, alt(600))), V((0, 1, 0)))[0].y - .030, alt(560))); sc['faja'] = [*pg, *cd, *V((-1, -.10, .45)).normalized()]

quitar(cuerpo, lambda p: .02 < p.z < alt(300) and abs(p.x) < .20 or p.z < alt(1130) and p.x > .02 or p.z < .16 and p.x < 0 or p.z > ZO + .070 or p.x < 0 and .1 < por_brazo(p) < 1.92 or p.x > 0 and .1 < por_brazo(p) < .58 or alt(1120) < p.z < alt(640) or p.x < 0 and p.z < alt(1130) or abs(p.x) > .12 and p.z < ZN - .03 and por_brazo(p) < .5)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
