# Viste a Rasputín: hábito negro, faja morada, cruz de oro, melena y barba largas y oscuras.
from ropero import *
ACABADO['pelo'] = (.24, .18, .15); ACABADO['ojos'] = (.7, 1.3, 2.4); ACABADO['cejas'] = (.4, .35, .3); BARBA = (.050, .033, .024); ACABADO['piel'] = dict(valor=1.0, sat=.75)
largueza('negro', None, .045, .13, 1.75); sup = superficie('tunica')[0]; mangas('negro', -.05, .110, 'laton', .022, .90); banda('faja', 'morado', ZT + .045, ZT - .040, .030, .010); colgante('faja_c', 'morado', 36, 8, ZT - .04, ZR - .08, 1, .046, 'laton', .120); capote('negro', ('tunica',), 1.02, .05); dobladillo('morado', .09); collar('cuello_r', 'negro', .064, .110, .026, .0, 'laton', sobre=[sup, *superficie('capa')])
for s in (1, -1): pesar(tubo('cadena', [ante(sup, s * .095 * (1 - t), mezcla(ZH - .01, ZH - .24, t), .030) for t in [i / 12 for i in range(13)]], .005, 'laton', False), rigido)
cruz_en(ante(sup, 0, ZH - .29, .034), .050, 'oro', rigido, .009); zapatos('cuero_n'); barba(BARBA, lambda p: .070 + 1.6 * max(0, ZO - .080 - p.z) + .17 * math.exp(-(p.x / .042) ** 2) * (p.z < ZO - .09), 5, .008); bigotes(BARBA, .060, 80, -1.0); fin(1.7, True)
