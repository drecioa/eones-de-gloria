# Viste al Barón Rojo: abrigo de cuero con cuello de piel, gorro y gafas de vuelo, bufanda roja, medalla azul y pistola.
from ropero import *
PIEL = (.30, .20, .12); pantalon('verde_o', None, -.02); prenda('abrigo', 'cuero_c', ZC - .01, ZN + .012, .022, 1.92, (.068, .05), 8); sup = superficie('abrigo')[0]; f = faldon('abrigo_f', 'cuero_c', ZT + .02, ZR + .04, .085, 8, .010, .024, (0, 8)); botones(sup, (-.055, .055), None, ZN - .10, 5, 'laton'); lazo_cinto('cuero_n', 'laton', 0, .042, .030); correa('cuero_n', sup, .12, ZH, -.13, ZT + .03, .036)
for l in 'lr': aro('vuelta', l, 'lowerarm', 'hand', .66, .96, .026, 'cuero_n'); aro('guante', l, 'lowerarm', 'hand', .94, 1.08, .014, 'cuero_n')
botas('cuero_n', -.02, None, .020); medalla(ante(sup, 0, ZH - .055, .030), (0, -1, 0), .026, 'laca_a', rigido, 'oro'); manto_piel(PIEL, .150, .042, 1700, [sup], 'cuero_c', .026)
pesar(tubo('bufanda', [V((.082 * math.sin(a), -.014 - .080 * math.cos(a), ZN + .012 + .010 * math.sin(3 * a))) for a in [2 * math.pi * i / 32 for i in range(32)]], .026, 'rojo', True, 10), en('neck_01', 'spine_03')); g = superficie('manto', 'abrigo')
for s, L in ((1, .30), (-.4, .22)): o = rejilla('bufanda_c', lambda u, v: ante(sup, .030 * s + (u - .5) * .062, ZN - .01 - L * v, .050 - .022 * v), 4, 12, 'rojo'); grosor(o, .005); pesar(o, rigido)
capote('rojo', ('abrigo',), .55, .06); concha('gorro', 'cuero_c', lambda g: ZO + (.052 if abs(g) < 50 else mezcla(.052, -.095, paso(50, 70, abs(g))) if abs(g) < 110 else -.095), .014)
for s in (1, -1): q = mira(V((s * .034, CR.y - CY - .006, ZO + .088)), (s * .25, -1, .30)); pesar(torno('gafa', [(.034, -.012), (.036, .008), (.030, .014), (.026, .008)], 22, 'laton', q), cabeza); pesar(torno('cristal', [(0, .010), (.027, .006)], 20, 'aguamar', q), cabeza)
cinta('gafas_c', 'cuero_n', ZO + .078, .020, .018); pistola('r', .22, .011, 1.0, .2, 'hierro', 'madera', 'hierro'); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
