# Viste a Juana de Arco: arnés de placas, gorjal, sobreveste azul sembrada de lises de oro, melena lisa, espada y estandarte blanco.
from ropero import *
material('azul_j', 'tela', (.020, .050, .220), (.050, .130, .450))  # azul real

melena_lisa((.050, .026, .014), H['clavicle_l'].z + .080)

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
NB = 8; cadena('bandera', [o0 + eje * (Z0 + AV / 2) + vuelo * (LV * i / NB) for i in range(NB + 1)], 'hand_l')
def pano(u, v): return o0 + eje * (Z0 + AV * v * (1 - .16 * u) + AV * .08 * u) + vuelo * (u * LV * (1 - .24 * (1 - abs(2 * v - 1)) * paso(.55, 1, u)) + .012)
o = rejilla('bandera', pano, 96, 64, 'blanco')
pesar(o, lambda p: (lambda t: {f'bandera_{i+1}': max(0, 1 - abs(t - i - .5)) for i in range(NB)})(min(max((p - o0).dot(vuelo) / LV * NB, .5), NB - .5)))
def en_pano(p):  # ribete arriba, abajo y junto al asta, un lis grande y dos menores hacia las puntas
    x = (p - o0).dot(vuelo); u = x / LV; v = ((p - o0).dot(eje) - Z0 - AV * .08 * u) / (AV * (1 - .16 * u)); y = AV * v
    return v < .07 or v > .93 or x < .045 or lis((x - .30) / 4.2, (y - .30) / 4.2) or lis((x - .64) / 2.2, (y - .46) / 2.2) or lis((x - .64) / 2.2, (y - .17) / 2.2)
teñir(o, 'oro', en_pano); sc['bandera'] = [*(o0 + eje * Z0), *eje, *vuelo]
fin(1.9, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
