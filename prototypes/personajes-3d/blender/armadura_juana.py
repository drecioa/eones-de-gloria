# Viste a Juana de Arco: armadura de placas con ribetes dorados, cota de malla, capa, espada y estandarte. Todo es geometría propia.
from sastre import *

ORO = lambda nombre, lazo, r, peso, cerrado=True: pesar(tubo(nombre, lazo, r, 'bronce', cerrado), peso)
# el torso sin brazos, para medir su contorno
arbT = BVHTree.FromPolygons([v.co.copy() for v in base.vertices], [tuple(p.vertices) for p in base.polygons if abs(p.center.x) < .19 and p.center.z > .93])
cintura, cadera = contorno((1.07, 1.05), arbT), contorno((1.0, .98, .96), arbT)
talle = lambda a, z: mezcla(cadera(a), cintura(a), paso(.98, 1.07, z))

# --- cota de malla bajo toda la armadura
brazo = lambda p, l='l': (p - H['lowerarm_' + l]).dot((H['hand_' + l] - H['lowerarm_' + l]).normalized()) / (H['hand_' + l] - H['lowerarm_' + l]).length
esp = lambda p: V((abs(p.x), p.y, p.z))
malla = trozo(lambda c: c.z < 1.52 and brazo(esp(c)) < .95 and c.z > .06, [], .004, 1, subdiv=0)
pesar(objeto('malla', malla, 'malla'), pesos_cuerpo)

# --- peto y espaldar de una pieza, abombados
RAD = {}
for k in range(100, 146):  # contorno convexo de cada altura: el metal no se hunde entre los pechos
    ps = [V((radio(a, k / 100, 0, arbT) * math.sin(a), -radio(a, k / 100, 0, arbT) * math.cos(a))) for a in [2 * math.pi * i / 72 for i in range(72)]]
    sop = [max(p.x * math.sin(a) - p.y * math.cos(a) for p in ps) for a in [2 * math.pi * i / 72 for i in range(72)]]
    RAD[k] = [min(sop[j] / math.cos(2 * math.pi * (j - i) / 72) for j in range(i - 12, i + 13) for j in [j % 72] if math.cos(2 * math.pi * (j - i) / 72) > .4) for i in range(72)]
def casco_(a, z):
    x = (a / (2 * math.pi) * 72) % 72; i = int(x); t = s = 0
    for k in range(-4, 5):
        w = math.exp(-(k / 2.5) ** 2); f = RAD[max(100, min(145, round(z * 100) + k))]; t += w * mezcla(f[i], f[(i + 1) % 72], x - i); s += w
    return t / s
def abombado(c, n):
    a = math.atan2(c.x, -c.y); r = math.hypot(c.x, c.y); k = 1 - paso(1.33, 1.40, c.z)
    falta = casco_(a, c.z) - r + .010 * math.exp(-(a / .5) ** 2) * paso(1.05, 1.2, c.z)  # y una arista suave al frente
    return max(-.01, falta) * k / max(.6, V((n.x, n.y)).dot(V((c.x, c.y)) / max(r, .01)))
cuello = lambda c: 1 - math.sqrt((c.x / .092) ** 2 + ((c.y + .015) / .10) ** 2 + ((c.z - 1.495) / .095) ** 2)
sisa = lambda c: (abs(c.x) - .152) + .10 * (c.z - 1.34) - .25 * max(0, 1.29 - c.z)
bm = trozo(lambda c: .95 < c.z < 1.53 and abs(c.x) < .26, [cuello, sisa, lambda c: 1.055 - c.z], .015, 25, abombado)
for _ in range(40): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary and v.co.y < 0 and 1.14 < v.co.z < 1.40], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
lazos = bordes(bm); o = objeto('peto', bm, 'peto'); pesar(o, rigido)
for i, l in enumerate(lazos): ORO(f'rp{i}', l, .006, rigido)
arbC = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
franja = [V((r * math.sin(a), -r * math.cos(a), z)) for a in [math.radians(-62 + 124 * i / 40) for i in range(41)]  # moldura en pico bajo el pecho
          for z in [1.175 + .045 * (1 - abs(a) / 1.08)] for r in [(lambda h: (h[0].xy.length if h[0] else .15) + .002)(arbC.ray_cast(V((math.sin(a), -math.cos(a), 0)) * .5 + V((0, 0, z)), V((-math.sin(a), math.cos(a), 0))))]]
