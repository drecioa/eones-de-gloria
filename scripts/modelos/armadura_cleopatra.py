# Viste a Cleopatra: túnica blanca drapeada, collar usej, cinturón con esmeralda, capa verde ribeteada, peluca con diadema y cobra, áspid en el brazo, cetro de loto y daga curva.
from ropero import *
material('lino_c', 'tela', (.42, .39, .33), (.74, .70, .62)); material('verde_c', 'tela', (.004, .036, .018), (.014, .110, .055)); material('oro_c', 'metal', (.60, .34, .08), (.88, .60, .19))
material('esmalte_v', 'laca', (.004, .060, .032), (.012, .16, .085)); material('gema', 'laca', (.004, .11, .045), (.012, .34, .13)); material('kohl', 'laca', (.003, .003, .004), (.008, .007, .009))
material('aspid', 'laca', (.030, .090, .012), (.14, .30, .045), escamas=150); material('vientre', 'laca', (.40, .38, .16), (.62, .58, .30))
ACABADO['piel'] = dict(valor=.74, sat=1.15, tinte=(1., .86, .72))  # piel tostada
O_ = 'oro_c'
delante = lambda sups, x, z, sep: min((ante(t, x, z, sep) for t in sups), key=lambda p: p.y)

# --- túnica: cuerpo cruzado con pliegues en diagonal y falda plisada hasta los tobillos
def cruzado(c, n):  # los pliegues van de cada hombro a la cadera contraria y se cruzan en el centro
    s = math.copysign(1, c.x + .35 * (c.z - ZT) - .03); return .0045 * math.sin(((c.z - ZT) + s * c.x * 1.7) * 2 * math.pi / .056) * (1 if c.y < .02 else .5)
prenda('corpino', 'lino_c', ZT - .015, ZH + .03, .011, .06, (.100, .170), 8, cruzado, ribete=O_)
falda = faldon('vestido', 'lino_c', ZT + .01, .050, .150, 25, .016, .012)
pesar(tubo('bajo', [falda(i / 150, 1) for i in range(150)], .008, O_), tronco)
banda('cinto', O_, ZT + .034, ZT - .050, .027, .008, ribete=O_); banda('cinto_v', 'esmalte_v', ZT + .008, ZT - .024, .033, .006)
colgante('panel', O_, 0, 8.5, ZT - .04, ZR - .16, 1, .034, None, .130); colgante('panel_v', 'esmalte_v', 0, 5, ZT - .06, ZR - .135, 1, .041, None, .130)
hz = cen(0, talle(0, ZT) + .041, ZT - .008); esfera('engaste', hz, .043, O_, tronco, (.92, .30, 1.12)); esfera('esmeralda', hz + V((0, -.007, 0)), .034, 'gema', tronco, (.90, .42, 1.14))

# --- joyas
piel = superficie('corpino') + [arbol]
def pega(p, sep):  # apoya un punto sobre lo que más sobresalga ahí, piel o túnica
    q, n = min((t.find_nearest(p)[:2] for t in piel), key=lambda k: (p - k[0]).dot(k[1])); return q + n * sep, n
FILAS = (O_, 'esmalte_v', 'esmalte_v', O_, 'esmalte_v', O_, O_, 'esmalte_v', O_); NF = len(FILAS); P = []  # el usej crece desde el cuello pegado al cuerpo: así todas las filas miden lo mismo
for i in range(72):
    a = 2 * math.pi * i / 72; d = V((math.sin(a), -math.cos(a), 0)); c = V((0, H['neck_01'].y, ZN + .012 - .050 * max(0, math.cos(a)) ** 1.5)); p, n = pega(c + d * min(.080, arbol.ray_cast(c, d)[3] or .06), .010); f_ = [p]
    for _ in range(NF): p, n = pega(p + (d - n * n.dot(d)).normalized() * .0125, .010); f_.append(p)
    P.append(f_)
