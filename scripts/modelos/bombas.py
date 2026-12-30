# La góndola de bombas del zepelín: una jaula de chapa abierta por abajo con dos ristras de bombas de morro rojo, el tambor que las suelta y la franja de aviso. Suelta desde «boca».
from kaiser import *
rig = huesos('bombas', boca=((0, 0, -1.1), (0, 0, -1))); W = en('bombas')
F = lambda v: max(.03, 1 - (1 - paso(0, .26, v)) ** 2 * .60 - paso(.74, 1, v) ** 2 * .60); S = redondo(-1.85, 1.85, .82, .58, F); NU, NV = 48, 60
o = rejilla('casco', S, NU, NV, 'chapa_z', True); o.data.materials.append(MATS['chapa_o']); o.data.materials.append(MATS['cristal_z'])
for c in o.data.polygons: u, v = (c.index // NV + .5) / NU, (c.index % NV + .5) / NV; a = abs(u - .5) * 2; c.material_index = 1 if a > .80 or a < .30 else 2 if .60 < a < .74 and (.06 < v < .24 or .76 < v < .94) and (c.index % NV) % 4 else 0
pesar(o, W)
for v in (0, 1): pega(rejilla('tapa', lambda u, q, v=v: S(u, v) * q + V((0, S(0, v).y, 0)) * (1 - q), NU, 5, 'chapa_z', True), V((0, 2 * v - 1, 0)), W)
AL = lambda a: (.5 + a / 2, .5 - a / 2)
for a, r, m in ((.80, .030, 'laton_z'), (.58, .024, 'chapa_o'), (.31, .034, 'laton_z')):
    for u in AL(a): pesar(tubo('moldura', [S(u, i / 50, .008) for i in range(51)], r, m, False, 7), W)
for v in (0, .13, .26, .50, .74, .87, 1): pesar(tubo('cuaderna', [S(i / 48, v, .008) for i in range(48)], .032, 'chapa_o', True, 6), W)
for v in [k / 28 for k in range(1, 28)]:
    for u in AL(.25): p = S(u, v); perno(p, S(u, v, .1) - p, W, .017, 'laton_z')
for s in (0, 1):  # franja de aviso y cruz
    for i in range(12):
        f = lambda x, z, m=0, i=i, s=s: S(AL(mezcla(.36, .47, z))[s], mezcla(.28, .72, (i + x + (z - .5) * .6 + .3) / 12.6), .010 + m); c = f(.5, .5); pega(rejilla('aviso', f, 3, 3, ('rojo_z', 'blanco_z')[i % 2]), f(.5, .5, .1) - c, W)
    cruz(lambda x, y, m, s=s: S(AL(.66 + y * .30)[s], .5 + (x if s == 0 else -x) / 3.7, m + .006), .22, W)
# dos raíles con sus bombas: morro rojo, zuncho y cola de cuatro aletas
def bomba(c, L=.86, R=.155):
    c = V(c); M = mira(c, V((0, -1, -.10))); pesar(torno('bomba', [(0, L * .5), (.030, L * .49), (.034, L * .455), (R * .62, L * .40), (R * .92, L * .27), (R, L * .12), (R * .98, -L * .10), (R * .78, -L * .28), (R * .42, -L * .42), (.030, -L * .46), (0, -L * .46)], 22, 'hierro_z', M), W)
    pesar(torno('morro', [(R * .30, L * .452), (R * .66, L * .402), (R * .955, L * .275), (R * .93, L * .262)], 22, 'rojo_z', M), W); [pesar(torno('zuncho', [(R * .98, z - .022), (R * 1.07, z - .016), (R * 1.07, z + .016), (R * .98, z + .022)], 22, 'laton_z', M), W) for z in (.09, -.05)]
    for i in range(4): a = i * pi / 2 + pi / 4; N = M @ Matrix.Rotation(a, 4, 'Z') @ Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4(); extruye('aleta', [(R * .30, -L * .26), (R * 1.18, -L * .40), (R * 1.18, -L * .56), (R * .10, -L * .50)], N @ Matrix.Translation((0, 0, -.008)), .016, 'chapa_o', W, .003)
    pesar(torno('aro_b', [(R * 1.14, -L * .57), (R * 1.22, -L * .565), (R * 1.22, -L * .47), (R * 1.14, -L * .465)], 22, 'chapa_o', M), W)
    for z in (.09, -.05): p = M @ V((0, 0, z)); barra(p + V((0, 0, R)), V((p.x, p.y, -.50)), .016, 'hierro_z', W, 6)
for s in (1, -1):
    barra((s * .36, -1.45, -.53), (s * .36, 1.45, -.53), .040, 'chapa_o', W, 8)
    for y in (-1.0, 0, 1.0): bomba((s * .36, y, -.80))
for y in (-.5, .5): bomba((0, y, -1.02), 1.0, .19); barra((0, y - .06, -.55), (0, y - .06, -.84), .022, 'hierro_z', W, 6)
for s in (1, -1):  # compuertas abiertas
    o = rejilla('compuerta', lambda u, v: V((s * (.66 + .30 * v + .08 * sen(pi * v)), mezcla(-1.25, 1.25, u), -.50 - .34 * v)), 12, 6, 'chapa_z'); grosor(o, .03); pesar(o, W); pesar(tubo('compuerta_r', [V((s * .97, mezcla(-1.25, 1.25, i / 12), -.85)) for i in range(13)], .026, 'laton_z', False, 7), W); [barra((s * .70, y, -.30), (s * .95, y, -.82), .016, 'hierro_z', W, 6) for y in (-1.1, 0, 1.1)]
# el tambor y la visera del bombardero, a proa, y los tirantes del globo
pesar(torno('visor', [(0, .34), (.045, .33), (.060, .28), (.050, .24), (.050, .02), (.085, 0), (.085, -.06)], 16, 'laton_z', mira(V((0, -1.72, -.34)), V((0, -.55, -1)))), W)
for s in (1, -1):
    for y in (-1.2, 0, 1.2): celosia((s * .58, y, .44), (s * .92, y + .08, 1.12), .050, W); barra((s * .60, y, .46), (s * .28, y + .45, 1.15), .014, 'hierro_z', W, 6)
terminar(rig)
