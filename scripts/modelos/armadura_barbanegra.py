# Viste a Barbanegra: tricornio, barba con cintas y mechas encendidas, casaca, bandolera de pistolas, botas y alfanje. Todo es geometría propia.
from sastre import *
NEGRO = (.030, .022, .018)
material('casaca', 'tela', (.030, .017, .012), (.085, .048, .032)); material('fieltro', 'cuero', (.022, .014, .011), (.060, .040, .030)); material('camisa', 'tela', (.42, .37, .30), (.70, .64, .54)); material('rojo', 'tela', (.20, .010, .010), (.40, .026, .020))
material('oro', 'metal', (.50, .28, .08), (.78, .50, .17)); material('cuero_b', 'cuero', (.060, .026, .014), (.19, .085, .040)); material('bota', 'cuero', (.016, .010, .008), (.060, .036, .025)); material('brasa', 'laca', (1, .22, .02), (1, .50, .08)); material('hoja_b', 'metal', (.42, .43, .45), (.70, .71, .73)); material('trenza', 'pelo', (.010, .007, .006), (.045, .032, .026))
ACABADO['piel'] = dict(valor=.72, sat=1.2); ACABADO['pelo'] = (.11, .085, .07); ACABADO['cejas'] = (.3, .25, .2)

prenda('calzon', 'casaca', .30, ZC + .08, .008)
prenda('camisa', 'camisa', ZC, ZN - .01, .009, 1.90, (.070, .085), 6)
o = prenda('jubon', 'casaca', ZC - .01, ZN + .015, .024, 1.62, (.074, .06), 7, None, 'oro'); teñir(o, 'rojo', lambda p: p.y < 0 and abs(p.x) < .052 + .10 * max(0, p.z - ZT) and p.z < ZN - .06)
teñir(o, 'camisa', lambda p: p.y < 0 and abs(p.x) < .040 and p.z > ZH - .11)
f = faldon('faldones', 'casaca', ZT + .02, ZR - .20, .190, 10, .020, .026, (0, 26))
for u in (0, 1): pesar(tubo(f'galon{u}', [f(u, i / 24) for i in range(25)], .010, 'oro', False), tronco)
pesar(tubo('galon_b', [f(i / 90, 1) for i in range(91)], .008, 'oro', False), tronco)
banda('fajin', 'rojo', ZT + .050, ZT - .050, .040, .016); banda('cinto', 'cuero_b', ZT + .010, ZT - .034, .058, .004)
bloque('hebilla', 'oro', Matrix.Translation(cen(0, talle(0, ZT) + .064, ZT - .012)), (.085, .014, .066), tronco, .006); bloque('hebilla_h', 'cuero_b', Matrix.Translation(cen(0, talle(0, ZT) + .070, ZT - .012)), (.050, .010, .034), tronco, .003)
for i in range(3): pesar(rejilla('punta_fajin', lambda u, v, i=i: cen(math.radians(48 + 8 * i + 9 * (u - .5)), talle(.9, ZC) + .085 + .06 * v + .006 * math.sin(u * 9), mezcla(ZT - .03, ZR + .10 - .05 * i, v)), 6, 10, 'rojo'), largo)
arbJ = superficie('jubon')[0]
def ante(x, z, sep): k = arbJ.ray_cast(V((x, -.7, z)), V((0, 1, 0))); return V((x, (k[0].y if k[0] else -.13) - sep, z))
for s in (1, -1):
    for i in range(6): p = ante(s * (.085 + .012 * i), mezcla(ZT + .08, ZH - .06, i / 5), .006); esfera('boton', p, .013, 'oro', rigido, (1, .5, 1))
# bandolera del hombro izquierdo a la cadera derecha, con cuatro pistolas
B = [ante(mezcla(.130, -.140, t), mezcla(ZH - .01, ZT + .03, t), .016) for t in [i / 24 for i in range(25)]]
pesar(rejilla('bandolera', lambda u, v: (lambda p, d: p + V((d.z, 0, -d.x)) * (u - .5) * .062 + V((0, -.003, 0)))(B[round(v * 24)], (B[min(24, round(v * 24) + 1)] - B[max(0, round(v * 24) - 1)]).normalized()), 4, 24, 'cuero_b'), rigido)
for k in (4, 9, 14, 19):
    c = B[k] + V((0, -.030, 0)); d = V((.93, 0, .36)); e = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(tubo('canon', [c - d * .02, c + d * .13], .011, 'hoja_b', False, 8), rigido); pesar(tubo('culata', [c + d * .06 + V((0, 0, -.004)), c - d * .02, c - d * .07 + V((0, 0, -.022)), c - d * .095 + V((0, 0, -.052))], .014, 'madera', False, 8, [.013, .015, .015, .019]), rigido); esfera('pomo_p', c - d * .098 + V((0, 0, -.060)), .018, 'oro', rigido); bloque('llave', 'oro', Matrix.Translation(c + V((0, -.012, .012))), (.034, .012, .024), rigido, .003)