for _ in range(22): P = [[(P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % 72][j]) / 4 if j in (0, NF) else (P[i - 1][j] + P[(i + 1) % 72][j] + P[i][j - 1] + P[i][j + 1] + P[i][j] * 2) / 6 for j in range(NF + 1)] for i in range(72)]
def fuera_(p): q, n = pega(p, 0); return q + n * max(.010, (p - q).dot(n))
P = [[fuera_(p) for p in f_] for f_ in P]; en_hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
o = rejilla('usej', lambda u, v: P[round(u * 72) % 72][round(v * NF)], 72, NF, O_, True); o.data.materials.append(sastre.MATS['esmalte_v'])
kf = KDTree(72 * NF); [kf.insert((P[i][j] + P[(i + 1) % 72][j] + P[i][j + 1] + P[(i + 1) % 72][j + 1]) / 4, i * NF + j) for i in range(72) for j in range(NF)]; kf.balance()
for c in o.data.polygons: k = kf.find(c.center)[1]; c.material_index = int(FILAS[k % NF] != O_ and (k // NF) % 3 > 0)  # los esmaltes van en placas separadas por oro
grosor(o, .004); pesar(o, en_hombros)
for j in (0, 3, 6, NF): pesar(tubo(f'usej_r{j}', [P[i][j] + pega(P[i][j], 0)[1] * .003 for i in range(72)], .0055 if j in (0, NF) else .0032, O_), en_hombros)

for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .46, .60, .008, 'esmalte_v', O_); aro('muneca', l, 'lowerarm', 'hand', .62, .96, .009, O_, O_, .004); sandalia(l, O_)
    for t in (.70, .79, .88):  # el puño de oro va en anillos
        h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); c = h.lerp(m, t)
        pesar(tubo(f'anillo_{l}{t}', [c + r * ((arbol.ray_cast(c, r)[3] or .03) + .013) for r in [x * math.cos(a) + y * math.sin(a) for a in [2 * math.pi * k / 20 for k in range(20)]]], .0035, O_, True, 5), lambda p, l=l: {'lowerarm_' + l: 1})

# --- capa verde con orla de oro, prendida bajo el collar
capa([arbol, *superficie('corpino', 'usej')], lambda a: talle(a, ZC) + .02, ZH - 1.53, .96, .015, 'verde_c')
o = bpy.data.objects['capa']; bm = bmesh.new(); bm.from_mesh(o.data); kb = KDTree(len(bm.verts)); [kb.insert(v.co, v.index) for v in bm.verts if v.is_boundary]; kb.balance(); bm.free()
teñir(o, O_, lambda p: kb.find(p)[2] < .017)

# --- peluca: melena negra y recta hasta los hombros, con flequillo
ZP = H['clavicle_l'].z + .035
melena_lisa((.010, .008, .009), ZP, .020, .0040, .004, (.88, 1.12), (.036, .013), lambda p: {'head': (k := .45 + .55 * paso(ZN, ZO - .05, p.z)), 'spine_03': 1 - k}, .02)
MEL = superficie('melena')[0]; cae_ = superficie('usej', 'corpino', 'melena')
for s in (1, -1):  # tres mechones gruesos por lado: salen de la sien ceñidos a la peluca, caen rectos hasta el collar y llevan dos canutos de oro cada uno
    for i in range(3):
        a = s * (1.10 + .23 * i); d = V((math.sin(a), -math.cos(a), 0)); za, zb = ZO + .030, ZP - .034 + .012 * i; N = 24; l = []
        for k in range(N + 1):
            z = mezcla(za, zb, k / N); c = V((0, CR.y, z)); r = max((h[3] and .4 - h[3] or 0) for h in (t.ray_cast(c + d * .4, -d) for t in (cae_ if z < ZP + .05 else [MEL])))
            l.append(max(r + .007, l[-1] - .0015 if l else 0))  # donde la peluca se acaba no se mete hacia el cuello
        for _ in range(8): l = [l[0]] + [max(y, (x + y * 2 + w) / 4) if j > N * .7 else (x + y * 2 + w) / 4 for j, (x, y, w) in enumerate(zip(l, l[1:], l[2:]))] + [l[-1]]
        l = [V((0, CR.y, mezcla(za, zb, k / N))) + d * (r - .012 * (1 - paso(0, .2, k / N))) for k, r in enumerate(l)]
        w = lambda p: {'head': (k := .45 + .55 * paso(ZN, ZO - .05, p.z)), 'spine_03': 1 - k}  # el mismo reparto que la peluca, para que no se separen
        for j in (-1, 0, 1):  # cada mechón son tres hebras gruesas que se juntan en la punta
            t = V((d.y, -d.x, 0)) * j * .0075; pesar(tubo(f'mechon{s}{i}{j}', [p + t * (1 - paso(.90, 1, k / N) * .6) for k, p in enumerate(l)], .0075, 'pelo_x', False, 7, [.0078 * (1 - .75 * paso(.90, 1, k / N)) for k in range(N + 1)]), w)
        for k in (9 + 2 * i, 18 + i): pesar(rejilla(f'canuto{s}{i}{k}', lambda u, v, k=k: l[k] + V((0, 0, .011 - .022 * v)) + V((d.y, -d.x, 0)) * .0182 * math.cos(2 * math.pi * u) + d * .0112 * math.sin(2 * math.pi * u), 16, 3, O_, True), w)

