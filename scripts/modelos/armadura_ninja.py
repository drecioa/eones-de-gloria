# Viste al Ninja: capucha y máscara negras, malla, bufanda roja al viento, espada recta a la espalda y kunai.
from ropero import *
prenda('traje', 'negro', .08, ZN + .02, .010, 1.96, (.052, .02), 6); faldon('faldon', 'negro', ZT, ZR + .15, .060, 12, .012, .014, (0, 20)); prenda('chaleco', 'marino', ZT - .04, ZN - .02, .020, -.02, (.085, .095), 9, None, 'cuero_n'); sup = superficie('chaleco')[0]; f = lamelar('peto', 'cuero_n', ZT + .06, ZH - .16, 4, .026, .006)
banda('obi', 'granate', ZT + .040, ZT - .030, .034, .008); correa('cuero_n', sup, -.13, ZH - .01, .13, ZT + .04, .040, .020)
for i in range(4): p = ante(sup, mezcla(-.09, .07, i / 3), mezcla(ZH - .06, ZT + .11, i / 3), .042); pesar(rejilla('kunai_p', lambda u, v: p + V(((u - .5) * .020 * (1 - v), -.004, .02 - .070 * v)), 2, 3, 'hierro'), rigido)
for l in 'lr': aro('guante', l, 'lowerarm', 'hand', .12, 1.0, .012, 'cuero_n', 'hierro'); aro('espinillera', l, 'calf', 'foot', .08, .95, .013, 'cuero_n', 'hierro'); escarpe(l, 'negro', 0); hombrera('hombro', 'cuero_n', l, .95, .12, 2, .026, 'hierro')
concha('capucha', 'negro', lambda g: ZO + (.030 if abs(g) < 48 else mezcla(.030, -.150, paso(48, 66, abs(g)))), .012)
bm = trozo(lambda c: ZO - .17 < c.z < ZO and c.y < CR.y + .03, [lambda c: c.z - (ZO - .022), lambda c: ZO - .150 - c.z, lambda c: c.y - (CR.y + .020)], .010, 14); pesar(objeto('mascara', bm, 'negro'), cabeza)
pesar(tubo('placa_f', [V(((CX + .018) * math.sin(a), CR.y - (CY + .018) * math.cos(a), ZO + .058)) for a in [math.radians(-50 + 100 * i / 14) for i in range(15)]], .013, 'hierro', False, 8), cabeza)
collar('bufanda', 'rojo', .060, .110, .024, -.03, sobre=[sup], ancho=.05); capote('rojo', ('chaleco',), .36, .04)
a_, b_ = V((-.15, .135, ZH + .12)), V((.16, .150, ZT + .02)); d = (b_ - a_).normalized(); pesar(tubo('vaina', [a_.lerp(b_, i / 8) for i in range(9)], .018, 'laca_n', False, 8), en('spine_03')); pesar(tubo('mango_e', [a_ - d * .02, a_ - d * .20], .015, 'granate', False, 8), en('spine_03')); bloque('tsuba', 'hierro', mira(a_ - d * .012, d), (.060, .060, .010), en('spine_03'), .003)
q = empuñar('r', 'granate', None, -.055, .045, .012); pesar(torno('aro_k', [(.012, -.004), (.020, -.004), (.020, .004), (.012, .004)], 16, 'hierro', q @ Matrix.Translation((0, 0, -.075)) @ Matrix.Rotation(math.pi / 2, 4, 'X')), en('hand_r')); filo(q, 'kunai', 'hierro', 'r', .045, .26, .026, 0, .009, lambda v: .4 + 2.4 * v if v < .25 else ((1 - v) / .75) ** .9)
fin(1.9, True, tapa=lambda p: p.z > ZO + .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
