# Viste a Thor: jubón de cuero, pieles, capa roja, botas y el martillo Mjölnir. Todo es geometría propia.
from sastre import *
ROJO = (.30, .075, .022)
material('cuero_t', 'cuero', (.045, .020, .011), (.16, .075, .036))
material('pardo', 'tela', (.045, .028, .020), (.10, .065, .045))
material('rojo', 'tela', (.16, .008, .010), (.33, .022, .020))
ACABADO['piel'] = dict(valor=.88); ACABADO['pelo'] = (.80, .25, .085)

prenda('pantalon', 'pardo', .10, ZC + .10, .006)
prenda('jubon', 'cuero_t', ZC - .02, ZN, .012, .12, (.10, .13), ribete='bronce')
faldon('falda', 'pardo', ZT - .02, ZR + .10, .10, 16, .016, .016)
for g in (-52, -26, 0, 26, 52, 80, -80, 125, -125, 180): colgante(f'tira{g}', 'cuero_t', g, 11, ZT - .02, ZR + .17 + .03 * (abs(g) % 52 == 26), 1, .034, 'bronce', .07)
banda('cinto', 'cuero_t', ZT + .02, ZT - .055, .030, ribete='bronce')
pesar(torno('hebilla', [(0, .022), (.020, .020), (.026, .012), (.040, .016), (.052, .010), (.055, 0)], 20, 'bronce', Matrix.Translation(cen(0, talle(0, ZT - .02) + .034, ZT - .018)) @ V((0, -1, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), tronco)
for a, b in ((-1, 1), (1, -1)):  # correas cruzadas en el pecho
    l = []
    for i in range(20):
        t = i / 19; x = mezcla(a * .14, b * .13, t); z = mezcla(ZH - .02, ZT + .04, t); k = arbT.ray_cast(V((x, -.6, z)), V((0, 1, 0)))
        l.append((k[0] or V((x, -.12, z))) + V((0, -.018, 0)))
    pesar(tubo(f'correa{a}', l, .012, 'cuero', False), rigido)
for l in 'lr':
    aro('brazal', l, 'lowerarm', 'hand', .18, .93, .010, 'cuero_t', 'bronce')
    aro('pulsera', l, 'upperarm', 'lowerarm', .52, .66, .008, 'bronce')
    escarpe(l, 'cuero_t', .0); aro('bota', l, 'calf', 'foot', .22, 1.02, .016, 'cuero_t')
    k, t = H['calf_' + l], H['foot_' + l]
    r = []
    for i in range(130):
        a = random.uniform(0, 2 * math.pi); q = k.lerp(t, random.uniform(.17, .30)); d = V((math.cos(a), math.sin(a), 0)); h = arbol.ray_cast(q, d)
        r.append((q + d * ((h[3] if h[0] else .06) + .010), d * .6 + V((0, 0, -1)), .055))
    pesar(mechones('bota' + l, r, (.20, .135, .085), .006, 0, .5), lambda p, l=l: {'calf_' + l: 1})

capa([arbol], lambda a: talle(a, ZC) + .03, ZH - 1.53, 1.02, .015, 'rojo')
g, w = collar('manto', 'cuero_t', .085, .225, .022, .01, sobre=superficie('jubon'))
r = []
for i in range(2100):
    u, v = random.random(), random.random() ** .8; p = g(u, v); c = V((p.x, p.y + .018, 0)).normalized()
    r.append((p, c * .8 + V((random.uniform(-.3, .3), 0, -1.3 if v > .3 else -.4)), random.uniform(.05, .085)))
pesar(mechones('manto', r, (.20, .135, .085), .0062, .012, .5), w)
for s in (1, -1):
    k = arbol.ray_cast(V((s * .10, -.6, ZH - .055)), V((0, 1, 0)))
    pesar(torno('broche', [(0, .040), (.012, .040), (.018, .034), (.030, .036), (.038, .026), (.040, 0)], 20, 'bronce', Matrix.Translation((k[0] or V((s * .1, -.13, ZH - .055))) + V((0, -.012, 0))) @ V((0, -1, .3)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), rigido)

cinta('diadema', 'cuero_t', ZO + .058, .026, .016, 'bronce')
barba(ROJO, lambda p: .045 + .75 * max(0, ZO - .085 - p.z) + .05 * math.exp(-(p.x / .03) ** 2) * (p.z < ZO - .09), 4, .007)

q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'mango', [(0, -.14), (.016, -.135), (.017, 0), (.016, .30), (0, .30)], 'cuero', 'r')
for z in (-.13, .10, .26): tallo(q, 'anillo', [(.015, z - .012), (.021, z - .008), (.021, z + .008), (.015, z + .012)], 'bronce', 'r')
bloque('martillo', 'acero', q @ Matrix.Translation((0, 0, .36)), (.27, .135, .135), mano, .018)
for x in (-.10, .10): bloque('fleje', 'bronce', q @ Matrix.Translation((x, 0, .36)), (.022, .143, .143), mano, .006)

quitar(cuerpo, lambda p: p.z < ZH - .10 and por_brazo(p) < .02 and abs(p.x) < H['upperarm_l'].x or p.z < ZC - .1 and abs(p.x) < .35)
terminar(); ver_prueba()
