# Viste a Aquiles: coraza, faldellín, grebas, brazales, sandalias, casco, capa, escudo y lanza. Todo es geometría propia.
from sastre import *

# --- coraza musculada
cadera = contorno((1.04, 1.0, .96, .92, .88))
def musculo(c, n):
    falta = cadera(math.atan2(c.x, -c.y)) + .004 - math.hypot(c.x, c.y)  # el borde se abre hasta cubrir las caderas
    return relieve(c, n) + max(0, falta) * (1 - paso(1.05, 1.13, c.z))
def relieve(c, n):
    if n.y > .1: return .006 * math.exp(-((abs(c.x) - .09) / .05) ** 2) * paso(1.2, 1.4, c.z)
    f = -n.y; x = abs(c.x); g = lambda a, s: math.exp(-(a / s) ** 2)
    abd = paso(1.10, 1.13, c.z) * (1 - paso(1.33, 1.36, c.z)) * g(x, .10)
    r = .009 * abd * (1 - g(x, .011)) * (1 - .9 * max(g(c.z - z, .010) for z in (1.165, 1.225, 1.285)))
    r += .012 * g((x - .085) / 1.3, .065) * g(c.z - 1.415, .055)  # pectorales
    r -= .007 * g(c.z - (1.335 + .25 * x), .010) * g(x - .08, .08)  # pliegue bajo el pecho
    r -= .005 * g(x, .010) * paso(1.33, 1.38, c.z) * (1 - paso(1.48, 1.52, c.z))
    r -= .006 * g(x - (.115 - .25 * (1.2 - c.z)), .012) * paso(1.05, 1.09, c.z) * (1 - paso(1.28, 1.34, c.z))
    return r * f
cuello = lambda c: 1 - math.sqrt((c.x / .118) ** 2 + ((c.y + .035) / .125) ** 2 + ((c.z - 1.625) / .125) ** 2)
sisa = lambda c: (abs(c.x) - .186) + .10 * (c.z - 1.45) - .30 * max(0, 1.40 - c.z)
bajo = lambda c: (1.055 - .03 * math.exp(-(c.x / .10) ** 2)) - c.z
torso = lambda c: .9 < c.z < 1.66 and abs(c.x) < .30
bm = trozo(torso, [cuello, sisa, bajo], .014, 5, musculo)
lazos = bordes(bm)
coraza = objeto('coraza', bm, 'bronce'); pesar(coraza, rigido)
for i, l in enumerate(lazos): pesar(tubo(f'ribete{i}', l, .0065, 'bronce'), rigido)
arbC = BVHTree.FromPolygons([v.co.copy() for v in coraza.data.vertices], [tuple(p.vertices) for p in coraza.data.polygons])

# --- túnica y pteruges
def falda(u, v):
    a = 2 * math.pi * u; z = mezcla(1.07, .70, v)
    r = cadera(a) + mezcla(-.012, .035, v) + v * .016 * math.sin(26 * a + 1.2 * math.sin(3 * a)) + v * .008 * math.sin(11 * a)
    return V((r * math.sin(a), -r * math.cos(a), z + .008 * math.sin(7 * a) * v))
o = rejilla('tunica', falda, 156, 14, 'tela', True); pesar(o, baja(1.05, .78, .92))
def tira(nombre, eje, ancho, largo, pt, mat='cuero'):
    """Tira de cuero con remate de bronce. pt(s, t): s a lo ancho (-1..1), t a lo largo (0..1)."""
    o = rejilla(nombre, lambda u, v: pt((u * 2 - 1), v), 2, 6, mat); grosor(o, .0045)
    c = pt(0, .90); n = (pt(1, .9) - pt(-1, .9)).cross(pt(0, 1) - pt(0, .8)).normalized()
    if n.dot(c - eje) < 0: n = -n
    q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = c + n * .004
    s = torno(nombre + 'r', [(0, .008), (.009, .006), (.015, 0)], 8, 'bronce', q)
    return o, s
