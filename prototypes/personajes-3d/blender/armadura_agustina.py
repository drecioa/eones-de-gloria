# Viste a Agustina de Aragón: camisa blanca, corpiño negro, falda, mantón y faja rojos, moño oscuro y sable.
from ropero import *
prenda('camisa', 'blanco', ZC, ZN - .02, .012, 1.55, (.090, .10), 8); mangas('blanco', -.55, .045, None, .030, .62); faldon('saya', 'lino', ZT + .01, ZR - .30, .160, 20, .018, .014); colgante('delantal', 'negro', 0, 26, ZT - .02, ZR - .16, 1, .036, 'laca_r', .150); prenda('corpino', 'negro', ZT - .03, ZH - .05, .020, -.1, (.10, .14), 9, None, 'laca_r'); sup = superficie('corpino', 'camisa')
for i in range(6): z = mezcla(ZT + .02, ZH - .16, i / 5); pesar(tubo('cordon', [ante(sup[0], x, z + .010 * math.cos(x * 40), .005) for x in [mezcla(-.045, .045, k / 8) for k in range(9)]], .004, 'laca_r', False), rigido)
banda('faja', 'rojo', ZT + .040, ZT - .045, .034, .008); colgante('faja_c', 'rojo', 62, 9, ZT - .04, ZR - .02, 1, .060, None, .130); chal('rojo', (.42, .03, .025), .170, .044); capote('rojo', ('corpino', 'camisa'), .62, .05); botas('cuero_n', .30)
g = superficie('chal')[0]; medalla(ante(g, 0, ZH - .04, .004), (0, -1, .2), .022, 'oro', rigido); recogido(tinte_pelo((.045, .028, .02))); pendientes('oro', 'laca_r')
pelaje('clavel', [(V((CX + .010, CR.y - .02, ZO + .060)), V((random.uniform(.2, 1), random.uniform(-1, 1), random.uniform(-1, 1)))) for _ in range(90)], (.60, .02, .03), .030, cabeza, .014, 0)
espada('r', .80, .024, -.06, None, 'cuero_n', None, cazoleta='laton'); fin(.4, tapa=lambda p: .12 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