ORO('moldura', franja, .0055, rigido, False)

# --- gorjal
def gorjal(u, v, z0=1.425, z1=1.530):
    a = 2 * math.pi * u; k = v ** .6; cy = mezcla(-.012, -.022, v)
    return V((mezcla(.118, .064, k) * math.sin(a), cy - mezcla(.112, .066, k) * math.cos(a), mezcla(z0, z1, v) + .012 * v * math.cos(a) * -1))
o = rejilla('gorjal', gorjal, 40, 8, 'acero', True); grosor(o, .003); pg = lambda p: {'spine_03': 1 - .5 * paso(1.46, 1.53, p.z), 'neck_01': .5 * paso(1.46, 1.53, p.z)}
pesar(o, pg); ORO('rgo', [gorjal(i / 40, 1) for i in range(40)], .005, pg); ORO('rgb', [gorjal(i / 40, 0) for i in range(40)], .004, pg)

# --- faldar de tres launas, falda de tela y escarcelas
caida = baja(.96, .66, .92)
def falda(u, v):
    a = 2 * math.pi * u; r = cadera(a) + mezcla(.004, .075, v) + v * .017 * math.sin(20 * a + 1.1 * math.sin(3 * a)) + v * .008 * math.sin(9 * a)
    return V((r * math.sin(a), -r * math.cos(a), mezcla(1.0, .50, v) + .008 * math.sin(7 * a) * v))
pesar(rejilla('falda', falda, 140, 16, 'tela', True), caida)
for i in range(3):
    def launa(u, v, i=i):
        a = 2 * math.pi * u; z = 1.085 - .042 * i - .062 * v - .016 * v * math.exp(-(math.atan2(math.sin(a), math.cos(a)) / .35) ** 2)
        r = talle(a, z) + .017 + .010 * i + .014 * v; return V((r * math.sin(a), -r * math.cos(a), z))
    o = rejilla(f'launa{i}', launa, 64, 4, 'acero', True); grosor(o, .003); pesar(o, caida); ORO(f'rl{i}', [launa(k / 64, 1) for k in range(64)], .0045, caida)
for g, an, z1 in [(30, 25, .70), (-30, 25, .70), (88, 26, .74), (-88, 26, .74)]:
    for i in range(3):
        alto = (.935 - z1) / 3
        def placa(u, v, i=i, g=g, an=an, alto=alto):
            w = (u * 2 - 1); a = math.radians(g + w * an * (1 - .06 * i)); z = .955 - alto * i - (alto + .022) * v - (.030 * (1 - w * w) * v if i == 2 else .006 * (1 - w * w) * v)
            r = cadera(a) + .052 + .012 * i + .012 * v + .012 * (1 - w * w); return V((r * math.sin(a), -r * math.cos(a), z))
        o = rejilla(f'esc{g}{i}', placa, 12, 4, 'acero'); grosor(o, .003); pesar(o, caida)
        ORO(f're{g}{i}', [placa(0, 1 - k / 6) for k in range(6, 0, -1)] + [placa(k / 14, 1) for k in range(15)] + [placa(1, 1 - k / 6) for k in range(1, 7)], .004, caida, False)