# --- diadema con esmeralda y cobra con la capucha abierta
def ceñida(z, sep):  # contorno de la peluca a una altura
    c = V((0, CR.y, z)); ds = [V((math.sin(a), -math.cos(a), 0)) for a in [2 * math.pi * i / 48 for i in range(48)]]
    return [c + d * ((h[0] - c).length + sep if (h := MEL.ray_cast(c + d * .4, -d))[0] else .1) for d in ds]
z0 = ZO + .066; A, B_ = ceñida(z0 - .012, .004), ceñida(z0 + .012, .004)
o = rejilla('diadema', lambda u, v: A[round(u * 48) % 48].lerp(B_[round(u * 48) % 48], v), 48, 1, O_, True); grosor(o, .004); pesar(o, cabeza)
for n, L_ in (('d0', A), ('d1', B_)): pesar(tubo(n, [p + V((p.x, p.y - CR.y, 0)).normalized() * .003 for p in L_], .0042, O_, True, 6), cabeza)
fr = A[0].y - .004
def cobra(u, v):  # sube en ese, con la capucha abierta
    a = 2 * math.pi * u; an = .008 + .024 * math.exp(-((v - .55) / .22) ** 2); return V((an * math.cos(a), fr - .010 - .014 * math.sin(v * 3.4) - .010 * paso(.7, 1, v) + (.007 + .002 * v) * math.sin(a), z0 + .004 + .088 * v))
pesar(rejilla('cobra', cobra, 16, 18, O_, True), cabeza); esfera('gema_d', V((0, fr - .012, z0)), .014, 'gema', cabeza, (1, .5, 1.15))
esfera('cobra_c', V((0, fr - .032, z0 + .094)), .0125, O_, cabeza, (.95, 1.75, .72))
for s in (1, -1): esfera(f'ojo_c{s}', V((s * .0085, fr - .042, z0 + .098)), .0030, 'gema', cabeza)
for s in (1, -1):  # pendientes en abanico, por delante de la peluca
    px, pz = s * .078, ZO - .058; py = min(ante(MEL, px, pz, .010).y, CR.y - .040)
    o = rejilla(f'pendiente{s}', lambda u, v, px=px, py=py, pz=pz: V((px + math.sin((u - .5) * 1.0) * (.008 + .040 * v), py - .002 * math.cos(u * 6 * math.pi), pz - math.cos((u - .5) * 1.0) * (.008 + .040 * v))), 12, 3, O_); grosor(o, .003); pesar(o, cabeza); esfera(f'boton{s}', V((px, py - .003, pz)), .0085, 'gema', cabeza, (1, .6, 1))
for s in (1, -1):  # raya de kohl alrededor de cada ojo, rematada hacia la sien
    oj = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x * s > 0]; ex = (min(p.x for p in oj) + max(p.x for p in oj)) / 2; fo = min(p.y for p in oj); cara = lambda x, z: arbol.find_nearest(V((x, fo - .002 + .9 * max(0, abs(x) - abs(ex) - .008), z)))[0] + V((0, -.0008, 0))
    raya = [cara(ex + s * (-.0155 + .031 * t + .016 * max(0, t - 1)), ZO + .0085 * math.sin(math.pi * min(1, t)) ** .8 + .004 * max(0, t - 1)) for t in [1.55 * i / 18 for i in range(19)]]; baja_ = [cara(ex + s * (-.0155 + .031 * t), ZO - .0065 * math.sin(math.pi * t)) for t in [i / 10 for i in range(11)]]
    for l, r in ((raya, .0019), (baja_, .0013)): pesar(tubo('raya', l, r, 'kohl', False, 5, [r * (1.1 - .7 * i / len(l)) for i in range(len(l))]), cabeza)