for l in 'lr':
    aro('vuelta', l, 'lowerarm', 'hand', .42, .80, .026, 'casaca', 'oro', .016); aro('puno', l, 'lowerarm', 'hand', .80, 1.02, .012, 'camisa', None, .020)
    escarpe(l, 'bota', 0); aro('bota', l, 'calf', 'foot', .22, 1.02, .018, 'bota'); aro('campana', l, 'calf', 'foot', .30, .02, .022, 'bota', 'cuero_b', .030)

# --- tricornio: copa y ala doblada por tres lados
concha('copa', 'fieltro', lambda a: ZO + .055, .026)
def ala(u, v):
    a = 2 * math.pi * u; lado = (.5 - .5 * math.cos(3 * a)) ** .8; r = .028 + mezcla(.150, .062, lado) * v; z = ZO + .060 + mezcla(.030, .155, lado) * v ** 1.3 + .012 * math.sin(math.pi * v) * lado
    return V(((CX + r) * math.sin(a), CR.y - (CY + r) * math.cos(a), z))
o = rejilla('ala', ala, 120, 8, 'fieltro', True); grosor(o, .006); pesar(o, cabeza); pesar(tubo('ala_r', [ala(i / 120, 1) for i in range(120)], .008, 'oro'), cabeza); cinta('toquilla', 'rojo', ZO + .072, .022, .032)
for x, z in ((0, .075), ): esfera('calavera', V((x, CR.y - CY - .062, ZO + z + .055)), .026, 'camisa', cabeza, (1, .6, 1.1))

# --- barba larga con trenzas, cintas rojas y mechas
barba(NEGRO, lambda p: .070 + 1.3 * max(0, ZO - .075 - p.z) + .10 * math.exp(-(p.x / .04) ** 2) * (p.z < ZO - .09), 6, .0085, -.004)
ww = lambda p: {'head': (q_ := paso(ZH - .10, ZO - .10, p.z)), 'spine_03': 1 - q_}
for x, L in ((-.075, .20), (-.040, .27), (0, .31), (.040, .27), (.075, .20)):
    l = [V((x * (1 + .35 * t), CR.y - CY + .012 + .055 * (abs(x) / .075) ** 2 - .050 * math.sin(math.pi * min(1, t * .8)) - .030, ZO - .115 - L * t)) for t in [k / 14 for k in range(15)]]
    pesar(tubo('trenza', l, .015, 'trenza', False, 7, [.0185 + .005 * math.sin(k * 2.2) - .008 * k / 14 for k in range(15)]), ww); pesar(tubo('lazo', [l[11] + V((0, 0, .013)), l[11], l[11] - V((0, 0, .013))], .017, 'rojo', False, 8), ww)
for s in (1, -1):
    for i in range(2):
        l = [V((s * (CX + .018 + .030 * i + .050 * t), CR.y - .035 - .055 * i - .030 * t, ZO + .055 - .16 * t + .06 * t * t)) for t in [k / 8 for k in range(9)]]
        pesar(tubo('mecha', l, .0055, 'camisa', False, 5), cabeza); esfera('brasa', l[-1], .009, 'brasa', cabeza)

# --- alfanje de guarda ancha
q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'puno', [(0, -.09), (.017, -.085), (.014, -.03), (.016, .045), (0, .05)], 'cuero_b', 'r'); esfera('pomo', q @ V((0, 0, -.10)), .023, 'oro', mano)
pesar(tubo('guardamano', [q @ V((-.075 * math.sin(math.pi * t) ** .7, 0, mezcla(.062, -.10, t))) for t in [i / 14 for i in range(15)]], .008, 'oro', False, 7), mano); pesar(torno('cazoleta', [(.012, .050), (.045, .054), (.062, .066), (.064, .072), (.012, .064)], 22, 'oro', q), mano)
filo(q, 'alfanje', 'hoja_b', 'r', .070, .74, .034, .13, .007, lambda v: .85 + .45 * v if v < .72 else 1.17 * ((1 - v) / .28) ** .7)

quitar(cuerpo, lambda p: p.z < ZH - .04 and por_brazo(p) < 1.75)
terminar(); ver_prueba()
