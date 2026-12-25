# Viste a Boudica: melena roja hasta la cintura, torques de oro, túnica de cuadros, coraza de cuero, manto y lanza con escudo celta.
from ropero import *
MEL = (.38, .085, .022); PIEL = (.26, .18, .11)
prenda('pantalon', 'pardo', .10, ZC + .05, .007); prenda('tunica', 'oliva', ZC, ZN - .01, .009, .70, (.076, .08), 6); faldon('falda', 'oliva', ZT, ZR - .08, .110, 18, .018, .014, (0, 24)); teñir(bpy.data.objects['falda'], 'ocre', lambda p: (p.z * 9) % 1 < .16 or (math.atan2(p.x, -p.y) * 5) % 1 < .14)
prenda('coraza', 'cuero_c', ZT - .05, ZN - .06, .022, -.04, (.098, .13), 10, None, 'laton'); sup = superficie('coraza')[0]; escarcelas('cuero_c', 'laton', (50, -50, 105, -105), 2, .16, .034, 22, .065); lazo_cinto('cuero_n', 'laton', 0, .044, .044)
for s in (1, -1): pesar(tubo('espiral', [ante(sup, s * .062 + .036 * (1 - t) * math.cos(t * 14), ZH - .150 + .036 * (1 - t) * math.sin(t * 14), .005) for t in [i / 40 for i in range(41)]], .005, 'laton', False), rigido)
pesar(tubo('torques', [V((.070 * math.sin(a), -.014 - .066 * math.cos(a), ZN - .022 - .016 * math.cos(a))) for a in [math.radians(14 + 332 * i / 48) for i in range(49)]], .011, 'oro', False, 10), en('neck_01'))
for s in (1, -1): esfera('torques_b', V((s * .017, -.080, ZN - .040)), .017, 'oro', en('neck_01'))
capote('verde', ('coraza',), .95, .05); medalla(ante(sup, .105, ZH - .030, .030), (.2, -1, .4), .036, 'oro', rigido, 'laca_r'); brazales('cuero_c', 'laton', .35); pulseras('oro'); botas('cuero_c', .24, 'laton'); polainas('cuero_c', PIEL, 200, .045)
melena(MEL, .48, 3000, .012, 56, .008, .16); cinta('diadema', 'oro', ZO + .070, .012, .018, None); trenza('pelo_r', V((CX * .95, CR.y - .055, ZO + .02)), V((.105, CR.y - .110, ZH - .14)), .012, (.01, -.02, 0), 'oro'); trenza('pelo_r', V((-CX * .95, CR.y - .055, ZO + .02)), V((-.105, CR.y - .110, ZH - .14)), .012, (-.01, -.02, 0), 'oro')
lanza('r', .95, .90, (.32, .042), 'hoja', 'madera', 'laton', (.40, .08, .02)); rodela(.34, 'laca_a', 'laton', 'laton', .05, lambda x, y: any(.13 < math.hypot(x - .52 * math.cos(b), y - .52 * math.sin(b)) < .25 for b in (1.57, 3.67, 5.76)), 'oro'); fin(.6, craneo_=.09, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
