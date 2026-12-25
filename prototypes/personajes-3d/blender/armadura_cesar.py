# Viste a Julio César: coraza musculada, túnica roja, pteruges, paludamento, laurel de oro y gladio. Todo es geometría propia.
from sastre import *
material('bronce_c', 'metal', (.36, .17, .06), (.62, .35, .13)); material('oro', 'metal', (.58, .33, .09), (.86, .58, .20)); material('rojo', 'tela', (.20, .010, .012), (.40, .026, .024)); material('tiras', 'cuero', (.30, .24, .17), (.60, .51, .39))
material('hoja_g', 'metal', (.45, .46, .48), (.74, .75, .77))
ACABADO['piel'] = dict(valor=.88); ACABADO['pelo'] = (.30, .20, .13)

prenda('tunica', 'rojo', ZC, ZN - .02, .008, .62, (.090, .10), 6)
faldon('falda', 'rojo', ZT, ZR + .10, .075, 18, .014, .012)
prenda('coraza', 'bronce_c', ZT - .055, ZN - .035, .022, -.06, (.105, .13), 3, lambda c, n: .004 * math.exp(-((c.x) / .02) ** 2) * -1 if c.y < 0 else 0, 'oro')
for i, g in enumerate(range(-168, 192, 24)): colgante(f'ptergo{g}', 'tiras', g, 10.5, ZT - .045, ZR + .20, 1, .036, 'oro', .060)
for i, g in enumerate(range(-160, 200, 40)): colgante(f'lengua{g}', 'bronce_c', g, 17, ZT - .035, ZT - .115, 1, .044, 'oro', .018)
banda('cingulo', 'rojo', ZT + .055, ZT + .015, .030, .008)
for s in (1, -1): esfera('nudo', cen(s * .10, talle(0, ZT + .03) + .040, ZT + .033), .020, 'rojo', tronco, (1.5, .7, .8))
# laurel en relieve sobre el pecho
arbP = superficie('coraza')[0]
def ante(x, z, sep): k = arbP.ray_cast(V((x, -.7, z)), V((0, 1, 0))); return V((x, (k[0].y if k[0] else -.13) - sep, z))
for s in (1, -1):
    for i in range(7):
        a = math.radians(-70 + 24 * i); c = (s * .060 * math.cos(a), ZH - .195 + .058 * math.sin(a)); dx, dz = -s * math.sin(a) + s * .45 * math.cos(a), math.cos(a) + .45 * math.sin(a)
        for w in (0, 1): pesar(tubo('hojita', [ante(c[0] + (dx if not w else dx - s * .9 * math.cos(a)) * t, c[1] + (dz if not w else dz - .9 * math.sin(a)) * t, .004) for t in (0, .014, .030)], .005, 'oro', False, 5, [.003, .007, .001]), rigido)
for l in 'lr':
    hombrera('pteruge', 'tiras', l, 1.2, .17, 2, .030, 'oro'); aro('brazal', l, 'lowerarm', 'hand', .28, .95, .010, 'bronce_c', 'oro')
    aro('greba', l, 'calf', 'foot', .08, .90, .012, 'bronce_c', 'oro'); sandalia(l)
    cupula('rodillera_' + l, H['calf_' + l] + V((0, -.018, 0)), V((0, -1, 0)), (.058, .066, .050), 1.4, 'bronce_c', lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5})
capa([arbol, *superficie('coraza')], lambda a: talle(a, ZC) + .05, ZH - 1.53, 1.03, .015, 'rojo')
def embozo(u, v):  # el manto cruza de hombro a hombro por delante
    a = math.radians(mezcla(-118, 118, u)); r = mezcla(.098, .185, v); x = r * 1.18 * math.sin(a); y = -.012 - r * .95 * math.cos(a); k = caer(x, y, .034, [arbol, arbP])
    return V((x, y - .012 * v - .008 * math.sin(v * 16), min(ZN - .005 - .035 * math.cos(a), max(ZH - .115 - .03 * math.cos(a), k)) - .020 * v + .004 * math.sin(v * 16)))
P = [[embozo(i / 48, j / 12) for j in range(13)] for i in range(49)]
for _ in range(9): P = [[(P[max(0, i - 1)][j] + P[min(48, i + 1)][j] + P[i][j] * 2 + P[i][max(0, j - 1)] + P[i][min(12, j + 1)]) / 6 for j in range(13)] for i in range(49)]
o = rejilla('embozo', lambda u, v: P[round(u * 48)][round(v * 12)], 48, 12, 'rojo'); grosor(o, .005); pesar(o, rigido)
pesar(torno('fibula', [(0, .020), (.020, .018), (.028, .010), (.036, .014), (.044, .006), (.046, 0)], 22, 'oro', Matrix.Translation(P[36][8] + V((0, -.012, .004))) @ V((.35, -1, .35)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), rigido)

for s in (1, -1):  # corona de laurel
    for i in range(14):
        a = math.radians(s * (6 + 11 * i)); b = V(((CX + .012) * math.sin(a), CR.y - (CY + .012) * math.cos(a), ZO + .072)); tg = V((-s * math.cos(a) * .9, -s * math.sin(a) * .9, 0))
        for k in (1, -1):
            d = (tg + V((math.sin(a) * .16, -math.cos(a) * .16, .55 * k + .22))).normalized(); lat = d.cross(V((math.sin(a), -math.cos(a), 0))).normalized()
            pesar(rejilla('hoja', lambda u, v, b=b, d=d, lat=lat: b + d * .046 * v + lat * (u * 2 - 1) * (.012 * math.sin(math.pi * min(1, v + .04)) + .0005), 2, 4, 'oro'), cabeza)
cinta('corona', 'oro', ZO + .072, .007, .012)

q = agarre('r')
tallo(q, 'puno', [(0, -.075), (.018, -.070), (.014, -.045), (.018, -.02), (.014, .005), (.018, .03), (.015, .055), (0, .056)], 'madera', 'r'); tallo(q, 'pomo', [(0, -.135), (.020, -.128), (.029, -.105), (.020, -.080), (0, -.075)], 'oro', 'r')
bloque('guarda', 'oro', q @ Matrix.Translation((0, 0, .068)), (.105, .045, .026), lambda p: {'hand_r': 1}, .008)
filo(q, 'gladio', 'hoja_g', 'r', .078, .66, .031, grueso=.008, forma=lambda v: (1 - .16 * math.sin(math.pi * min(1, v / .8))) if v < .8 else ((1 - v) / .2) ** .8)

quitar(cuerpo, lambda p: ZR + .14 < p.z < ZH - .10 and abs(p.x) < H['upperarm_l'].x and por_brazo(p) < .1)
terminar(); ver_prueba()
