# El arcabucero que hace la descarga de Ceriñola a la orden del Gran Capitán: las mangas, los gregüescos y el morrión del piquero, con coleto de cuero, fajín, bandolera de frascos y arcabuz de mecha. Sale solo en esa habilidad: lo mueve src/batalla/escolta.ts.
import armadura_tercio
from armadura_tercio import *
material('coleto', 'cuero', (.050, .024, .014), (.150, .078, .048)); material('correa_t', 'cuero', (.024, .012, .008), (.080, .040, .026)); material('nogal', 'madera', (.075, .024, .010), (.220, .082, .034)); material('hierro_t', 'metal', (.075, .070, .068), (.270, .260, .255)); material('mecha', 'tela', (.300, .190, .085), (.560, .400, .220))
def zb(y): return (728 - y) * PX * 688 / 676  # altura de un píxel de su vista sin equipo

# --- coleto sin mangas, abrochado con alamares, y sus faldones abiertos por delante y por detrás
prenda('coleto', 'coleto', zb(300), ZN - .002, .017, .14, (.076, .055), 12, lambda c, n: .003 * paso(-.10, .10, por_brazo(c))); o = bpy.data.objects['coleto']; bm = bmesh.new(); bm.from_mesh(o.data); LZ = bordes(bm); bm.free(); pesar(o, lambda p: (lambda a, b: {k: .5 * a.get(k, 0) + .5 * b.get(k, 0) for k in {*a, *b}})(pesos_cuerpo(p), rigido(p))); wj = lambda p: pesos_cuerpo(p); CJ = superficie('coleto')
for z_ in LZ:
    if max(p.z for p in z_) > zb(200): pesar(tubo('coleto_r', suave(z_, 4, True), .0052, 'correa_t', True, 8), wj)
LAM = [max(talle(2 * math.pi * i / 96, z) for z in (zb(262), zb(280), zb(300), zb(320))) for i in range(96)]
for _ in range(6): LAM = [(LAM[i - 1] + LAM[i] * 2 + LAM[(i + 1) % 96]) / 4 for i in range(96)]
lam = lambda a: (lambda x: mezcla(LAM[int(x) % 96], LAM[(int(x) + 1) % 96], x % 1))(a / (2 * math.pi) % 1 * 96)
for a0, a1 in ((3, 177), (183, 357)):
    a0, a1 = math.radians(a0), math.radians(a1)
    def fald(u, v, m=0): a = mezcla(a0 + .13 * v ** 1.3, a1 - .13 * v ** 1.3, u); return cen(a, lam(a) + .018 + .066 * v + .006 * math.sin(5 * a) * v + m, zb(mezcla(284, 385, v)))
    o = rejilla('faldon', fald, 48, 12, 'coleto'); grosor(o, .005); pesar(o, tronco); can = [fald(0, j / 12, .003) for j in range(13)] + [fald(i / 48, 1, .003) for i in range(1, 48)] + [fald(1, 1 - j / 12, .003) for j in range(13)]; pesar(tubo('faldon_r', can, .0046, 'correa_t', False, 6), tronco)
    pesar(tubo('faldon_c', [fald(mezcla(.035, .965, i / 48), .93, .0055) for i in range(49)], .0012, 'ocre_t', False, 4), tronco)
fr = lambda x, z, s=.002: ante(CJ[0], x, z, s)
pesar(tubo('cierre', suave([fr(0, mezcla(zb(286), zb(136), i / 24), .0005) for i in range(25)], 1), .0034, 'correa_t', False, 6), wj)
for y in (150, 186, 234):  # alamares: nudo y dos lazos
    c = fr(0, zb(y), .005); esfera('alamar', c, .0062, 'correa_t', wj)
    for s in (1, -1): pesar(tubo('alamar_l', suave([fr(s * x * .030, zb(y) + h * .0060, .0035) for x, h in ((.1, .3), (.5, 1), (.95, .8), (1.05, 0), (.95, -.8), (.5, -1), (.1, -.3))], 1), .0028, 'correa_t', False, 5), wj)

