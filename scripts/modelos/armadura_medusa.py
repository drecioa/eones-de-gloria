# Viste a Medusa: cabellera de serpientes, corpiño negro y oro, y vestido verde abierto. Todo es geometría propia.
from sastre import *
material('serpiente', 'laca', (.035, .075, .016), (.12, .20, .045), escamas=95); material('verde', 'tela', (.008, .045, .022), (.022, .11, .052)); material('oro', 'metal', (.50, .28, .08), (.76, .50, .17)); material('negro', 'cuero', (.008, .010, .006), (.035, .040, .022))
material('ojo', 'laca', (.85, .75, .04), (1, .92, .12)); material('lengua', 'laca', (.25, .01, .02), (.45, .03, .04))
ACABADO['piel'] = dict(valor=.62, tinte=(.50, .80, .30)); ACABADO['ojos'] = (2.2, 1.9, .2)

prenda('corpino', 'negro', ZC, ZH - .035, .010, -.03, (.12, .17), 12, ribete='oro')
faldon('vestido', 'verde', ZT + .01, .060, .165, 21, .017, .016)
banda('cinto', 'oro', ZT + .020, ZT - .028, .020, ribete='oro')
def manto(u, v):  # paño cruzado del hombro izquierdo a la cadera derecha
    x = mezcla(.135, -.135, v); z = mezcla(ZH + .010, ZT + .01, v) + (u - .5) * mezcla(.07, .13, v); k = arbT.ray_cast(V((x, -.6, z)), V((0, 1, 0)))
    return V((x, (k[0].y if k[0] else -.06) - .030 - .006 * math.sin(u * 19), z))
P = [[manto(i / 14, j / 24) for j in range(25)] for i in range(15)]
for _ in range(3): P = [[(P[max(0, i - 1)][j] + P[min(14, i + 1)][j] + P[i][j] * 2 + P[i][max(0, j - 1)] + P[i][min(24, j + 1)]) / 6 for j in range(25)] for i in range(15)]
o = rejilla('manto', lambda u, v: P[round(u * 14)][round(v * 24)] + V((0, -.006 - .004 * math.sin(u * 19), 0)), 14, 24, 'verde'); grosor(o, .004); pesar(o, rigido)
esfera('broche', P[7][1] + V((0, -.012, .01)), .032, 'oro', rigido, (1, .45, 1))
capa([arbol, *superficie('corpino')], lambda a: talle(a, ZC) + .02, ZH - 1.53, .62, .015, 'verde')
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .40, .66, .006, 'oro', 'oro'); aro('muneca', l, 'lowerarm', 'hand', .30, .95, .007, 'negro', 'oro'); aro('tobillera', l, 'calf', 'foot', .80, .93, .006, 'oro'); sandalia(l)

# --- serpientes: nacen del cráneo, se abren y levantan la cabeza
concha('casquete', 'serpiente', lambda g: ZO + (.050 if abs(g) < 45 else mezcla(.050, -.055, paso(45, 80, abs(g)))), .010)
cinta('diadema', 'oro', ZO + .060, .016, .016)
N = 26
for i in range(N):
    f = math.acos(1 - 1.25 * (i + .5) / N); a = i * 2.39996  # reparto en espiral por la cúpula
    n = V((math.sin(f) * math.cos(a), math.sin(f) * math.sin(a), math.cos(f)))
    if n.y < -.35 and n.z < .45: n = V((n.x, -n.y * .4, .6)).normalized()
    b = CR + V((n.x * CX, n.y * CY, n.z * CZ)); L = random.uniform(.20, .32); fa = random.uniform(0, 6.28); lat = n.cross(V((.3, .2, 1))).normalized(); ot = n.cross(lat)
    l = []
    for k in range(19):
        t = k / 18; amp = .040 * t * (1.2 - .5 * t)
        l.append(b + n * L * (t - .28 * t ** 3) + lat * amp * math.sin(fa + 7.5 * t) + ot * amp * math.cos(fa * 1.7 + 6 * t) + V((n.x * .05, -.015, -.17 * (1 - max(0, n.z)) - .02)) * t * t)
    pesar(tubo(f'serp{i}', l, .014, 'serpiente', False, 8, [.0165 - .0065 * (k / 18) ** 2 if k < 17 else .012 for k in range(19)]), cabeza)
    d = (l[-1] - l[-3]).normalized(); d = (d + V((n.x * .6, -.7, .05))).normalized(); m = Matrix.Translation(l[-1]) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(torno(f'cab{i}', [(0, -.016), (.012, -.012), (.020, .004), (.019, .016), (.012, .034), (.006, .044), (0, .046)], 10, 'serpiente', m @ Matrix.Diagonal((1.1, .72, 1, 1))), cabeza)
    for s in (1, -1): esfera('ojito', m @ V((s * .0165, .008, .016)), .0042, 'ojo', cabeza)
    if i % 3 == 0: pesar(tubo('lengua', [m @ V((0, 0, .044 + .009 * k)) for k in range(4)], .0022, 'lengua', False, 4), cabeza)

quitar(cuerpo, lambda p: ZC + .03 < p.z < ZH - .17 and abs(p.x) < .16 or .14 < p.z < ZC + .05 and por_brazo(p) < 0 or p.z > ZO + .10)
terminar(); ver_prueba()
