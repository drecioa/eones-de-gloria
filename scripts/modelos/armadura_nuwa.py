# Viste a Nüwa: túnica esmeralda, falda de escamas que recuerda su cuerpo de serpiente, cintas al aire y tocado de jade.
from ropero import *
material('escama', 'laca', (.008, .13, .085), (.03, .36, .24), escamas=44); ACABADO['piel'] = dict(valor=1.06)
faldon('cola', 'escama', ZT + .01, .040, .180, 12, .010, .014); faldon('sobre', 'esmeralda', ZT + .02, ZR - .10, .140, 18, .018, .024, (0, 52)); prenda('tunica', 'esmeralda', ZC, ZN - .01, .012, 1.4, (.085, .10), 8, None, 'oro'); sup = superficie('tunica')[0]; solapas('blanco', sup, ZT + .10); mangas('esmeralda', -.20, .160, 'oro', .022, .92); mangas('blanco', .10, .110, None, .014, .97)
banda('faja', 'dorado', ZT + .055, ZT - .035, .028, .008, 'aguamar'); colgante('banda_f', 'esmeralda', 0, 7, ZT - .03, ZR - .20, 1, .046, 'oro', .140); medalla(cen(0, talle(0, ZT) + .044, ZT + .01), (0, -1, 0), .034, 'oro', tronco, 'aguamar'); capote('turquesa', ('tunica',), 1.06, .05)
for s in (1, -1):  # cintas que suben por detrás de la cabeza
    R = lambda u, v: V((s * (.20 + .16 * math.sin(v * 3.1) + (u - .5) * .02), .15 + .10 * math.sin(v * 4), ZH - .12 + .55 * v)) + V((0, 0, (u - .5) * .055 * (1 - .6 * v))); o = rejilla('cinta_a', R, 3, 26, 'aguamar'); grosor(o, .003); pesar(o, en('spine_03'))
melena((.020, .016, .018), .52, 2700, .008, 50, .008, .10); moño('pelo_n', .04, .02, .050, None); aureola('oro', 6, .040, .016, .066, .018, 'aguamar')
for s in (1, -1):
    for i in range(3): b = V((s * (.030 + .020 * i), CR.y + .010, CR.z + CZ + .030 - .012 * i)); pesar(tubo('horquilla', [b, b + V((s * (.05 + .03 * i), -.01, .06 - .012 * i)), b + V((s * (.10 + .04 * i), -.015, .07 - .030 * i))], .005, 'oro', False, 6), cabeza); esfera('jade', b + V((s * (.10 + .04 * i), -.015, .07 - .030 * i)), .013, 'aguamar', cabeza)
pendientes('oro', 'aguamar', .05); q = palma('l', .07); esfera('piedra', q, .042, 'luz', en('hand_l')); fin(1.35, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