for capa_, (n, largo, sep, fase) in enumerate([(22, .23, .050, 0), (22, .28, .036, .5)]):
    for i in range(n):
        a = 2 * math.pi * (i + fase) / n
        def pt(s, t, a=a):
            r = cadera(a) + mezcla(.004 if capa_ else .012, sep, paso(0, .5, t)) + .012 * t
            w = .031 * s * (1 if t < .95 else .8)
            return V((r * math.sin(a) + w * math.cos(a), -r * math.cos(a) + w * math.sin(a), mezcla(1.045, 1.045 - largo, t)))
        for o in tira(f'ptf{capa_}{i}', V((0, 0, .95)), .06, largo, pt): pesar(o, baja(1.05, .78, .92))

# --- hombros, brazales, grebas y sandalias
for l, s in (('l', 1), ('r', -1)):
    h, c = H['upperarm_' + l], H['lowerarm_' + l]; d = (c - h).normalized()
    fuera = V((s * .75, 0, .66)); fuera = (fuera - d * fuera.dot(d)).normalized(); lado = d.cross(fuera)
    for i in range(9):
        a = math.radians(-112 + 28 * i)
        def pt(w, t, a=a):
            q = h + d * mezcla(-.035, .115, t); r0 = fuera * math.cos(a) + lado * math.sin(a); tt = -fuera * math.sin(a) + lado * math.cos(a)
            k = arbol.ray_cast(q + r0 * .3, -r0); r = min(.115, (k[0] - q).length if k[0] else .07) + .012 + .012 * t
            return q + r0 * r + tt * w * .025
        for o in tira(f'pth{l}{i}', h, .05, .15, pt): pesar(o, lambda p, l=l, h=h, d=d: {'upperarm_' + l: .35 + .65 * paso(-.03, .06, (p - h).dot(d)), 'spine_03': .65 - .65 * paso(-.03, .06, (p - h).dot(d))})
    # brazal
    e, m = H['lowerarm_' + l], H['hand_' + l]; da = (m - e).normalized(); L = (m - e).length
    ta = lambda p, e=e, da=da: (p - e).dot(da)
    cerca = lambda p, e=e, da=da: ((p - e) - da * (p - e).dot(da)).length < .09 and -.02 < (p - e).dot(da) < L + .06
    bm = trozo(cerca, [lambda p: .07 - ta(p), lambda p: ta(p) - (L - .012)], .007, 3)
    lz = bordes(bm); o = objeto('brazal_' + l, bm, 'cuero'); pesar(o, pesos_cuerpo)
    for i, z in enumerate(lz): pesar(tubo(f'rb{l}{i}', z, .005, 'bronce'), pesos_cuerpo)
    # greba
    k, t = H['calf_' + l], H['foot_' + l]
    cerca = lambda p, s=s: p.x * s > 0 and .08 < p.z < .60
    sub = lambda p: p.z - (.505 + (.05 if p.y < k.y - .02 else .05 * paso(.03, -.02, p.y - k.y)))
    bm = trozo(cerca, [sub, lambda p: .118 - p.z], .009, 4, lambda c, n: .005 * max(0, -n.y) ** 3)
    lz = bordes(bm); o = objeto('greba_' + l, bm, 'bronce'); pesar(o, lambda p, l=l: {'calf_' + l: 1})
    for i, z in enumerate(lz): pesar(tubo(f'rg{l}{i}', z, .0055, 'bronce'), lambda p, l=l: {'calf_' + l: 1})
    # sandalia: tiras cortadas del propio pie y una suela con su contorno
    pie = lambda p, s=s: p.x * s > 0 and p.z < .14
    for i, (y0, y1) in enumerate([(-.155, -.130), (-.115, -.095), (-.080, -.058), (-.040, -.015)]):
        fy = lambda p: p.y + .35 * (p.z - .03)
        bm = trozo(pie, [lambda p, a=y0: a - fy(p), lambda p, a=y1: fy(p) - a, lambda p: .004 - p.z], .004, 1)
        o = objeto(f'tira{l}{i}', bm, 'cuero'); grosor(o, .003); pesar(o, pesos_cuerpo)
    planta = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .035]
    cx = sum(p.x for p in planta) / len(planta); cy = (min(p.y for p in planta) + max(p.y for p in planta)) / 2
    cont = []
    for i in range(40):
        a = 2 * math.pi * i / 40; dd = V((math.cos(a), math.sin(a)))
        cont.append(max((V((p.x - cx, p.y - cy)).length for p in planta if V((p.x - cx, p.y - cy)).length > .01 and V((p.x - cx, p.y - cy)).normalized().dot(dd) > .985), default=.05) + .006)
    cont = [(cont[i - 1] + 2 * cont[i] + cont[(i + 1) % 40]) / 4 for i in range(40)]
    niv = [(0, .004), (1, .004), (1, -.014), (0, -.014)]
    o = rejilla(f'suela_{l}', lambda u, v: V((cx + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.cos(2 * math.pi * u), cy + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.sin(2 * math.pi * u), niv[round(v * 3)][1])), 40, 3, 'cuero', True)
    pesar(o, lambda p, l=l: ({'ball_' + l: 1} if p.y < -.15 else {'foot_' + l: 1}))

