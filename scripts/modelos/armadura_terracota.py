# Viste al Guerrero de terracota: todo él de barro cocido con restos de pigmento, coraza de placas, moño ladeado y alabarda ge.
from ropero import *
material('barro', 'tela', (.20, .115, .070), (.40, .26, .175)); material('barro_o', 'tela', (.13, .070, .044), (.27, .165, .110)); material('placas', 'laca', (.12, .062, .040), (.34, .205, .135), filas=True); material('pigmento', 'tela', (.15, .035, .025), (.33, .10, .070))
ACABADO['piel'] = dict(valor=.62, sat=.95)
prenda('pantalon', 'barro_o', .10, ZC + .05, .012); prenda('tunica', 'barro', ZC, ZN + .015, .014, 1.90, (.058, .040), 7); faldon('falda', 'barro', ZT, ZR + .04, .095, 14, .020, .016, None, ('pigmento', 14)); f = lamelar('coraza', 'placas', ZT - .10, ZH - .10, 7, .026, .009); prenda('pechera', 'placas', ZH - .16, ZN - .010, .024, -.02, (.082, .10), 10, None, 'barro_o'); sup = superficie('pechera')[0]
pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .008, 'barro_o'), tronco)
for g in (-24, -8, 8, 24):
    for i in range(6): z = mezcla(ZT - .06, ZH - .20, i / 5); medalla(cen(math.radians(g), talle(math.radians(g), z) + .054, z), (math.sin(math.radians(g)), -1, 0), .008, 'pigmento', tronco)
for l in 'lr': hombrera('hombrera', 'placas', l, 1.15, .24, 5, .042, 'barro_o'); aro('vuelta', l, 'lowerarm', 'hand', .55, .98, .020, 'barro', 'barro_o', .010); aro('polaina', l, 'calf', 'foot', .10, .92, .018, 'barro_o', 'barro'); escarpe(l, 'barro_o', 0)
collar('panuelo', 'pigmento', .060, .105, .028, -.02, sobre=[sup]); banda('cinto_a', 'barro_o', ZT + .015, ZT - .020, .046, .004)
concha('pelo', 'barro_o', lambda g: ZO + (.066 if abs(g) < 52 else mezcla(.066, -.060, paso(52, 74, abs(g)))), .010); c = V((.032, CR.y + .025, CR.z + CZ + .030)); esfera('moño', c, .040, 'barro_o', cabeza, (1, 1, .9)); pesar(torno('lazo_m', [(.030, -.010), (.034, 0), (.030, .010)], 16, 'pigmento', Matrix.Translation(c - V((0, 0, .026)))), cabeza)
pesar(tubo('bigote', [V((.034 * t, CR.y - CY - .006 + .016 * abs(t), ZO - .078 - .012 * abs(t) ** 1.5)) for t in [i / 8 - 1 for i in range(17)]], .005, 'barro_o', False, 6, [.002 + .0045 * (1 - abs(i / 8 - 1)) for i in range(17)]), cabeza)
q = lanza('r', .98, .95, (.24, .028), 'bronce_o', 'barro_o', 'bronce_o'); o = rejilla('ge', lambda u, v: q @ V((mezcla(.012, .24, v), 0, .92 + (u - .5) * .060 * (1 - v ** 3) - .030 * v ** 2)), 6, 12, 'bronce_o'); grosor(o, .008); pesar(o, en('hand_r'))
fin(1.9, True, craneo_=.09, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
