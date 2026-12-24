# Viste a la Valquiria: alas blancas con huesos propios, yelmo alado, coraza de plata, pieles, falda azul, trenzas y lanza. Todo es geometría propia.
from sastre import *
material('plata', 'metal', (.36, .38, .43), (.66, .69, .75)); material('oro', 'metal', (.58, .33, .09), (.86, .58, .20)); material('azul', 'tela', (.014, .026, .14), (.030, .070, .30)); material('pluma', 'tela', (.52, .53, .57), (.86, .87, .90), limpio=True)
material('trenza', 'pelo', (.36, .22, .08), (.72, .50, .22)); material('cuero_v', 'cuero', (.045, .030, .030), (.13, .085, .070)); material('gema', 'laca', (.01, .05, .35), (.03, .14, .75))
ACABADO['pelo'] = (2.9, 2.15, 1.15); ACABADO['cejas'] = (1.2, .85, .5)
PIEL = (.70, .68, .66)

prenda('cota', 'malla', ZC, ZN - .01, .007, 1.0, (.075, .07), 4)
faldon('falda', 'azul', ZT, ZR - .16, .13, 18, .018, .014); prenda('calzas', 'cuero_v', .10, ZC + .02, .005)
prenda('coraza', 'plata', ZT - .02, ZN - .05, .020, -.06, (.10, .13), 14, None, 'oro')
for i in range(2): banda(f'launa{i}', 'plata', ZT + .010 - .040 * i, ZT - .040 - .040 * i, .026 + .010 * i, .006, 'oro' if i else None)
for g in (48, -48, 110, -110, 180): colgante(f'escarcela{g}', 'plata', g, 24, ZT - .075, ZR + .17, 3, .046, 'oro', .070, .012)
colgante('panel', 'cuero_v', 0, 13, ZT - .06, ZR + .02, 1, .072, 'oro', .090)
banda('cinto', 'cuero_v', ZT + .020, ZT - .016, .038, .004, 'oro')
pesar(torno('hebilla', [(0, .020), (.018, .018), (.026, .010), (.036, .014), (.046, .006), (.048, 0)], 22, 'oro', Matrix.Translation(cen(0, talle(0, ZT) + .044, ZT)) @ V((0, -1, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), tronco)
for l in 'lr':
    s = 1 if l == 'l' else -1
    hombrera('hombrera', 'plata', l, 1.25, .17, 3, .032, 'oro', .013); aro('brazal', l, 'lowerarm', 'hand', .16, .94, .012, 'plata', 'oro', .004); aro('greba', l, 'calf', 'foot', .06, .96, .013, 'plata', 'oro'); escarpe(l, 'plata')
    cupula('rodillera_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.056, .066, .052), 1.45, 'plata', lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5})
g, w = collar('estola', 'cuero_v', .080, .170, .030, .0, sobre=superficie('coraza')); r = []
for i in range(1500):
    u, v = random.random(), random.random() ** .8; p = g(u, v); c = V((p.x, p.y + .018, 0)).normalized(); r.append((p, c * .8 + V((random.uniform(-.3, .3), 0, -1.2 if v > .3 else -.4)), random.uniform(.038, .060)))
pesar(mechones('estola', r, PIEL, .0058, .010, .25), w)
for s in (1, -1): esfera('broche', g(.5 - .5 + s * .075 if s > 0 else .925, .55) + V((0, -.030, 0)), .026, 'oro', rigido, (1, .5, 1))

# --- yelmo con visera de pico, nasal y dos alas
concha('yelmo', 'plata', lambda a: ZO + (.052 - .020 * paso(20, 0, abs(a)) if abs(a) < 62 else mezcla(.052, -.050, paso(62, 80, abs(a)))), .022)
cinta('aro_y', 'oro', ZO + .070, .018, .028); esfera('gema_y', V((0, CR.y - CY - .030, ZO + .072)), .016, 'gema', cabeza, (1, .5, 1.4))
pesar(tubo('cresta', [V((0, CR.y - (CY + .026) * math.cos(a), max(ZO + .07, CR.z + (CZ + .026) * math.sin(a)))) for a in [math.pi * i / 20 for i in range(1, 18)]], .007, 'oro', False), cabeza)
def pluma(nombre, b, d, L, ancho, n, peso, mat='pluma', curva=.06):
    """Una pluma: lámina con el raquis en relieve, que se curva hacia n."""
    d = d.normalized(); lat = d.cross(n).normalized(); c = lat.cross(d)
    pesar(rejilla(nombre, lambda u, v: b + d * L * v + c * (curva * L * v * v + .10 * ancho * (1 - abs(u * 2 - 1))) + lat * (u * 2 - 1) * ancho * (.35 + .65 * min(1, v * 3)) * (1 if v < .75 else math.sqrt(max(.001, 1 - ((v - .75) / .25) ** 2))), 2, 6, mat), peso)
for s in (1, -1):
    for i in range(8):
        t = i / 7; pluma('ala_y', V((s * (CX + .026), CR.y - .045 + .062 * t, ZO + .070)), V((s * (.30 + .10 * t), .20 + .75 * t, 1.1 - .55 * t)), mezcla(.235, .110, t), .017, V((s, 0, 0)), cabeza, curva=.10)
        if i % 2: pluma('ala_y2', V((s * (CX + .032), CR.y - .045 + .062 * t, ZO + .068)), V((s * .3, .20 + .75 * t, 1.1 - .55 * t)), mezcla(.12, .06, t), .016, V((s, 0, 0)), cabeza, 'plata')
    esfera('roseta', V((s * (CX + .036), CR.y - .012, ZO + .072)), .024, 'oro', cabeza, (.5, 1, 1))
    l = [V((s * (CX - .004 + .045 * math.sin(t * 1.5)), CR.y - .050 - .055 * paso(0, .6, t), mezcla(ZO - .02, ZH - .20, t))) for t in [k / 26 for k in range(27)]]; ww = lambda p: {'head': (q_ := paso(ZN - .02, ZO - .05, p.z)), 'spine_03': 1 - q_}
    pesar(tubo('trenza', l, .018, 'trenza', False, 8, [.019 + .005 * math.sin(k * 1.9) - .006 * (k / 26) for k in range(27)]), ww); pesar(tubo('anilla', [l[24] + V((0, 0, .014)), l[24], l[24] - V((0, 0, .014))], .021, 'oro', False, 10), ww)

# --- alas: dos huesos por lado, que mueve animar.py
for s, l in ((1, 'l'), (-1, 'r')):
    raiz, mun, pta = V((s * .055, .125, ZH - .10)), V((s * .30, .235, ZH + .20)), V((s * .56, .275, ZH + .10)); cadena('ala' + l, [raiz, mun, pta], 'spine_03')
    a1, a2 = f'ala{l}_1', f'ala{l}_2'; nor = V((s * .35, 1, 0)).normalized()
    w1, w2, wm = (lambda p, a1=a1: {a1: 1}), (lambda p, a2=a2: {a2: 1}), (lambda p, a1=a1, a2=a2, m=mun, s=s: {a2: (k := paso(-.08, .08, (p.x - m.x) * s)), a1: 1 - k})
    for i in range(12):  # remeras primarias, de la muñeca a la punta
        t = i / 11; pluma('prim', mun.lerp(pta, t) + nor * .004 * i, V((s * mezcla(.10, 1.0, t ** 1.4), .10, -mezcla(1, .62, t))), mezcla(.80, .74, t) * (1 - .25 * (t > .95)), .043, nor, w2)
    for i in range(10):  # secundarias
        t = i / 10; pluma('sec', raiz.lerp(mun, .12 + .88 * t) + nor * .003 * i, V((s * .08, .12, -1)), mezcla(.42, .78, t), .046, nor, w1)
    for cara in (1, -1):  # coberteras por las dos caras
        for fila, (L, dz) in enumerate(((.34, 0), (.20, .010))):
            for i in range(20):
                t = i / 19; b = raiz.lerp(mun, t * 2) if t < .5 else mun.lerp(pta, t * 2 - 1); k = max(0, t * 2 - 1)
                pluma('cob', b + nor * cara * (.014 + dz) + V((0, 0, .012)), V((s * mezcla(.08, .95, k ** 1.3), .05, -mezcla(1, .60, k))), L * mezcla(.75, 1, min(1, t * 2)), .036, nor * cara, w1 if t < .5 else w2, curva=-.05)
    pesar(tubo('hueso_ala', [raiz.lerp(mun, t / 6) for t in range(7)] + [mun.lerp(pta, t / 6) for t in range(1, 7)], .03, 'pluma', False, 8, [.034, .034, .034, .034, .035, .036, .036, .034, .031, .027, .023, .018, .010]), wm)

# --- lanza de hoja ancha
q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'asta', [(0, -.95), (.012, -.94), (.0145, -.90), (.0145, .92), (0, .92)], 'madera', 'r')
for z in (-.92, -.12, .12, .84): tallo(q, 'anilla', [(.014, z - .030), (.020, z - .022), (.020, z + .022), (.014, z + .030)], 'oro', 'r')
filo(q, 'moharra', 'plata', 'r', .90, 1.27, .046, grueso=.011, forma=lambda v: .30 + 2.8 * v if v < .25 else ((1 - v) / .75) ** .85)
for s in (1, -1): pesar(tubo('aleta', [q @ V((s * x, 0, z)) for x, z in ((0, .88), (.05, .90), (.075, .95))], .008, 'plata', False, 6, [.010, .008, .002]), mano)

quitar(cuerpo, lambda p: p.z < ZH - .10 and abs(p.x) < H['upperarm_l'].x and por_brazo(p) < .1 or p.z < ZC and abs(p.x) < .3)
terminar(); ver_prueba()
