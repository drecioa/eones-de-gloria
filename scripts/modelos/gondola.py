# La góndola de mando del zepelín: puente de chapa y latón con ventanas corridas, dos ametralladoras a proa, el águila del Imperio y un balcón engalanado donde el Káiser, de pie en «puesto», dirige el combate.
from kaiser import *
BX = 1.32  # el centro del balcón
rig = huesos('gondola', boca=((0, -2.75, -.25), (0, -1, 0)), puesto=((BX, .10, -.64), (0, 0, 1))); W = en('gondola')
F = lambda v: max(.03, 1 - (1 - paso(0, .30, v)) ** 2 * .72 - paso(.80, 1, v) * .42); S = redondo(-2.0, 1.9, .80, .66, F); NU, NV = 48, 60
o = rejilla('casco', S, NU, NV, 'chapa_z', True); o.data.materials.append(MATS['chapa_o']); o.data.materials.append(MATS['cristal_z']); o.data.materials.append(MATS['madera_c'])
for c in o.data.polygons: u, v = (c.index // NV + .5) / NU, (c.index % NV + .5) / NV; a = abs(u - .5) * 2; c.material_index = 1 if a > .80 or a < .16 else 2 if .60 < a < .76 and .03 < v < .93 and (c.index % NV) % 6 else 3 if .28 < a < .52 else 0
pesar(o, W)
for v, w_ in ((0, 1), (1, 1)): pega(rejilla('tapa', lambda u, q, v=v: S(u, v) * q + V((0, S(0, v).y, S(0, v).z * 0)) * (1 - q), NU, 5, 'chapa_z', True), V((0, 2 * v - 1, 0)), W)
AL = lambda a: (.5 + a / 2, .5 - a / 2)  # las dos u que quedan a la misma altura
for a, r, m in ((.80, .034, 'laton_z'), (.59, .030, 'laton_z'), (.77, .020, 'chapa_o'), (.27, .026, 'laton_z'), (.52, .018, 'laton_z')):
    for u in AL(a): pesar(tubo('moldura', [S(u, i / 50, .008) for i in range(51)], r, m, False, 7), W)
for i in range(0, 61, 6):
    for u in AL(.68): pesar(tubo('montante', [S(u + d * .08, i / 60, .008) for d in (-1, -.5, 0, .5, 1)], .022, 'laton_z', False, 6), W)
for v in (.0, .20, .5, .8, 1): pesar(tubo('cuaderna', [S(i / 48, v, .006) for i in range(48)], .026, 'chapa_o', True, 6), W)
for v in [k / 30 for k in range(1, 30)]:
    for u in AL(.22): p = S(u, v, .0); perno(p, S(u, v, .1) - p, W, .016, 'laton_z')
# ametralladoras gemelas y foco a proa
for s in (1, -1): p = V((s * .24, -1.98, -.24)); pesar(torno('rotula', [(0, .10), (.08, .08), (.12, .02), (.12, -.05)], 18, 'laton_z', mira(p, V((s * .12, -1, 0)))), W); ametralladora(p + V((0, -.02, 0)), (s * .05, -1, -.03), W, .80)
pesar(torno('foco', [(0, .20), (.12, .19), (.15, .15), (.17, .16), (.17, .10), (.13, -.04), (0, -.10)], 24, 'laton_z', mira(V((0, -2.0, -.62)), V((0, -1, -.35)))), W); pesar(torno('foco_v', [(0, .215), (.125, .20)], 22, 'cristal_z', mira(V((0, -2.0, -.62)), V((0, -1, -.35)))), W)
# --- balcón: piso, baranda, colgadura negra, blanca y roja, y sus jabalcones
X0, X1, Y0, Y1, ZB = .70, 1.86, -.62, .82, -.66; caja('piso', Matrix.Translation(((X0 + X1) / 2, (Y0 + Y1) / 2, ZB - .03)), (X1 - X0, Y1 - Y0, .07), 'madera_z', W, .012); [caja('tabla', Matrix.Translation((mezcla(X0, X1, (i + .5) / 7), (Y0 + Y1) / 2, ZB + .008)), (.15, Y1 - Y0 - .04, .014), 'madera_c' if i % 2 else 'madera_z', W, .004) for i in range(7)]
BA = [V((X0 - .02, Y0, 0)), V((X1, Y0, 0)), V((X1, Y1, 0)), V((X0 - .02, Y1, 0))]
for z, r in ((.80, .036), (.10, .020)): pesar(tubo('pasamanos', [a.lerp(b, k / 8) + V((0, 0, ZB + z)) for a, b in zip(BA, BA[1:]) for k in range(9)], r, 'laton_z', False, 9), W)
for a, b in zip(BA, BA[1:]):
    n = max(2, round((b - a).length / .17))
    for k in range(n + 1): p = a.lerp(b, k / n); pesar(torno('balaustre', [(0, 0), (.022, 0), (.014, .12), (.026, .30), (.014, .48), (.020, .76), (0, .78)], 8, 'laton_z', Matrix.Translation(p + V((0, 0, ZB)))), W)
for p in BA[1:3]: pesar(torno('pomo', [(.042, -.02), (.042, .04), (.022, .06), (.055, .12), (.040, .175), (0, .195)], 16, 'laton_z', Matrix.Translation(p + V((0, 0, ZB + .80)))), W)
def tela(a, b, n):  # guirnaldas de los colores del Imperio
    a, b = V(a), V(b); af = (b - a).cross(V((0, 0, 1))).normalized() * -1; af = af if af.dot(a + b - V((2 * BX, .2, 0))) > 0 else -af
    for i in range(n):
        f = lambda u, v, m=0, i=i: a.lerp(b, (i + u) / n) + V((0, 0, ZB + .80 - v * (.12 + .42 * sen(pi * u) ** .8))) + af * (.045 + .030 * sen(v * 9 + 2) * sen(pi * u) + m)
        o = rejilla('colgadura', f, 18, 9, 'negro_z'); [o.data.materials.append(MATS[m]) for m in ('blanco_z', 'rojo_z')]
        for c in o.data.polygons: c.material_index = (c.index % 9) // 3
        pega(o, af, W); grosor(o, .008); pesar(torno('roseta', [(0, .05), (.03, .045), (.05, .02), (.065, .03), (.075, 0)], 14, 'laton_z', mira(f(0, .02, .02), af)), W)
tela((X1, Y0, 0), (X1, Y1, 0), 2); tela((X0 + .15, Y0, 0), (X1, Y0, 0), 2)
for y in (Y0 + .15, Y1 - .15): celosia((.10, y, ZB - .11), (X1 - .06, y, ZB - .11), .050, W, 'laton_z')
# águila imperial de latón en la proa, sobre un escudo blanco
def escudo(u, v, m=0): t = 2 * u - 1; x = t * .23 * (1 - max(0, (v - .45) / .55) ** 2.2); return V((x, -2.02 - m - .04 * (1 - t * t), .30 - .44 * v))
o = rejilla('escudo', escudo, 14, 12, 'blanco_z'); pega(o, V((0, -1, 0)), W); pesar(tubo('escudo_r', [escudo(0, i / 12, .01) for i in range(13)] + [escudo(1, 1 - i / 12, .01) for i in range(13)], .020, 'laton_z', True, 6), W); sol_alado(lambda u, v, m=0: escudo(u, v, m + .006), (.5, .42), .40, .30, .055, W, 2, 5, .45, 'laton_z')
# banderas a popa, antena y los tirantes que la cuelgan del globo
for s in (1, -1):
    barra((s * .45, 1.80, .30), (s * .62, 2.35, .62), .022, 'madera_z', W)
    f = lambda u, v, s=s: V((s * (.62 - .02 * u) + .05 * sen(6 * u + v), 2.33 + .62 * u, .60 - .13 * u - .36 * v + .03 * sen(7 * u))); o = rejilla('bandera', f, 14, 9, 'negro_z'); [o.data.materials.append(MATS[m]) for m in ('blanco_z', 'rojo_z')]
    for c in o.data.polygons: c.material_index = (c.index % 9) // 3
    grosor(o, .008); pesar(o, W)
    for y in (-1.35, .05, 1.35): celosia((s * .58, y, .50), (s * .95, y + .1, 1.02), .050, W); barra((s * .60, y, .52), (s * .30, y - .5, 1.10), .014, 'hierro_z', W, 6)
barra((.42, 1.1, -.60), (.42, 1.1, -.95), .03, 'laton_z', W); pesar(torno('farol', [(0, .10), (.05, .08), (.085, .02), (.085, -.12), (.05, -.17), (0, -.18)], 14, 'cristal_z', Matrix.Translation((.42, 1.1, -1.0))), W); [pesar(torno('farol_a', [(.080, z), (.10, z + .01), (.10, z + .03), (.080, z + .04)], 14, 'laton_z', Matrix.Translation((.42, 1.1, -1.0))), W) for z in (.0, -.14)]
escala = [V((-.1 + s * .15, .9, .55 + z * .2)) for z in (0, 3) for s in (1, -1)]; [barra(escala[i], escala[i + 2], .018, 'hierro_z', W, 6) for i in (0, 1)]
terminar(rig)
