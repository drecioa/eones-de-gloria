# Viste al Jinete mongol: abrigo azul cruzado, coraza de cuero, gorro puntiagudo de piel, botas y arco corto.
from ropero import *
PIEL = (.42, .30, .18); material('lamas', 'cuero', (.085, .035, .018), (.24, .11, .050), filas=True)
prenda('mono', 'celeste', .10, ZN + .012, .012, 1.95, (.064, .045), 7); faldon('abrigo', 'celeste', ZT, ZR - .06, .11, 14, .018, .016); sup0 = superficie('mono')[0]; solapas('ocre', sup0, ZT + .02, .011)
f = lamelar('coraza', 'lamas', ZT - .02, ZH - .17, 5, .024, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'cobre'), tronco); escarcelas('lamas', 'cobre', (40, -40, 100, -100), 4, .14, .036, 24); banda('faja', 'naranja', ZT + .035, ZT - .045, .040, .010); lazo_cinto('cuero_n', 'cobre', 0, .054)
for l in 'lr': hombrera('hombrera', 'lamas', l, 1.1, .20, 3, .044, 'cobre')
brazales('cuero_c', 'cobre'); botas('cuero_n', .12, 'ocre'); capote('ocre', ('mono',), .90, .04); manto_piel(PIEL, .165, .050, 1300, [sup0], 'cuero_c', .030)
concha('gorro', 'rojo', lambda g: ZO + mezcla(.055, -.085, paso(70, 105, abs(g))), .024); pesar(torno('pico', [(.074, -.030), (.050, .030), (.020, .090), (.010, .120), (0, .125)], 20, 'rojo', Matrix.Translation(V((0, CR.y, CR.z + CZ + .012)))), cabeza); esfera('remate', V((0, CR.y, CR.z + CZ + .145)), .016, 'cobre', cabeza)
r = []
for i in range(1300): a = random.uniform(0, 2 * math.pi); h = random.uniform(-.5, .5); n = V((math.sin(a), -math.cos(a), 0)); r.append((V((n.x * (CX + .022), CR.y + n.y * (CY + .022), ZO + .072 + .040 * h)), n + V((random.uniform(-.4, .4), random.uniform(-.4, .4), h * 1.3))))
pelaje('vuelta', r, PIEL, .045, cabeza); trenzas('pelo_n', .10, .012, 'cobre'); bigotes((.016, .012, .010), .034, 30)
arco('l', .54, 'cuero_c', .17, .22, 'naranja', 'cobre'); carcaj('cuero_c', 'cobre', (.50, .14, .05))
fin(1.9, True, craneo_=.085)