# cinturón con hebilla
cinto = lambda a: talle(a, 1.02) + .047
pesar(rejilla('cinto', lambda u, v: V(((cinto(2 * math.pi * u) + .004 * math.sin(math.pi * v)) * math.sin(2 * math.pi * u), -(cinto(2 * math.pi * u) + .004 * math.sin(math.pi * v)) * math.cos(2 * math.pi * u), 1.034 - .034 * v)), 64, 4, 'cuero', True), caida)
y = -cinto(0) - .008
ORO('hebilla', [V((x, y, z)) for x, z in [(-.026, .995), (-.026, 1.017), (-.026, 1.039), (0, 1.039), (.026, 1.039), (.026, 1.017), (.026, .995), (0, .995)]], .005, caida)

# --- brazos y piernas
def cupula(nombre, c, eje, radios, tope, mat, peso):
    """Casquete elipsoidal: la punta mira hacia eje y se abre hasta el ángulo tope."""
    q = Matrix.Translation(c) @ eje.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    f = lambda u, v: q @ V((radios[0] * math.sin(tope * v) * math.cos(2 * math.pi * u), radios[1] * math.sin(tope * v) * math.sin(2 * math.pi * u), radios[2] * math.cos(tope * v)))
    o = rejilla(nombre, f, 24, 8, mat, True); pesar(o, peso); return [f(i / 24, 1) for i in range(24)]
for l, s in (('l', 1), ('r', -1)):
    h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]; d = (c - h).normalized(); L = (c - h).length
    fuera = V((s * .75, 0, .66)); fuera = (fuera - d * fuera.dot(d)).normalized(); lado = d.cross(fuera)
    ph = lambda p, l=l, h=h, d=d: {'upperarm_' + l: .45 + .55 * paso(-.02, .08, (p - h).dot(d)), 'clavicle_' + l: .55 - .55 * paso(-.02, .08, (p - h).dot(d))}
    ORO('rh' + l, cupula('hombrera' + l, h + fuera * .004, -d, (.100, .092, .082), math.pi / 2, 'acero', ph), .005, ph)
    for i in range(3):
        def lam(u, v, i=i, h=h, d=d, fuera=fuera, lado=lado):
            a = math.radians(-128 + 256 * u); r = mezcla(.094, .105, v) - .009 * i
            return h + d * (-.004 + .040 * i + .056 * v + .014 * v * math.cos(a)) + fuera * (.004 + r * math.cos(a)) + lado * (r * .92 * math.sin(a))
        o = rejilla(f'lama{l}{i}', lam, 28, 4, 'acero'); grosor(o, .003); pesar(o, ph); ORO(f'rlm{l}{i}', [lam(k / 28, 1) for k in range(29)], .0045, ph, False)
    ab = lambda p, h=h, d=d: (p - h).dot(d)
    bm = trozo(lambda p, h=h, d=d, L=L: .05 < (p - h).dot(d) < L + .02 and ((p - h) - d * (p - h).dot(d)).length < .09, [lambda p: .09 - ab(p), lambda p: ab(p) - (L - .035)], .011, 6)
    pesar(objeto('brazo_' + l, bm, 'acero'), lambda p, l=l: {'upperarm_' + l: 1})
    da = (m - c).normalized(); La = (m - c).length; atras = (d - da).normalized()
    pc = lambda p, l=l: {'upperarm_' + l: .5, 'lowerarm_' + l: .5}
    ORO('rc' + l, cupula('codal' + l, c - atras * .004, atras, (.056, .056, .062), 1.75, 'acero', pc), .0045, pc)
    an = lambda p, c=c, da=da: (p - c).dot(da)
    bm = trozo(lambda p, c=c, da=da, La=La: -.02 < (p - c).dot(da) < La + .05 and ((p - c) - da * (p - c).dot(da)).length < .08, [lambda p: .045 - an(p), lambda p: an(p) - (La - .01)], .010, 6,
               lambda q, n, c=c, da=da, La=La: .016 * paso(La - .10, La, (q - c).dot(da)))
    lz = bordes(bm); pesar(objeto('avambrazo_' + l, bm, 'acero'), lambda p, l=l: {'lowerarm_' + l: 1})
    for i, z in enumerate(lz): ORO(f'ra{l}{i}', z, .0045, lambda p, l=l: {'lowerarm_' + l: 1})
    bm = trozo(lambda p, c=c, da=da, La=La, s=s: p.x * s > .3 and (p - c).dot(da) > La - .03, [], .004, 2, subdiv=0)
    pesar(objeto('guantelete_' + l, bm, 'acero'), pesos_cuerpo)
    # rodilla, espinillera y escarpe
    k, t = H['calf_' + l], H['foot_' + l]; pr = lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5}
    ORO('rr' + l, cupula('rodillera' + l, k + V((0, -.012, 0)), V((0, -1, .05)), (.066, .074, .066), 1.6, 'acero', pr), .005, pr)
    cupula('ala' + l, k + V((s * .052, -.005, 0)), V((s, -.15, 0)), (.040, .048, .024), 1.5, 'acero', pr)
    bm = trozo(lambda p, s=s: p.x * s > 0 and .06 < p.z < .50, [lambda p, k=k: p.z - (k.z - .045), lambda p, t=t: t.z + .022 - p.z], .010, 6, lambda c, n: .006 * max(0, -n.y) ** 3)
    lz = bordes(bm); pesar(objeto('greba_' + l, bm, 'acero'), lambda p, l=l: {'calf_' + l: 1})
    for i, z in enumerate(lz): ORO(f'rg{l}{i}', z, .005, lambda p, l=l: {'calf_' + l: 1})
    pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .13]; ya, yb = min(p.y for p in pie) - .022, max(p.y for p in pie) + .010
    cor = []
    for i in range(25):
        yy = mezcla(ya + .02, yb - .02, i / 24); f = [p for p in pie if abs(p.y - yy) < .012]; b = [p for p in f if p.z < .05]
        cor.append((sum((min(p.x for p in b), max(p.x for p in b))) / 2, (max(p.x for p in b) - min(p.x for p in b)) / 2 + .008, min(.105, max(p.z for p in f) + .010)))
    for _ in range(3): cor = [tuple((cor[max(0, i - 1)][j] + 2 * cor[i][j] + cor[min(24, i + 1)][j]) / 4 for j in range(3)) for i in range(25)]
    def escarpe(u, v):
        cx, w, z = cor[round(v * 24)]; a = math.pi * (u * 1.24 - .12); cierre = min(1, (max(.0001, v) / .16)) ** .5 * min(1, ((1.0001 - v) / .10)) ** .5
        r = 1 + .05 * (1 - (v * 11) % 1) * (v < .62)  # launas
        return V((cx + w * math.cos(a) * cierre * r, mezcla(ya, yb, v), max(.0, math.sin(a)) * z * mezcla(.45, 1, cierre) * r + .002))
    pesar(rejilla('escarpe_' + l, escarpe, 16, 24, 'acero'), lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)})