# --- casco ático con penacho
ojos = [v.co for v in bpy.data.objects['Eyes'].data.vertices]; ZO = sum(p.z for p in ojos) / len(ojos)
gi = cuerpo.vertex_groups['head'].index
cab = [v.co for v in base.vertices if v.co.z > ZO - .02 and any(g.group == gi and g.weight > .5 for g in v.groups)]
x1 = max(p.x for p in cab if p.z > ZO + .03); y0, y1 = min(p.y for p in cab if p.z > ZO + .03), max(p.y for p in cab); zt = max(p.z for p in cab)
C = V((0, (y0 + y1) / 2 + .002, ZO + .035)); RX, RY, RZ = x1 + .017, (y1 - y0) / 2 + .019, zt - C.z + .02
print('ojos', ZO, 'cabeza', x1, y0, y1, zt)
BORDE = [(0, .040), (20, .034), (34, .016), (40, -.030), (47, -.080), (56, -.098), (68, -.080), (80, -.040), (92, -.022), (106, -.045), (120, -.085), (150, -.100), (180, -.104)]
def borde(g):
    g = abs(g)
    for (a, za), (b, zb) in zip(BORDE, BORDE[1:]):
        if g <= b: return ZO + mezcla(za, zb, paso(a, b, g))
def casco(u, v, extra=0):
    g = u * 360 - 180; a = math.radians(g); zb = borde(g); hz = V((math.sin(a), -math.cos(a)))
    LIM = .62  # parte de v que ocupa la cúpula
    if v < LIM:
        f = v / LIM * math.pi / 2; k, z = math.sin(f), C.z + RZ * math.cos(f)
        if z < zb: z = zb
    else:
        t = (v - LIM) / (1 - LIM); z = mezcla(C.z, zb, t); k = 1; bj = max(0, C.z - z)
        atras = paso(100, 150, abs(g)); k -= (1 - atras) * 1.1 * bj * (1 if abs(g) > 30 else 0) + atras * (.9 * bj - 34 * bj * bj * paso(.07, .15, bj))
    # ceja en relieve y arista
    e = extra + .0045 * math.exp(-((z - (ZO + .062 + .018 * math.cos(2 * a) * (abs(g) < 90))) / .006) ** 2) * (abs(g) < 100)
    return V((C.x + (RX * k + e * k) * hz.x, C.y + (RY * k + e * k) * hz.y, z + (extra * (1 - k) if v < LIM else 0)))
o = rejilla('casco', casco, 112, 32, 'bronce', True)
bm = bmesh.new(); bm.from_mesh(o.data); lz = [l for l in bordes(bm)]; bm.free()
enc = lambda p: {'head': 1}
grosor(o, .0035); pesar(o, enc)
for l in lz: pesar(tubo('ribete_casco', l, .004, 'bronce', lados=6), enc)
def cresta(t, h):  # t: 0 frente, 1 nuca; sigue la línea media del casco
    f = mezcla(math.radians(-52), math.radians(126), t); r = V((0, math.sin(f), math.cos(f)))
    p = C + V((0, r.y * (RY + h), r.z * (RZ + h)))
    return p, r
