# Viste al rey Arturo: arnés de placas con filos de oro, sobreveste y capa azules, corona, escudo y Excalibur. Todo es geometría propia.
from sastre import *
material('placa', 'metal', (.30, .32, .36), (.56, .59, .64)); material('oro', 'metal', (.58, .33, .09), (.86, .58, .20)); material('azul', 'tela', (.010, .022, .115), (.024, .060, .27)); material('gema', 'laca', (.01, .05, .35), (.03, .14, .75))
material('excalibur', 'metal', (.55, .58, .63), (.86, .89, .93)); material('forro', 'cuero', (.020, .022, .060), (.050, .060, .14)); material('esmalte_a', 'laca', (.010, .025, .15), (.022, .060, .32))
ACABADO['piel'] = dict(valor=.92); ACABADO['pelo'] = (1.5, .92, .50)

prenda('cota', 'malla', .10, ZN + .005, .007, 1.95, (.066, .05), 3)
faldon('sobreveste', 'azul', ZT, ZR - .03, .085, 16, .016, .016)
prenda('peto', 'placa', ZT - .02, ZN - .02, .026, -.05, (.095, .12), 16, None, 'oro')
prenda('gola', 'placa', ZH - .035, ZN + .02, .022, -.35, (.062, .035), 10, None, 'oro')
for i in range(3): banda(f'launa{i}', 'placa', ZT + .012 - .042 * i, ZT - .042 - .042 * i, .030 + .010 * i, .006, 'oro' if i == 2 else None)
for g in (40, -40, 100, -100): colgante(f'escarcela{g}', 'placa', g, 25, ZT - .115, ZR + .16, 3, .058, 'oro', .050, .012)
colgante('panel', 'azul', 0, 15, ZT - .10, ZR - .02, 1, .084, 'oro', .080)
banda('cinto', 'forro', ZT + .018, ZT - .018, .044, .004, 'oro'); esfera('hebilla', cen(0, talle(0, ZT) + .054, ZT), .030, 'oro', tronco, (1.2, .4, 1))
for l in 'lr':
    s = 1 if l == 'l' else -1; h = H['upperarm_' + l]
    hombrera('guardabrazo', 'placa', l, 1.35, .20, 3, .042, 'oro', .014); cupula('hombro_' + l, h + V((s * .012, 0, .018)), V((s * .7, 0, .75)), (.088, .092, .070), 1.45, 'placa', lambda p, l=l: {'upperarm_' + l: .6, 'clavicle_' + l: .4})
    aro('brazal', l, 'lowerarm', 'hand', .10, .92, .016, 'placa', 'oro', .006); cupula('codal_' + l, H['lowerarm_' + l] + V((0, .012, 0)), V((s * .3, 1, 0)), (.055, .060, .050), 1.5, 'placa', lambda p, l=l: {'upperarm_' + l: .5, 'lowerarm_' + l: .5})
    aro('quijote', l, 'thigh', 'calf', .30, .92, .014, 'placa', 'oro'); aro('greba', l, 'calf', 'foot', .10, .98, .015, 'placa', 'oro'); escarpe(l, 'placa')
    cupula('rodillera_' + l, H['calf_' + l] + V((0, -.022, 0)), V((0, -1, 0)), (.066, .074, .058), 1.45, 'placa', lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5})
capa([arbol, *superficie('peto')], lambda a: talle(a, ZC) + .06, ZH - 1.53, 1.05, .015, 'azul')
g, w = collar('esclavina', 'azul', .082, .190, .034, .0, 'oro', sobre=superficie('peto', 'gola'))
k = g(0, .75); pesar(torno('broche', [(0, .022), (.016, .020), (.022, .012), (.034, .016), (.042, .008), (.044, 0)], 22, 'oro', Matrix.Translation(k + V((0, -.006, .002))) @ V((0, -1, .35)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), rigido); esfera('piedra', k + V((0, -.026, .010)), .015, 'gema', rigido)

# --- corona de ocho puntas y barba corta
zc = ZO + .070; rc = .020
def corona(u, v):
    a = 2 * math.pi * u; pico = abs(math.cos(4 * a)) ** 5; return V(((CX + rc + .010 * v) * math.sin(a), CR.y - (CY + rc + .010 * v) * math.cos(a), zc + v * (.030 + .052 * pico + .018 * pico * math.exp(-(math.sin(a / 2) / .2) ** 2))))
o = rejilla('corona', corona, 96, 5, 'oro', True); grosor(o, .004); pesar(o, cabeza)
for v in (0, .35): pesar(tubo('aro_c', [corona(i / 96, 0) + V((0, 0, .024 * (v > 0))) for i in range(96)], .005, 'oro'), cabeza)
for i in range(8): a = math.pi * i / 4; esfera('perla', corona(i / 8, 1) + V((0, 0, .004)), .009, 'gema', cabeza); esfera('engaste', V(((CX + rc + .004) * math.sin(a), CR.y - (CY + rc + .004) * math.cos(a), zc + .013)), .009, 'gema', cabeza)
barba((.30, .15, .065), lambda p: .026 + .22 * max(0, ZO - .090 - p.z), 5, .0055)

# --- escudo de punta con cruz y Excalibur
q = eje_escudo(); ant = lambda p: {'lowerarm_l': 1}
def escudo(u, v, sep=0, k=1):
    y = mezcla(.33, -.42, v) * k - .02; w = (.235 if v < .45 else .235 * math.sqrt(max(0, 1 - ((v - .45) / .55) ** 2.0))) * k; x = (u * 2 - 1) * w
    return q @ V((x, y, .055 * (1 - (x / .25) ** 2) - .02 + sep))
o = rejilla('escudo', escudo, 20, 26, 'esmalte_a'); teñir(o, 'placa', lambda p: False); grosor(o, .010); pesar(o, ant)
pesar(tubo('escudo_r', [escudo(i / 16, 0) for i in range(16)] + [escudo(1, i / 26) for i in range(26)] + [escudo(.5, 1)] + [escudo(0, 1 - i / 26) for i in range(1, 26)], .012, 'oro'), ant)
for a0, a1, b0, b1 in ((.44, .56, .04, .93), (.06, .94, .32, .42)): o = rejilla('cruz', lambda u, v: escudo(mezcla(a0, a1, u), mezcla(b0, b1, v), .013), 10, 16, 'oro'); pesar(o, ant)
q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'puno', [(0, -.12), (.013, -.118), (.0155, -.03), (.014, .055), (0, .056)], 'forro', 'r'); esfera('pomo', q @ V((0, 0, -.138)), .027, 'oro', mano); esfera('pomo_g', q @ V((0, -.020, -.138)), .013, 'gema', mano)
pesar(tubo('guarda', [q @ V((x, 0, .070 + 2.2 * x * x)) for x in [-.125 + .25 * i / 14 for i in range(15)]], .012, 'oro', False, 8, [.016 - .007 * math.sin(math.pi * i / 14) if i in (0, 14) else .011 for i in range(15)]), mano); esfera('rubi', q @ V((0, 0, .070)), .021, 'gema', mano)
filo(q, 'hoja', 'excalibur', 'r', .080, .98, .030, grueso=.008, forma=lambda v: 1 - .25 * v if v < .88 else .78 * ((1 - v) / .12) ** .7)

quitar(cuerpo, lambda p: p.z < ZN - .02 and por_brazo(p) < 1.9 or ZR < p.z < ZC and abs(p.x) < .3)
terminar(); ver_prueba()
