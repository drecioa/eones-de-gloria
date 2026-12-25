# Viste al Inmortal persa: túnica bordada, corselete de escamas, tiara de tela que tapa la boca, lanza y escudo de mimbre.
from ropero import *
material('escama', 'metal', (.42, .25, .08), (.70, .48, .20), escamas=60); ACABADO['piel'] = dict(valor=.68, sat=1.15)
prenda('pantalon', 'ocre', .10, ZC + .05, .010); prenda('tunica', 'morado', ZC, ZN + .010, .010, 1.60, (.062, .045), 6, None, 'oro'); mangas('morado', -.08, .095, 'oro', .024, .90); faldon('falda', 'morado', ZT, ZR + .02, .090, 18, .018, .014, None, ('dorado', 14))
prenda('corselete', 'escama', ZT - .05, ZN - .035, .024, -.04, (.090, .10), 10, None, 'oro'); sup = superficie('corselete')[0]; escarcelas('escama', 'oro', (0, 60, -60, 120, -120, 180), 1, .16, .036, 26, .06); banda('faja', 'dorado', ZT + .035, ZT - .035, .044, .008); lazo_cinto('cuero_c', 'oro', 0, .056)
botas('ocre', .30, 'oro'); capote('dorado', ('corselete',), .92, .04)
concha('tiara', 'dorado', lambda g: ZO + (.052 if abs(g) < 46 else mezcla(.052, -.150, paso(46, 68, abs(g))) if abs(g) < 120 else -.150 - .06 * paso(120, 180, abs(g))), .018, .04); pesar(torno('punta', [(.070, -.030), (.062, .020), (.045, .050), (.020, .062), (0, .064)], 22, 'dorado', mira(V((0, CR.y + .010, CR.z + CZ + .006)), (0, -.35, 1))), cabeza); cinta('cinta_t', 'morado', ZO + .068, .022, .026, 'oro')
bm = trozo(lambda c: ZO - .20 < c.z < ZO - .02 and c.y < CR.y + .04, [lambda c: c.z - (ZO - .042), lambda c: ZO - .180 - c.z, lambda c: c.y - (CR.y + .030)], .014, 14); pesar(objeto('velo', bm, 'dorado'), cabeza)
lanza('r', .95, .95, (.26, .034), 'hoja', 'madera', 'oro'); e = eje_escudo(); tallo(agarre('r'), 'manzana', [(0, -1.02), (.026, -.99), (.030, -.965), (.018, -.94)], 'oro', 'r', 16)
adarga('cuero_b', 'cuero_c', .230, 1.0, lambda x, y: (x * 6) % 1 < .16 or (y * 9) % 1 < .10, 'cuero_c', False, .060); medalla(e @ V((0, 0, .062)), e.to_3x3() @ V((0, 0, 1)), .075, 'oro', BRAZO); fin(1.8, True)