riel = [cresta(i / 24, .006)[0] for i in range(25)]
pesar(tubo('riel', riel, .011, 'bronce', False, 8), enc)
alto = lambda t: .085 * (.55 + .45 * paso(0, .25, t)) * (1 - .25 * paso(.75, 1, t))
def nucleo(u, v):
    p, r = cresta(v, .012); a = (u - .5) * 2; h = alto(v) * .80 * (1 - a * a) ** .5 if abs(a) < 1 else 0
    return p + r * h + V((a * .012 * (1 if h else 1), 0, 0))
pesar(rejilla('crin_nucleo', nucleo, 8, 40, 'crin'), enc)
bm = bmesh.new()
for i in range(170):
    for k in range(5):
        t = (i + random.random()) / 170; p, r = cresta(t, .012); L = alto(t) * random.uniform(.9, 1.08); x = (k - 2) * .0055 + random.uniform(-.002, .002)
        tg = V((0, r.z, -r.y)); w = .005; q = random.uniform(-.25, .25); lat = V((x * 1.1 + random.uniform(-.004, .004), 0, 0)); ap = tg * .02 * random.uniform(.2, 1.4)
        b0 = p + V((x, 0, 0)); an = tg * w + V((w * q * 2, 0, 0))
        vs = [bm.verts.new(b0 + r * L * s + lat * s * s + ap * s * s + sg * an * (1 - .75 * s * s)) for s in (0, .55, 1) for sg in (-1, 1)]
        for j in (0, 2): bm.faces.new((vs[j], vs[j + 1], vs[j + 3], vs[j + 2]))
pesar(objeto('crin', bm, 'crin'), enc)

