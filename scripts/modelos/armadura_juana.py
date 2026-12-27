# Viste a Juana de Arco: arnés de placas, gorjal, sobreveste azul sembrada de lises de oro, melena lisa, espada y estandarte blanco.
from ropero import *
material('azul_j', 'tela', (.020, .050, .220), (.050, .130, .450))  # azul real

# --- melena lisa propia: un casquete ceñido al cráneo que cae en mechones hasta poco antes de los hombros
piel = arbol
cima = piel.ray_cast(V((0, CR.y, 3)), V((0, 0, -1)))[0].z; ZE = cima - .105; ZP = H['clavicle_l'].z + .080  # ecuador del cráneo y largo del pelo
C = V((0, (piel.ray_cast(V((0, -1, ZE + .05)), V((0, 1, 0)))[0].y + piel.ray_cast(V((0, 1, ZE + .05)), V((0, -1, 0)))[0].y) / 2, ZE))
NU, NV, NC = 96, 28, 12
def radio_(d): h = piel.ray_cast(C, d); return min(.125, (h[0] - C).length) if h[0] else .1
R = [[radio_(V((math.sin(2 * math.pi * u / NU) * math.cos(e), -math.cos(2 * math.pi * u / NU) * math.cos(e), math.sin(e)))) for u in range(NU)] for e in [math.pi / 2 * (1 - k / NC) for k in range(NC + 1)]]
R = [[sum(f[(u + k) % NU] for k in (-2, -1, 0, 1, 2)) / 5 for u in range(NU)] for f in R]  # las orejas no hacen bulto
mech = lambda u: math.sin(u * 2.399) * .5 + math.sin(u * .9 + 1.3) * .5  # cada columna es un mechón, con su largo
def flanco(u): a = 2 * math.pi * u / NU; return paso(1.05, 1.40, abs(math.atan2(math.sin(a), math.cos(a))))  # 0 en la cara, 1 a los lados y detrás
def columna(u, t, extra):
    a = 2 * math.pi * u / NU; da = abs(math.atan2(math.sin(a), math.cos(a))); k = flanco(u); mejilla = k * (1 - paso(1.6, 2.2, da))
    p = C + V((math.sin(a), -math.cos(a), 0)) * (R[NC][u] + .008 + extra * k + .003 * (u % 3 - 1) * t) * (1 - (.10 + .14 * mejilla) * t * k)
    p.z = ZE + (ZP + .022 * mech(u) - ZE) * k * t; return p
def falta(u):  # cuánto hay que abrir la caída para que no toque orejas ni cuello
    m = 0.
    for i in range(1, 17):
        p = columna(u, i / 16, 0.); q, n, _, d = piel.find_nearest(p); m = max(m, d + .010 if (p - q).dot(n) < 0 else .010 - d)
    return min(.04, max(0., m))
EX = [falta(u) for u in range(NU)]
for _ in range(2): EX = [max(EX[(u + k) % NU] for k in (-1, 0, 1)) for u in range(NU)]
for _ in range(3): EX = [sum(EX[(u + k) % NU] for k in (-1, 0, 1)) / 3 for u in range(NU)]
def pelo(uu, vv):
    u = round(uu * NU) % NU; iv = round(vv * NV); a = 2 * math.pi * u / NU; k = flanco(u)
    if iv <= NC:
        e = math.pi / 2 * (1 - iv / NC); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        p = C + d * (R[iv][u] + .008 + .0025 * (u % 2 * 2 - 1) * paso(2, 6, iv) + EX[u] * k * (lambda x: x * x * (3 - 2 * x))(max(0., (iv - 4) / (NC - 4))))
    else: p = columna(u, (iv - NC) / (NV - NC), EX[u])
    zf = ZO + .034  # flequillo fino y recto sobre las cejas, pegado a la frente
    if p.z < zf and k < 1: q, n = piel.find_nearest(V((p.x, p.y, zf)))[:2]; p = p.lerp(q + n * .005, 1 - k)
    return p
pesar(rejilla('melena', pelo, NU, NV, tinte_pelo((.050, .026, .014)), True), cabeza)

# --- arnés: malla donde asoma, placas en brazos y piernas, gorjal y sobreveste heráldica
prenda('cota', 'malla', ZC - .04, ZN + .01, .008, 1.95, (.064, .045), 4)
prenda('sayo', 'azul_j', ZT - .03, ZN - .03, .020, -.02, (.080, .085), 10); faldon('sobreveste', 'azul_j', ZT - .01, ZR + .10, .075, 10, .006, .022, (0, 10))
def lis(x, z): return (x / .010) ** 2 + ((z - .006) / .028) ** 2 < 1 or abs(z + .008) < .004 and abs(x) < .018 or math.hypot(abs(x) - .015, z - .008) < .009
def siembra(p, yc, n, k):  # n lises por fila alrededor del cuerpo, al tresbolillo: se miden sobre la tela, no proyectadas
    r = math.hypot(p.x, p.y - yc); a = math.atan2(p.x, yc - p.y); j = round((ZH - .085 - p.z) / .105); da = (a / (2 * math.pi) * n - (j % 2) / 2 + .5) % 1 - .5
    return lis(da * 2 * math.pi / n * r / k, (p.z - ZH + .085 + .105 * j) / k)
