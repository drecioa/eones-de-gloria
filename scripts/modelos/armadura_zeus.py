# Viste a Zeus: himatión blanco de un hombro con greca de oro, broche de sol, laurel, brazales, melena y barba blancas y ondas, y el rayo en la mano.
from ropero import *
material('lana', 'tela', (.64, .60, .52), (.95, .91, .82)); material('oro_z', 'metal', (.56, .31, .07), (.88, .60, .19)); material('canas', 'pelo', (.60, .57, .52), (1, .98, .93)); material('rayo', 'laca', (1, .50, .06), (1, .80, .26))
ACABADO['piel'] = dict(valor=.80, sat=1.15, tinte=(1., .87, .73)); ACABADO['cejas'] = (2.2, 2.1, 2.0)
O_ = 'oro_z'; random.seed(7)
def pega(sups, p, sep): q, n = min((t.find_nearest(p)[:2] for t in sups), key=lambda k: (p - k[0]).dot(k[1])); return q + n * sep

# --- himatión: cubre del hombro izquierdo al costado derecho y todos los pliegues nacen del broche
BX, BZ = H['upperarm_l'].x * .60, ZH + .005; XD, ZD = -.21, ZT + .06  # broche y punto más bajo de la diagonal
diag = lambda x: mezcla(ZN - .02, ZD, paso(BX * .55, XD, x) * .35 + .65 * max(0, min(1, (BX * .55 - x) / (BX * .55 - XD))))
def pliegue(c, n):
    a = math.atan2(c.x - BX, BZ + .05 - c.z); r = math.hypot(c.x - BX, BZ - c.z); return ((.0025 + .010 * paso(.03, .22, r)) * math.sin(a * 17 + 2.2 * math.sin(a * 3)) + .006) * (1 - .8 * paso(.0, .20, por_brazo(c)) * (c.x > 0)) * (1 - .7 * paso(ZN - .07, ZN - .02, c.z))
def torso(c): return ZT - .06 < c.z < ZN + .05 and por_brazo(c) < .9
HO = H['upperarm_l']; EB = (H['lowerarm_l'] - HO).normalized()
def manga(c): t = (c - HO).dot(EB); return min(t - .125, .100 - (c - HO - EB * t).length)  # solo corta sobre el propio brazo, no en el costado
bm = trozo(torso, [lambda c: c.z - diag(c.x), manga, lambda c: 1 - math.hypot(c.x / .092, (c.y - H['neck_01'].y) / .105) if c.z > ZH else -1, lambda c: ZT - .03 - c.z], .011, 8, pliegue, 2)
o = objeto('himation', bm, 'lana'); pesar(o, pesos_cuerpo)
falda = faldon('tunica', 'lana', ZT + .02, .10, .15, 22, .021, .018)
def sobre(u, v):  # segunda vuelta de tela: cae de la cintura con el bajo en diagonal
    a = 2 * math.pi * u; k = .5 + .5 * math.sin(a + .5); z = mezcla(ZT + .035, mezcla(ZC - .14, ZR + .02, k), v)
    return cen(a, max(talle(a, max(z, ZC)), talle(a, ZC) * paso(ZT + .036, ZC, z)) + .034 + (.075 + .055 * k) * v + v ** .6 * .015 * math.sin(16 * a + 1.5 * math.sin(2 * a) + 1.5 * v), z)
o = rejilla('sobrefalda', sobre, 160, 18, 'lana', True); pesar(o, tronco)
for i in range(3):  # el paño se enrolla en la cintura
    f = 2 * math.pi * i / 3; pesar(tubo(f'rollo{i}', [cen(a, talle(a, ZT) + .040 + .012 * math.cos(9 * a + f), ZT + .022 + .017 * math.sin(9 * a + f) - .03 * math.sin(a + .5)) for a in [2 * math.pi * k / 110 for k in range(110)]], .017, 'lana', True, 8), tronco)

