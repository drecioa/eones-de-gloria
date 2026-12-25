# Viste a Amaterasu: quimono de corte blanco y rojo, estola de luz, corona solar de rayos, pelo negro largo y espejo sagrado.
from ropero import *
ACABADO['piel'] = dict(valor=1.02)
faldon('hakama', 'rojo', ZT + .01, .055, .165, 26, .016, .014); prenda('juban', 'rojo', ZC, ZN + .012, .008, 1.70, (.056, .035), 6); prenda('quimono', 'blanco', ZC, ZN - .01, .020, 1.10, (.070, .075), 9, None, 'oro'); sup = superficie('quimono')[0]; faldon('faldon', 'blanco', ZT + .02, ZR - .02, .135, 18, .014, .022, (0, 34)); solapas('rojo', sup, ZT + .04, .014); solapas('oro', sup, ZT + .04, .005, .092)
mangas('blanco', -.10, .150, 'oro', .030, .92); mangas('rojo', -.04, .125, None, .024, .97); banda('obi', 'dorado', ZT + .095, ZT - .040, .028, .010, 'oro'); banda('obijime', 'rojo', ZT + .035, ZT + .018, .044, .003)
for x in (-1, 1): pesar(rejilla('lazo', lambda u, v: cen(math.radians(x * (5 + 6 * v)), talle(0, ZT) + .056 + .020 * v, ZT + .02 - .34 * v) + V(((u - .5) * .045, 0, 0)), 3, 10, 'rojo'), tronco)
capote('dorado', ('quimono',), .92, .05); melena((.022, .017, .018), .52, 2800, .008, 50, .008, .05)
cinta('diadema', 'oro', ZO + .070, .014, .016)
for i in range(13):  # rayos del sol tras la cabeza
    a = math.radians(-96 + 16 * i); L = .20 if i % 2 == 0 else .13; b = V((math.sin(a) * .115, CR.y + .035, CR.z + .010 + math.cos(a) * .115)); d = V((math.sin(a), .06, math.cos(a)))
    pesar(tubo('rayo', [b + d * L * t for t in (0, .5, 1)], .008, 'oro', False, 6, [.011, .007, .001]), cabeza)
pesar(tubo('halo', [V((math.sin(a) * .115, CR.y + .035, CR.z + .010 + math.cos(a) * .115)) for a in [2 * math.pi * i / 40 for i in range(40)]], .008, 'oro'), cabeza); medalla(V((0, CR.y - CY - .022, ZO + .088)), (0, -1, .1), .026, 'oro', cabeza, 'laca_r')
q = agarre('r'); m = en('hand_r'); c = q @ V((0, 0, .17)); d = q.to_3x3() @ V((0, 1, 0)); tallo(q, 'mango_e', [(0, -.07), (.012, -.065), (.010, .05), (0, .06)], 'laca_r', 'r')
pesar(torno('espejo', [(0, .010), (.098, .008), (.104, .012), (.118, .010), (.122, 0), (.118, -.010), (0, -.012)], 36, 'oro', mira(c, d)), m); pesar(torno('luna', [(0, .013), (.090, .012), (.094, .009)], 36, 'luz', mira(c, d)), m)
fin(1.6, craneo_=.09, tapa=lambda p: .10 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