for nom, n, k in (('sayo', 6, 1.35), ('sobreveste', 10, 1.6)):  # el torso es más estrecho: menos lises y algo menores
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .006], cuts=1, use_grid_fill=True)  # malla fina: el borde del dibujo sale limpio en la textura
    ys = [v.co.y for v in bm.verts]; yc = (min(ys) + max(ys)) / 2  # el torso no está centrado en el eje
    bm.to_mesh(o.data); bm.free(); teñir(o, 'oro', lambda p, yc=yc, n=n, k=k: siembra(p, yc, n, k))
lazo_cinto('cuero_c', 'oro', 0, .027, .026); cuello_alto('placa', .050, 'oro', .014)
for l in 'lr':
    s = 1 if l == 'l' else -1; h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]; da = (m - c).normalized()
    hombrera('guardabrazo', 'placa', l, 1.3, .15, 2, .040, 'oro', .008); cupula('hombro_' + l, h + V((s * .012, 0, .016)), V((s * .7, 0, .75)), (.084, .088, .066), 1.45, 'placa', lambda p, l=l: {'upperarm_' + l: .6, 'clavicle_' + l: .4})
    aro('canon', l, 'upperarm', 'lowerarm', .34, .90, .014, 'placa', 'oro'); aro('brazal', l, 'lowerarm', 'hand', .10, .92, .016, 'placa', 'oro', .006)
    cupula('codal_' + l, c + V((0, .012, 0)), V((s * .3, 1, 0)), (.055, .060, .050), 1.5, 'placa', en('upperarm_' + l, 'lowerarm_' + l))
    bm = trozo(lambda p, s=s, c=c, da=da, L=(m - c).length: p.x * s > abs(c.x) - .02 and (p - c).dot(da) > L - .03, [], .004, 2, subdiv=0); pesar(objeto('guantelete_' + l, bm, 'placa'), pesos_cuerpo)
    aro('quijote', l, 'thigh', 'calf', .30, .92, .014, 'placa', 'oro'); aro('corva', l, 'thigh', 'calf', .86, 1.16, .008, 'malla'); aro('greba', l, 'calf', 'foot', .10, .98, .015, 'placa', 'oro'); escarpe(l, 'placa')
    cupula('rodillera_' + l, H['calf_' + l] + V((0, -.022, 0)), V((0, -1, 0)), (.064, .072, .056), 1.45, 'placa', rodilla(l))

# --- espada de mano y media en la derecha
espada('r', .90, .030, 0, ('oro', .21), 'cuero_c', 'oro')

# --- estandarte en la izquierda: asta con moharra y un paño blanco de dos puntas, con lises y ribete de oro, en tres huesos que ondean
q = asta('l', 1.40, 1.12, 'madera', 'oro'); tallo(q, 'moharra', [(.0145, 1.38), (.024, 1.40), (.014, 1.43), (.030, 1.48), (.022, 1.54), (0, 1.64)], 'oro', 'l')
eje = q.to_3x3() @ V((0, 0, 1)); vuelo = (V((0, 0, 1)) - eje * eje.z).normalized(); o0 = q.translation; LV, AV, Z0 = .96, .64, .66
cadena('bandera', [o0 + eje * (Z0 + AV / 2) + vuelo * (LV * i / 3) for i in range(4)], 'hand_l')
def pano(u, v): return o0 + eje * (Z0 + AV * v * (1 - .16 * u) + AV * .08 * u) + vuelo * (u * LV * (1 - .24 * (1 - abs(2 * v - 1)) * paso(.55, 1, u)) + .012)
o = rejilla('bandera', pano, 96, 64, 'blanco')
pesar(o, lambda p: (lambda t: {f'bandera_{i+1}': max(0, 1 - abs(t - i - .5)) if 0 < i < 2 or .5 < t < 2.5 else float(i == (0 if t <= .5 else 2)) for i in range(3)})((p - o0).dot(vuelo) / LV * 3))
def en_pano(p):  # ribete arriba, abajo y junto al asta, un lis grande y dos menores hacia las puntas
    x = (p - o0).dot(vuelo); u = x / LV; v = ((p - o0).dot(eje) - Z0 - AV * .08 * u) / (AV * (1 - .16 * u)); y = AV * v
    return v < .07 or v > .93 or x < .045 or lis((x - .30) / 4.2, (y - .30) / 4.2) or lis((x - .64) / 2.2, (y - .46) / 2.2) or lis((x - .64) / 2.2, (y - .17) / 2.2)
teñir(o, 'oro', en_pano); sc['bandera'] = [*(o0 + eje * Z0), *eje, *vuelo]
fin(1.9, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