# --- fajín carmesí con el nudo a la izquierda
def faj(u, v, m=0): a = 2 * math.pi * u; pl = abs(math.sin(math.pi * (3.4 * v + .22 * math.sin(2 * a + 1) + .12 * math.sin(5 * a)))) ** .75; return cen(a, lam(a) + .026 + .013 * pl * min(1, 9 * v, 9 * (1 - v)) + .008 * math.sin(math.pi * v) + m, zb(mezcla(266, 303, v) + 3 * math.sin(a + .8)))
o = rejilla('fajin', faj, 108, 22, 'banda_t', True); grosor(o, .004); pesar(o, tronco)
nudo(faj(math.radians(33) / (2 * math.pi), .55, .012), superficie('greguesco_l', 'faldon', 'fajin'), ((-.004, 428, .032, .4, .010), (.034, 392, .030, 2.1, .020)))

# --- bandolera del hombro derecho a la cadera izquierda, con su hebilla y cuatro frascos de pólvora
SBD = superficie('coleto', 'fajin'); BD = cruzada(SBD, V((-.112, -.02, ZH + .052)), V((.158, -.02, zb(268))), .023, 0); o = rejilla('bandolera', lambda u, v: BD(u, v), NB, 6, 'correa_t', True); grosor(o, .005); pesar(o, rigido)
for v in (.10, .90): pesar(tubo('bandolera_c', [BD(i / 60, v, .0056) for i in range(60)], .0012, 'ocre_t', True, 4), rigido)
def marco_b(u): p = BD(u, .5, .006); t = (BD(u - .017, .5) - BD(u + .017, .5)).normalized(); l = (BD(u, 1) - BD(u, 0)).normalized(); n = l.cross(t).normalized(); return p, t, l, n if n.y < 0 else -n
p, t, l_, n = marco_b(-.105); pesar(tubo('hebilla', [p + t * (a * .036) + l_ * (b * .034) + n * .004 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for _ in range(3)], .0062, L_, True, 8), rigido); pesar(tubo('hebilla_p', [p - t * .036 + n * .006, p + t * .020 + n * .008], .0040, L_, False, 6), rigido)
FR = [(0, .000), (.010, .001), (.0215, .012), (.0265, .028), (.0245, .044), (.0170, .060), (.0125, .070), (.0120, .076)]
for u in (-.165, -.215, -.265, -.318):
    p, t, l_, n = marco_b(u); low = min((BD(u, 0, .006), BD(u, 1, .006)), key=lambda q: q.z); c = low + n * .014 + V((0, 0, -.108)); q_ = cerca(SBD, c, lambda k: V((0, .02, k.z)))[0]; c.y = min(c.y, q_.y - .028); w = rigido
    pesar(torno('frasco', FR, 18, 'nogal', Matrix.Translation(c)), w); pesar(torno('frasco_b', [(.0125, .070), (.0158, .071), (.0158, .078), (.0140, .080), (.0158, .082), (.0158, .089), (.0100, .092), (0, .093)], 18, L_, Matrix.Translation(c)), w)
    pesar(tubo('frasco_a', [c + V((0, 0, .098)) + V((.0085 * math.cos(a), 0, .0085 * math.sin(a))) for a in [2 * math.pi * i / 12 for i in range(12)]], .0018, L_, True, 5), w); pesar(tubo('frasco_t', [c + V((0, 0, .104)), (c + V((0, 0, .112))).lerp(low + n * .006, .8), BD(u, .5, .009)], .0048, 'correa_t', False, 6), w)