# --- greca: llave griega sobre una cuadrícula, así el dibujo sale con el borde limpio
LLAVE = ('########', '........', '######..', '#....#..', '#.##.#..', '#..#.#..', '####.#.#', '........', '########')
def greca(nombre, borde, ancho, vueltas, peso, cierra):  # borde(u) -> (punto, dirección hacia la que crece la cinta)
    nv = len(LLAVE); nu = vueltas * 8
    def f(u, v): p, d = borde(u); return p + d * ancho * v
    o = rejilla(nombre, f, nu, nv, 'lana', cierra); o.data.materials.append(sastre.MATS[O_])
    assert len(o.data.polygons) == nu * nv  # las caras salen por columnas
    for c in o.data.polygons: c.material_index = int(LLAVE[c.index % nv][c.index // nv % 8] == '#')
    pesar(o, peso)
def en_falda(f, sep, alto):
    def b(u): p, q = f(u, 1), f(u, .92); n = V((p.x, p.y, 0)).normalized() * sep; return p + n, (q - p).normalized()
    return b
greca('greca_b', en_falda(falda, .006, .06), .080, 24, tronco, True); greca('greca_s', en_falda(sobre, .010, .05), .070, 25, tronco, True)
HIM = superficie('himation')
for cara in (-1, 1):  # y por la diagonal del pecho y de la espalda
    x0, x1 = BX * .72, XD * .93; N = 10 * 8; L_ = []
    for i in range(N + 1):
        x = mezcla(x0, x1, i / N); z = diag(x) - .006; k = [h[0].y for t in HIM + [arbol] for zz in (z - .014, z - .035, z - .055, z - .072) if (h := t.ray_cast(V((x, cara * .6, zz)), V((0, -cara, 0))))[0]] or [L_[-1].y - cara * .007]; L_.append(V((x, (max(k) if cara > 0 else min(k)) + cara * .007, z)))
    for _ in range(14): L_ = [L_[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(L_, L_[1:], L_[2:])] + [L_[-1]]
    def borde(u, L_=L_, N=N, cara=cara):
        i = round(u * N); t = (L_[min(N, i + 1)] - L_[max(0, i - 1)]).normalized(); n = V((0, cara, 0)); d = n.cross(t).normalized(); return L_[i], -d if d.z > 0 else d
    greca(f'greca_d{cara}', borde, .074, 10, pesos_cuerpo, False)

# --- broche de sol en el hombro
SB = superficie('himation', 'greca_d-1'); y = min(h[0].y for t in SB for dx in (-.02, 0, .02) if (h := t.ray_cast(V((BX + dx, -.6, BZ - .055)), V((0, 1, 0))))[0]); q = mira(V((BX, y - .002, BZ - .055)), V((.18, -1, .30))); hombro = lambda p: {'spine_03': .6, 'clavicle_l': .4}
pesar(torno('broche', [(0, .016), (.012, .015), (.016, .009), (.036, .009), (.040, .013), (.046, .011), (.048, 0), (0, 0)], 28, O_, q), hombro)
for i in range(16): a = 2 * math.pi * i / 16; d = V((math.cos(a), math.sin(a), 0)); pesar(tubo('raya', [q @ (d * r + V((0, 0, .010))) for r in (.016, .026, .035)], .003, O_, False, 4, [.0040, .0030, .0008]), hombro)

capa([arbol, *HIM], lambda a: talle(a, ZC) + .05, ZH - 1.53, .88, .015, 'lana')
o = bpy.data.objects['capa']; bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, lambda c: c.z - diag(c.x) + .012); bm.to_mesh(o.data); bm.free()  # cuelga de la diagonal: el hombro derecho queda al aire
for l in 'lr':
    aro('brazal', l, 'lowerarm', 'hand', .30, .96, .012, O_, O_, .010); sandalia(l, O_)
    h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); s = 1 if l == 'l' else -1; fu = V((s * .55, -.6, .55)); fu = (fu - d * fu.dot(d)).normalized(); la = d.cross(fu); BR = superficie('brazal_' + l)[0]
    for k in range(4):  # ramo de laurel en relieve
        for g in (1, -1):
            def hoja_b(u, v, k=k, g=g):
                w = (u * 2 - 1) * .0085 * math.sin(math.pi * min(1, v * .94 + .05)); q_ = h + d * (m - h).length * (.46 + .11 * k) + (d * .6 + la * g * .8) * .034 * v + (la * .6 - d * g * .8) * w; a = h + d * (q_ - h).dot(d); r = (q_ - a + fu * .05).normalized(); t = BR.ray_cast(a + r * .3, -r)
                return (t[0] if t[0] else a + r * .06) + r * (.0015 + .004 * (1 - abs(u * 2 - 1)))
            pesar(rejilla('hoja_b', hoja_b, 4, 5, O_), lambda p, l=l: {'lowerarm_' + l: 1})

# --- melena y barba: mechones con cuerpo, ondulados y acabados en punta
concha('casquete', 'canas', lambda g: ZO + (.064 if abs(g) < 48 else mezcla(.064, -.085, paso(48, 78, abs(g)))), .007)
def fuera_de(p, sep):
    c, n = arbol.find_nearest(p)[:2]; return c + n * sep if (p - c).dot(n) < sep and (p - c).length < .12 else p
def mechon(nombre, l, r, peso):
    N = len(l) - 1; o = tubo('crin_' + nombre, l, r, 'crin', False, 6, [r * (.45 + .55 * paso(0, .25, i / N)) * (1 - .92 * paso(.55, 1, i / N)) for i in range(N + 1)]); pesar(o, peso)
    ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); tono = random.uniform(.82, 1.08)  # color por vértice: las canas no gastan textura, que hace falta para la greca
    for i, c in enumerate(ca.data): k = tono * (.62 + .38 * paso(0, .35, i // 6 / N)) * (.88 + .12 * (i % 2)); c.color = (.80 * k, .77 * k, .71 * k, 1)
for capa_, n, r in ((0, 26, .0165), (1, 24, .0150), (2, 18, .0125)):
    for i in range(n):
        A = mezcla(66, 294, (i + .5 * (capa_ % 2)) / (n - 1 + .5 * (capa_ % 2))) + random.uniform(-3, 3); s = 1 if A < 180 else -1; A_ = A if A < 180 else 360 - A; A0 = A_ if A_ > 125 else mezcla(4, A_, paso(60, 125, A_))
        fin_ = mezcla(ZN - .035, ZN - .11, paso(70, 150, A_)) + random.uniform(-.025, .03); f0 = .22 + .16 * capa_; fase = random.uniform(0, 6.28); vu = random.uniform(.8, 1.25); l = []
        for k in range(19):
            t = k / 18; q_ = paso(0, 1, min(1, t / .42)); g = math.radians(mezcla(A0, A_, q_ ** .7)) * s; f = mezcla(f0, math.pi / 2, min(1, t / .42)); cae = max(0, (t - .42) / .58); ab = .010 + .004 * capa_
            R = math.sin(f); on = .021 * vu * math.sin(fase + 11 * t) * paso(.1, .5, t); rad = R + cae * (.52 - .22 * paso(130, 180, A_)) * (1 - .45 * cae)
            p = V(((CX + ab) * rad * math.sin(g), CR.y - (CY + ab) * rad * math.cos(g), CR.z + (CZ + ab) * math.cos(f) if cae == 0 else mezcla(CR.z, fin_, cae)))
            p += V((math.cos(g), math.sin(g), 0)) * on + V((math.sin(g), -math.cos(g), 0)) * on * .5 * math.cos(fase); l.append(fuera_de(p, .010 + .004 * capa_))
        mechon('melena', l, r, cuello_)
caras = [(p.center.copy(), p.normal.copy()) for p in base.polygons if p.center.y < CR.y + .005 and p.normal.y < .30 and abs(p.center.x) < .085 and -.140 < p.center.z - ZO < -.030]
random.shuffle(caras); raices = []
for c, n in caras:
    x, z = abs(c.x), c.z - ZO
    if z > (-.066 if x < .044 else -.030 - .4 * (.085 - x)) or x < .028 and -.098 < z < -.066: continue
    if all((c - a).length > .0135 for a, _ in raices): raices.append((c, n))
for c, n in raices:
    x = abs(c.x); L = .055 + .115 * math.exp(-(x / .045) ** 2) * paso(-.085, -.125, c.z - ZO) + .055 * paso(-.05, -.11, c.z - ZO); fase = random.uniform(0, 6.28); l = []; s = math.copysign(1, c.x)
    for k in range(11):
        t = k / 10; p = c - n * .004 + n * .026 * math.sin(math.pi * min(1, t * .75)) + V((c.x * -.55 * t * t, -.012 * t, -L * t)) + V((1, .3, 0)) * .0095 * math.sin(fase + 9 * t) * paso(0, .4, t); l.append(fuera_de(p, .004) if t > .15 else p)
    mechon('barba', l, .0098 + .0040 * math.exp(-(x / .04) ** 2), cabeza)
for s in (1, -1):  # bigote: tres mechones por lado, del surco de la nariz a la barba
    for i in range(4):
        l = []
        for k in range(10):
            t = k / 9; x = s * (.004 + .046 * t ** .85); z = ZO - .058 - .006 * i - .050 * t ** 1.8; h_ = arbol.ray_cast(V((x, -.6, z)), V((0, 1, 0)))[0]; l.append(V((x, (h_.y if h_ else CR.y - CY) - .007 - .007 * math.sin(math.pi * t), z)))
        mechon('bigote', l, .0078, cabeza)

# --- laurel de oro: dos ramas abiertas por delante, por encima del pelo
for s in (1, -1):
    base_ = lambda g: V(((CX + .031) * math.sin(g) * s, CR.y - (CY + .031) * math.cos(g), ZO + .070 + .012 * math.cos(g)))
    pesar(tubo('rama', [base_(math.radians(16 + 9 * i)) for i in range(18)], .005, O_, False, 6), cabeza)
    for i in range(13):
        g = math.radians(20 + 11.5 * i); b = base_(g); tg = (base_(g - .05) - b).normalized(); ra = V((b.x, b.y - CR.y, 0)).normalized()
        for k in (1, -1):
            d = (tg * .85 + V((0, 0, .75 * k + .25)) + ra * .22).normalized(); lat = d.cross(ra).normalized(); pesar(rejilla('hoja', lambda u, v, b=b, d=d, lat=lat, ra=ra: b + d * .056 * v + lat * (u * 2 - 1) * (.0135 * math.sin(math.pi * min(1, v * .95 + .05)) + .0004) + ra * (.005 * (1 - abs(u * 2 - 1)) + .008 * v * v), 4, 5, O_), cabeza)

# --- el rayo: hoja facetada en zigzag, con una punta a cada lado del puño
q = agarre('r'); mano = lambda p: {'hand_r': 1}
EJE = [(-.004, 0, .020), (.030, .24, .062), (-.062, .262, .018), (.022, .50, .046), (-.046, .52, .014), (0, .84, .0008)]  # desvío, altura y medio ancho
def corte(z): i = max(k for k in range(5) if EJE[k][1] <= z + 1e-9); a, b = EJE[i], EJE[i + 1]; t = (z - a[1]) / (b[1] - a[1]); return mezcla(a[0], b[0], t), mezcla(a[2], b[2], t)
ZS = sorted({z for _, z, _ in EJE} | {.84 * i / 26 for i in range(27)})
for s in (1, -1):
    def hoja_r(u, v): z = ZS[round(v * (len(ZS) - 1))]; z = min(z, .8399); x, w = corte(z); a = 2 * math.pi * u; return q @ V((s * (x + w * math.cos(a)), w * .55 * math.sin(a) + .010 * math.sin(a) * (z < .1) * (1 - z * 10), s * z))
    pesar(rejilla('rayo', hoja_r, 4, len(ZS) - 1, 'rayo', True), mano)
    for z, d, L in ((.20, 1, .13), (.33, -1, .12), (.45, -1, .15), (.56, 1, .10)):
        x = corte(z)[0]; pesar(tubo('chispazo', [q @ V((s * (x + d * L * t), .012 * math.sin(9 * t + z * 9), s * (z + L * (.75 * t + (.12 if i % 2 else -.12))))) for i, t in enumerate((0, .3, .55, .8, 1))], .008, 'rayo', False, 4, [.0085, .0065, .005, .0035, .0006]), mano)

quitar(cuerpo, lambda p: .16 < p.z < ZC - .03 and abs(p.x) < .34)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