# --- áspid enroscado en el antebrazo derecho, con la cabeza erguida hacia la mano
h, m = H['lowerarm_r'], H['hand_r']; d = (m - h).normalized(); x = V((-.6, -.45, .7)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); L = (m - h).length; en_brazo = lambda p: {'lowerarm_r': 1}
def rosca(t):
    a = 2 * math.pi * 2.4 * (t - 1); r = x * math.cos(a) + y * math.sin(a); q = h + d * L * mezcla(.06, .56, t); k = arbol.ray_cast(q, r); return q + r * ((k[3] if k[0] else .04) + .009)
N = 44; cu = [rosca(i / N) for i in range(N + 1)]; fu = (cu[-1] - (h + d * (cu[-1] - h).dot(d))).normalized(); cu += [cu[-1] + d * .034 * math.sin(i * .42) + fu * .040 * (1 - math.cos(i * .42)) for i in range(1, 6)]
pesar(tubo('aspid', cu, .009, 'aspid', False, 8, [.0095 * min(1, .25 + i / 16) for i in range(len(cu))]), en_brazo)
q = mira(cu[-1], d + fu * .35); o = rejilla('aspid_c', lambda u, v: q @ V(((k := math.sin(math.pi * (.18 + .82 * v)) ** .6) * .0155 * math.cos(2 * math.pi * u), k * .0095 * math.sin(2 * math.pi * u), -.010 + .046 * v)), 12, 8, 'aspid', True); pesar(o, en_brazo)

# --- daga curva en la derecha y cetro de loto en la izquierda
q = agarre('r', .8)
tallo(q, 'puno', [(0, -.078), (.018, -.074), (.018, -.062), (.011, -.05), (.0135, 0), (.011, .045), (0, .05)], 'esmalte_v', 'r'); tallo(q, 'pomo', [(0, -.082), (.017, -.080), (.020, -.072), (.017, -.063), (0, -.060)], O_, 'r'); tallo(q, 'guarda', [(0, .044), (.032, .046), (.034, .054), (0, .062)], O_, 'r')
filo(q, 'daga', 'hoja', 'r', .056, .30, .021, .014, .006, lambda v: (1 - v) ** .5)
q = agarre('l')
tallo(q, 'cetro', [(0, -1.08), (.012, -1.08), (.0125, .40), (0, .40)], O_, 'l')
for z in (-1.06, -.30, -.12, .12, .30, .385): tallo(q, 'anilla', [(.012, z - .014), (.019, z - .008), (.019, z + .008), (.012, z + .014)], O_, 'l')
for i in range(6):  # pétalos del loto alrededor de la esmeralda
    a = 2 * math.pi * i / 6; r = V((math.cos(a), math.sin(a), 0)); t = V((-math.sin(a), math.cos(a), 0))
    o = rejilla(f'petalo{i}', lambda u, v, r=r, t=t: q @ (r * (.012 + .050 * v ** 1.4 - .010 * (2 * u - 1) ** 2) + t * (2 * u - 1) * .030 * math.sin(math.pi * (.12 + .80 * v)) + V((0, 0, .395 + .105 * v - .012 * (2 * u - 1) ** 2))), 6, 8, O_); grosor(o, .004); pesar(o, lambda p: {'hand_l': 1})
tallo(q, 'orbe', [(.030 * math.sin(math.pi * i / 10), .485 - .042 * math.cos(math.pi * i / 10)) for i in range(11)], 'gema', 'l', 16); tallo(q, 'aro_o', [(.028, .478), (.035, .482), (.035, .490), (.028, .494)], O_, 'l', 18)

quitar(cuerpo, lambda p: p.z < ZH - .16 and por_brazo(p) < .02 and p.z > .13 or p.z > ZO + .075)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