# --- arcabuz de mecha: el cañón sigue el eje del puño; +y es abajo y +x su costado derecho
q = agarre('r'); BOCA, CUL = .870, -.350; mano = lambda p: {'hand_r': 1}; e = lambda x, y, z: q @ V((x, y, z))
CAJA = [(CUL, .058, .0190, .0560), (CUL + .012, .058, .0205, .0575), (-.200, .036, .0195, .0400), (-.100, .016, .0180, .0265), (-.030, .004, .0165, .0205), (.040, .002, .0190, .0220), (.090, .003, .0215, .0260), (.220, .006, .0205, .0235), (.350, .008, .0175, .0190), (.620, .006, .0150, .0150), (.645, .006, .0145, .0145)]  # z, centro, medio ancho y medio alto de la caja
def caja(u, v): z = mezcla(CUL, .645, v ** .9); c, w, h = interpola(CAJA, z); a = 2 * math.pi * u; k = lambda x: math.copysign(abs(x) ** .72, x); return e(w * k(math.cos(a)), c + h * k(math.sin(a)), z)
pesar(rejilla('caja', caja, 20, 44, 'nogal', True), mano)
for z in (CUL, .645): c, w, h = interpola(CAJA, z); pesar(rejilla('caja_t', lambda u, v: e(w * v * math.copysign(abs(math.cos(2 * math.pi * u)) ** .72, math.cos(2 * math.pi * u)), c + h * v * math.copysign(abs(math.sin(2 * math.pi * u)) ** .72, math.sin(2 * math.pi * u)), z), 20, 2, R_ if z < 0 else 'nogal', True), mano)
QC = q @ Matrix.Translation((0, -.017, 0)); tallo(QC, 'canon', [(0, .075), (.0165, .075), (.0170, .090), (.0165, .200), (.0145, .420), (.0132, BOCA - .040), (.0132, BOCA - .034), (.0160, BOCA - .030), (.0160, BOCA), (.0095, BOCA), (.0090, BOCA - .060), (0, BOCA - .060)], 'hierro_t', 'r', 18)
tallo(q @ Matrix.Translation((0, -.004, 0)), 'fleje', [(.0215, .612), (.0245, .613), (.0245, .640), (.0215, .641)], L_, 'r', 20); esfera('punto', e(0, -.0335, BOCA - .090), .0062, L_, mano)
def platina(u, v): t = 2 * u - 1; z = mezcla(.000, .175, u); h = .0185 * (1 - abs(t) ** 6) ** .5 + .0002; return e(.0205 + .0030 * (1 - abs(2 * v - 1) ** 4), .002 + h * (2 * v - 1), z)
o = rejilla('platina', platina, 24, 6, 'hierro_t'); grosor(o, .003); pesar(o, mano)
for y, z in ((.004, .022), (.000, .150), (-.004, .080)): pesar(torno('tornillo', [(.0065, -.002), (.0060, .0025), (.0030, .0036), (0, .0036)], 10, R_, Matrix.Translation(e(.0245, y, z)) @ q.to_3x3().to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'Y')), mano)
pesar(tubo('serpentin', suave([e(.0300, *p) for p in ((-.004, .080), (-.018, .070), (-.034, .072), (-.046, .086), (-.044, .104), (-.034, .112))], 1), .0052, 'hierro_t', False, 8), mano); pesar(tubo('cazoleta', [e(.0230, -.020, .118), e(.0360, -.020, .118)], .0085, 'hierro_t', False, 10), mano)
ME_ = suave([e(*p) for p in ((.0270, -.002, .148), (.0290, -.030, .150), (.0310, -.066, .140), (.0320, -.090, .108), (.0310, -.090, .066), (.0300, -.074, .030), (.0310, -.060, .006))], 1); ME_ = [V([tramo([p[k] for p in ME_], i / 40) for k in range(3)]) for i in range(41)]
for f in (0, math.pi): pesar(tubo('mecha', [p + (q.to_3x3() @ V((math.cos(f + 1.1 * i), .5 * math.sin(f + 1.1 * i), .5 * math.sin(f + 1.1 * i)))) * .0036 for i, p in enumerate(ME_)], .0046, 'mecha', False, 6), mano)
pesar(tubo('guardamonte', suave([e(0, y, z) for y, z in ((.022, .062), (.044, .056), (.056, .030), (.050, .002), (.034, -.018), (.020, -.022))], 1), .0042, L_, False, 8), mano); pesar(tubo('gatillo', [e(0, .020, .030), e(0, .034, .026), e(0, .044, .030)], .0030, 'hierro_t', False, 6), mano)
armadura_tercio.cierra()