# --- capa con broches
capa([arbol, arbC], cadera, -.135, .86, .125)
for s in (1, -1):
    k = arbC.ray_cast(V((s * .105, -.5, 1.385)), V((0, 1, 0))); p = k[0] or V((s * .105, -.08, 1.385))
    pesar(torno('broche', [(0, .012), (.014, .011), (.018, .007), (.026, .009), (.031, .005), (.032, 0)], 20, 'bronce', Matrix.Translation(p) @ V((0, -1, .35)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), rigido)

# --- espada: la hoja sale por el lado del índice
q = agarre('r'); mano = lambda p: {'hand_r': 1}
pesar(torno('puno', [(.0125, -.085), (.0155, -.04), (.0145, .055), (.0125, .062)], 12, 'cuero', q), mano)
pesar(torno('pomo', [(0, -.135), (.014, -.131), (.025, -.117), (.027, -.108), (.024, -.096), (.012, -.084)], 16, 'bronce', q), mano)
ORO('gavilan', [q @ V((x, 0, .070 + .020 * (abs(x) / .115) ** 2)) for x in [-.115 + .23 * i / 14 for i in range(15)]], .0095, mano, False)
pesar(torno('cruz', [(0, .050), (.020, .055), (.022, .070), (.020, .084), (0, .092)], 8, 'bronce', q), mano)
def hoja(u, v):
    a = 2 * math.pi * u; w = .029 * (1 - .35 * v) * (1 if v < .86 else ((1 - v) / .14) ** .6) + .0004; k = 1 - .6 * v
    return q @ V((w * math.copysign(abs(math.cos(a)) ** 1.2, math.cos(a)), .0055 * k * math.copysign(abs(math.sin(a)) ** 1.6, math.sin(a)), .075 + .83 * v))
pesar(rejilla('hoja', hoja, 12, 24, 'acero', True), mano)

# --- estandarte: el asta en la mano izquierda y el paño en tres huesos que ondean
q = agarre('l'); mano = lambda p: {'hand_l': 1}; eje = q.to_3x3() @ V((0, 0, 1)); vuelo = (V((0, 0, 1)) - eje * eje.z).normalized(); o0 = q.translation
pesar(torno('asta', [(0, -1.12), (.013, -1.12), (.0145, 0), (.013, 1.40), (0, 1.40)], 12, 'madera', q), mano)
pesar(torno('regaton', [(0, -1.17), (.010, -1.13), (.017, -1.08), (.0145, -1.03)], 12, 'bronce', q), mano)
for z in (.62, 1.34): pesar(torno('anilla', [(.0135, z - .02), (.020, z - .012), (.020, z + .012), (.0135, z + .02)], 12, 'bronce', q), mano)
pesar(torno('moharra', [(.013, 1.37), (.022, 1.39), (.013, 1.42), (.030, 1.47), (.024, 1.52), (0, 1.62)], 12, 'bronce', q), mano)
LV, AV, Z0 = .96, .64, .66
cadena('bandera', [o0 + eje * (Z0 + AV / 2) + vuelo * (LV * i / 3) for i in range(4)], 'hand_l')
def pano(u, v):  # rematado en dos puntas
    x = u * LV * (1 - .24 * (1 - abs(2 * v - 1)) * paso(.55, 1, u))
    return o0 + eje * (Z0 + AV * v * (1 - .16 * u) + AV * .08 * u) + vuelo * (x + .012)
pesar(rejilla('bandera', pano, 36, 18, 'bandera'), lambda p: (lambda t: {f'bandera_{i+1}': max(0, 1 - abs(t - i - .5)) if 0 < i < 2 or .5 < t < 2.5 else float(i == (0 if t <= .5 else 2)) for i in range(3)})((p - o0).dot(vuelo) / LV * 3))
sc['bandera'] = [*(o0 + eje * Z0), *eje, *vuelo]

# --- melena corta con flequillo: se recorta lo que tapa la cara
ojos = [v.co for v in bpy.data.objects['Eyes'].data.vertices]; ZO = sum(p.z for p in ojos) / len(ojos); YO = min(p.y for p in ojos)
pelo = bpy.data.objects['Hair']; bm = bmesh.new(); bm.from_mesh(pelo.data)
cortar(bm, lambda p: min(ZO + .034 - .012 * math.cos(p.x * 60) - p.z, .057 + .12 * max(0, ZO - .03 - p.z) - abs(p.x), YO + .030 - p.y))
bm.to_mesh(pelo.data); bm.free()

# --- solo queda la cabeza: lo demás lo cubre la malla
quitar(cuerpo, lambda p: p.z < 1.475 or abs(p.x) > .13)
terminar(['Eyes', 'Eyebrows', 'Eyelashes', 'Hair'])
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/a1.png', (.7, -3.4, 1.3), (0, 0, .9), 700, 900, 55, 12)
    ver.render(OBRA + '/a2.png', (-.45, -1.5, 1.6), (0, 0, 1.35), 700, 900, 55, 12)
    ver.render(OBRA + '/a3.png', (-1.9, 3.0, 1.5), (0, 0, .9), 700, 900, 55, 12)