# --- capa con sus broches
capa([arbol, arbC], cadera)
for s in (1, -1):
    p = V((s * .150, 0, 1.6)); h = arbC.ray_cast(p + V((0, -.03, .2)), V((0, 0, -1))); h2 = h[0] or V((s * .15, -.03, 1.58))
    q = Matrix.Translation(h2 + V((0, 0, .002))) @ V((0, -.3, 1)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(torno('broche', [(0, .016), (.010, .015), (.013, .009), (.021, .011), (.026, .006), (.027, 0)], 20, 'bronce', q), rigido)

# --- lanza y escudo, rígidos en su hueso
q = agarre('r')
mano = lambda p: {'hand_r': 1}
pesar(torno('asta', [(0, -.92), (.0115, -.92), (.0125, -.4), (.0135, 0), (.0125, .6), (.010, 1.02), (0, 1.02)], 12, 'madera', q), mano)
pesar(torno('empunadura', [(.0138, -.10), (.0158, -.095), (.0158, .095), (.0138, .10)], 12, 'cuero', q), mano)
pesar(torno('regaton', [(0, -1.08), (.006, -1.03), (.011, -.99), (.016, -.97), (.014, -.90), (.0125, -.89)], 10, 'bronce', q), mano)
pesar(torno('cubo', [(.0112, .97), (.017, .975), (.017, .99), (.013, 1.0), (.011, 1.06), (.007, 1.10)], 12, 'bronce', q), mano)
def hoja(u, v):
    z = mezcla(1.07, 1.40, v); an = .034 * math.sin(math.pi * min(1, v * 1.02) ** .62) ** .9 if 0 < v < 1 else .001
    a = u * 2 * math.pi; x = an * math.copysign(abs(math.cos(a)) ** 1.3, math.cos(a)); y = .0065 * (1 - .7 * v) * math.copysign(abs(math.sin(a)) ** 2.2, math.sin(a))
    return q @ V((x, y, z))
pesar(rejilla('hoja', hoja, 12, 16, 'acero', True), mano)

e, m = H['lowerarm_l'], H['hand_l']; da = (m - e).normalized(); cen = mezcla(e, m, .55)
fu = V((.8, 0, .6)); fu = (fu - da * fu.dot(da)).normalized()
q = Matrix.Translation(cen + fu * .075) @ Matrix((da.cross(fu).normalized(), da, fu)).transposed().to_4x4()
if q.to_3x3().determinant() < 0: print('OJO espejo')
R = .43; prof = lambda r: .085 * (1 - (r / R) ** 2)
ant = lambda p: {'lowerarm_l': 1}
pesar(torno('escudo', [(r, prof(r)) for r in [0, .05, .1, .15, .2, .25, .3, .345]], 72, 'esmalte', q), ant)
pesar(torno('escudo_aro', [(.343, prof(.345) - .002), (.343, prof(.345) + .005), (.352, prof(.352) + .007), (.36, prof(.36) + .004), (.40, .017), (.425, .012), (.437, .004), (.434, -.006), (.42, -.008), (.35, prof(.35) - .012)], 72, 'bronce', q), ant)
dorso = torno('escudo_dorso', [(r, prof(r) - .012) for r in [0, .1, .2, .3, .35]], 72, 'cuero', q); dorso.data.flip_normals(); pesar(dorso, ant)  # mira hacia el brazo
pesar(torno('umbo', [(0, .118), (.02, .116), (.04, .108), (.055, .096), (.062, .088), (.075, .089), (.082, .080)], 40, 'bronce', q), ant)
bm = bmesh.new()  # estrella de dieciséis puntas repujada
N = 16; arr = []
for i in range(2 * N):
    a = math.pi * i / N; r = (.30 if i % 4 == 0 else .20) if i % 2 == 0 else .105
    arr.append((r, a))
def pp(r, a, h): return q @ V((r * math.cos(a), r * math.sin(a), prof(r) + h))
for i in range(0, 2 * N, 2):
    r, a = arr[i]; b = math.pi / N
    A, B, D = pp(.075, a - b, .001), pp(.105, a - b, .001), pp(r, a, .0015); E, F = pp(.105, a + b, .001), pp(.075, a + b, .001); G = pp(.08, a, .010); K = pp((r + .1) / 2, a, .008)
    vs = [bm.verts.new(x) for x in (A, B, D, E, F, G, K)]
    for c in ((0, 1, 6, 5), (1, 2, 6), (2, 3, 6), (3, 4, 5, 6)): bm.faces.new([vs[j] for j in c])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
pesar(objeto('estrella', bm, 'bronce', False), ant)

# --- quitar lo que la ropa tapa para que nada asome
def tapado(p):
    if abs(p.x) < .3 and .86 < p.z < 1.62 and max(cuello(p), sisa(p)) < (-.12 if cuello(p) > sisa(p) else -.02) and sisa(p) < -.02 and (p.z > 1.0 or abs(p.x) < .3) : return True
    return .14 < p.z < .50 and abs(p.x) < .35
quitar(cuerpo, tapado)
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['Hair'].data)

for v in bm.verts:  # recoge la melena hacia la nuca para que salga por debajo del casco
    k = mezcla(1, .62, paso(ZO - .26, ZO - .07, v.co.z)); v.co.x *= k; v.co.y = mezcla(C.y + .055, v.co.y, k)
cortar(bm, lambda p: p.z - (ZO - .07)); cortar(bm, lambda p: (C.y + .02 + .25 * max(0, ZO - .10 - p.z)) - p.y); cortar(bm, lambda p: 1.44 - p.z)
bm.to_mesh(bpy.data.objects['Hair'].data); bm.free()
terminar(['Eyes', 'Eyebrows', 'Eyelashes', 'Hair'])
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/a1.png', (.7, -2.6, 1.3), (0.0, 0, 1.2), 700, 800, 55, 12)
    ver.render(OBRA + '/a2.png', (.35, -1.1, 1.78), (0, 0, 1.62), 600, 600, 55, 12)
    ver.render(OBRA + '/a3.png', (-1.6, 3.6, 1.5), (0, 0, 1.2), 500, 600, 60, 12)
