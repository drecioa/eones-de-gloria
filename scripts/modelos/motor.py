# Uno de los motores del zepelín: barquilla de chapa y latón con el Maybach de seis cilindros a la vista, radiador, escapes y una hélice de listones. Cuelga del costado del globo, que queda hacia -x.
from kaiser import *
YH, RH = -1.72, 1.12; rig = huesos('motor', helice=((0, YH, 0), (0, -1, 0))); W, H = en('motor'), en('helice')
PF = [(0, -1.42), (.16, -1.42), (.30, -1.34), (.44, -1.12), (.54, -.72), (.56, -.20), (.52, .35), (.40, .90), (.24, 1.32), (.08, 1.52), (0, 1.54)]
def perfil(v): x = max(0, min(.99999, v)) * (len(PF) - 1); i = int(x); q = x - i; a, b, c, d = [V((*PF[max(0, min(len(PF) - 1, i + k))], 0)) for k in (-1, 0, 1, 2)]; return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
def S(u, v, m=0): p = perfil(v); a = 2 * pi * u; r = max(0, p.x) + m; return V((r * sen(a), p.y, r * cos(a) * 1.05))
NU, NV = 44, 60; o = rejilla('barquilla', S, NU, NV, 'chapa_z', True); [o.data.materials.append(MATS[m]) for m in ('negro_z', 'blanco_z', 'rojo_z')]
for c in o.data.polygons: y = c.center.y; c.material_index = 1 if .80 < y < .95 else 2 if .95 <= y < 1.10 else 3 if 1.10 <= y < 1.27 else 0
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (q := f.calc_center_median()).z > .30 and -.98 < q.y < .42], context='FACES'); bm.to_mesh(o.data); bm.free(); grosor(o, -.03); pesar(o, W)
for v in (.24, .36, .52, .66): pesar(tubo('cuaderna', [S(mezcla(.17, .83, i / 36), v, .008) for i in range(37)], .024, 'laton_z', False, 6), W)
for u in (.25, .5, .75): pesar(tubo('junta', [S(u, mezcla(.12, .95, i / 40), .004) for i in range(41)], .016, 'chapa_o', False, 6), W)
for i in range(26): u = mezcla(.19, .81, i / 25); [perno(S(u, v), S(u, v, .1) - S(u, v), W, .015, 'laton_z') for v in (.29, .72)]
cruz(lambda x, y, m: S(.25 - y / (2 * pi * .55), .50 - x / 3.3, m + .004), .25, W)
# el motor: bancada, seis cilindros con su camisa, árbol de levas, colectores y escapes
caja('bancada', Matrix.Translation((0, -.28, .22)), (.44, 1.30, .34), 'hierro_z', W, .04)
for i in range(6):
    y = -.80 + .205 * i; pesar(torno('cilindro', [(0, 0), (.088, 0), (.088, .05), (.076, .06), (.076, .24), (.088, .25), (.088, .31), (.060, .34), (0, .345)], 16, 'chapa_o', Matrix.Translation((0, y, .38))), W); pesar(torno('aro_l', [(.074, .14), (.086, .146), (.086, .166), (.074, .172)], 16, 'laton_z', Matrix.Translation((0, y, .38))), W)
    pesar(torno('bujia', [(0, .075), (.012, .07), (.016, .02), (.024, 0)], 8, 'blanco_z', mira(V((.075, y, .66)), V((1, 0, .5)))), W); pesar(tubo('escape', [V((.07, y, .62)), V((.20, y + .02, .66)), V((.29, y + .06, .60))], .034, 'hierro_z', False, 8), W); pesar(tubo('admision', [V((-.07, y, .60)), V((-.20, y, .58)), V((-.24, y, .50))], .028, 'laton_z', False, 8), W)
barra((0, -.95, .77), (0, .35, .77), .038, 'laton_z', W, 12); barra((-.24, -.90, .49), (-.24, .30, .49), .045, 'laton_z', W, 12); pesar(tubo('colector', [V((.30, -.80, .59)), V((.31, .2, .60)), V((.33, .70, .58)), V((.40, 1.05, .52)), V((.48, 1.35, .52))], .062, 'hierro_z', False, 12, [.05, .062, .062, .062, .070]), W)
# radiador de panal delante del motor
caja('radiador', Matrix.Translation((0, -1.02, .55)), (.66, .13, .52), 'laton_z', W, .03); [caja('panal', Matrix.Translation(((i - 3) * .080, -1.09, .55)), (.055, .02, .42), 'hierro_z', W, .004) for i in range(7)]; pesar(torno('tapon', [(0, .09), (.03, .085), (.05, .05), (.05, 0)], 14, 'laton_z', Matrix.Translation((0, -1.02, .81))), W)
# hélice de dos palas, de listones claros y oscuros, con la punta de latón
pesar(torno('buje', [(0, .20), (.045, .19), (.10, .13), (.125, .05), (.13, -.06), (.10, -.10), (.07, -.12), (.07, -.34)], 26, 'laton_z', mira(V((0, YH, 0)), V((0, -1, 0)))), H)
for i in range(8): a = i * pi / 4; perno(V((.095 * cos(a), YH - .125, .095 * sen(a))), V((0, -1, 0)), H, .016, 'hierro_z')
for s in (1, -1):
    def pala(u, v, s=s): r = mezcla(.05, RH, v); an = .075 + .085 * paso(.05, .55, v) - .110 * paso(.80, 1, v) ** 2; g = mezcla(.95, .32, v); b = 2 * pi * u; p, q = cos(b) * an, sen(b) * mezcla(.055, .010, v); return V((s * (p * cos(g) + q * sen(g)), YH - p * sen(g) + q * cos(g), s * r))
    o = rejilla('pala', pala, 20, 36, 'madera_c', True); [o.data.materials.append(MATS[m]) for m in ('madera_z', 'laton_z')]; pesar(o, H)
    for c in o.data.polygons: u, k = (c.index // 36 + .5) / 20, c.index % 36; c.material_index = 2 if k >= 32 else int((cos(2 * pi * u) + 1 + .6 * k / 36) * 2.5) % 2
# el armazón que la sujeta al casco, una pasarela y su barandilla
for y in (-.85, .55): celosia((-.42, y, .12), (-1.45, y, .42), .060, W); celosia((-.40, y, -.30), (-1.35, y, .05), .050, W); barra((-.45, y, -.28), (-1.45, y, .40), .016, 'hierro_z', W, 6)
caja('pasarela', Matrix.Translation((-.85, -.15, -.34)), (.80, .42, .035), 'madera_z', W, .006); [barra((-.50 - .36 * i, y, -.33), (-.50 - .36 * i, y, .16), .014, 'laton_z', W, 6) for i in range(3) for y in (-.35, .05)]; [barra((-.48, y, .16), (-1.24, y, .16), .018, 'laton_z', W, 6) for y in (-.35, .05)]
terminar(rig)
