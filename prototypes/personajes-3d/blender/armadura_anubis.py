# Viste a Anubis: cabeza de chacal con nemes, collar ancho, faldellín, capa y cetro. Todo es geometría propia.
from sastre import *
material('azul', 'tela', (.020, .012, .075), (.050, .035, .19)); material('lino', 'tela', (.42, .39, .33), (.68, .64, .56))
material('morado', 'tela', (.045, .008, .080), (.105, .022, .17)); material('oro', 'metal', (.55, .30, .08), (.80, .52, .17))
material('nemes', 'tela', (.030, .018, .10), (.060, .042, .22), franjas=('z', 26, (.62, .37, .09))); material('usej', 'laca', (.020, .014, .10), (.045, .035, .22))
material('pelaje', 'pelo', (.006, .005, .008), (.028, .024, .030)); material('ojo', 'laca', (.9, .55, .05), (1, .75, .12))
ACABADO['piel'] = dict(valor=.16, sat=.35)

# --- cabeza: secciones ovaladas de la nuca al hocico
EST = [(.105, .035, .012, .012), (.085, .040, .050, .055), (.04, .045, .070, .080), (-.01, .042, .072, .080), (-.05, .030, .064, .068), (-.085, .012, .047, .050), (-.12, -.004, .034, .037), (-.165, -.014, .027, .029), (-.205, -.018, .022, .023), (-.222, -.016, .008, .009)]
def chacal(u, v):
    t = v * (len(EST) - 1); i = min(len(EST) - 2, int(t)); f = t - i; f = f * f * (3 - 2 * f) if i in (0, len(EST) - 2) else f
    y, z, w, h = [mezcla(a, b, f) for a, b in zip(EST[i], EST[i + 1])]; a = 2 * math.pi * u
    ceja = .006 * math.exp(-((y + .055) / .02) ** 2) * max(0, math.sin(a)) * abs(math.cos(a)) * 2
    boca = -.004 * math.exp(-((math.sin(a) + .35) / .12) ** 2) * (y < -.07)
    return V(((w + ceja + boca) * math.cos(a) * 1.12, y * 1.18 - .050, ZO + z + .004 + (h + ceja) * math.sin(a) * 1.12))
pesar(rejilla('chacal', chacal, 40, 54, 'pelaje', True), cabeza)
pesar(tubo('cuello', [V((0, mezcla(-.012, -.030, i / 6), mezcla(ZN - .06, ZO, i / 6))) for i in range(7)], .072, 'pelaje', False, 16), lambda p: {'neck_01': 1 - (q_ := paso(ZN, ZO, p.z)), 'head': q_})
esfera('trufa', V((0, -.314, ZO - .006)), .014, 'pelaje', cabeza, (1.1, .8, .8))
for s in (1, -1):
    esfera('ojo', V((s * .058, -.122, ZO + .054)), .0115, 'ojo', cabeza, (.55, 1.3, .8))
    b, ap = V((s * .046, .030, ZO + .095)), V((s * .078, .045, ZO + .325))
    def oreja(u, v, s=s, b=b, ap=ap):
        w = (.044 * (1 - v ** 2.2) + .001) * (1 + .25 * math.sin(math.pi * v)); a = (u - .5) * math.pi * 1.15
        return b.lerp(ap, v) + V((s * .25 * w * math.sin(a) + w * math.sin(a) * .85, -.35 * w + .75 * w * (1 - math.cos(a)), 0))
    o = rejilla('oreja', oreja, 12, 12, 'pelaje'); grosor(o, .005); pesar(o, cabeza)
# --- nemes con sus dos caídas, y disco solar en la frente
def bn(g):
    g = abs(g); return ZO + (.088 if g < 52 else mezcla(.088, -.20, paso(52, 74, g)) if g < 74 else -.20 - .03 * paso(100, 160, g))
concha('nemes', 'nemes', bn, .024, .42, 96, 34)
cinta('frontal', 'oro', ZO + .096, .024, .028)
esfera('disco', V((0, CR.y - CY - .036, ZO + .125)), .024, 'oro', cabeza, (1, .45, 1))
for s in (1, -1):
    def caida_(u, v, s=s):
        x = s * mezcla(.075, .085, v) + (u - .5) * mezcla(.052, .070, v); z = mezcla(ZO - .10, ZH - .20, v); k = arbT.ray_cast(V((x, -.7, z)), V((0, 1, 0)))
        y = (k[0].y if k[0] else -.08) - .040; return V((x, mezcla(-.075, y, paso(0, .5, v)), z))
    o = rejilla('lapa', caida_, 8, 16, 'nemes'); grosor(o, .006); pesar(o, lambda p: {'head': (q_ := paso(ZN + .02, ZO - .06, p.z)), 'spine_03': 1 - q_})

collar('usej', 'usej', .070, .195, .016, ribete='oro', nv=11, ancho=.12, anillos=('oro', 'usej', 'usej', 'oro', 'usej', 'oro', 'oro', 'usej', 'usej', 'oro', 'usej'))
faldon('faldellin', 'lino', ZT - .03, ZR + .07, .075, 26, .009, .010)
colgante('panel', 'azul', 0, 17, ZT - .04, ZR + .02, 1, .034, 'oro', .075)
for g in (38, -38): colgante(f'panel{g}', 'azul', g, 9, ZT - .04, ZR + .16, 1, .030, 'oro', .065)
banda('cinto', 'usej', ZT + .015, ZT - .060, .024, ribete='oro')
esfera('hebilla', cen(0, talle(0, ZT - .02) + .036, ZT - .03), .042, 'oro', tronco, (.8, .35, 1.15))
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .50, .72, .006, 'usej', 'oro'); aro('muneca', l, 'lowerarm', 'hand', .45, .95, .007, 'usej', 'oro')
    aro('tobillera', l, 'calf', 'foot', .72, .93, .007, 'usej', 'oro'); sandalia(l)
capa([arbol, *superficie('usej')], lambda a: talle(a, ZC) + .02, ZH - 1.53, 1.0, .015, 'morado')

q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'vara', [(0, -1.18), (.015, -1.18), (.0155, .72), (0, .72)], 'azul', 'r')
for z in (-1.15, -.55, -.12, .12, .45, .70): tallo(q, 'anilla', [(.0145, z - .030), (.021, z - .024), (.021, z + .024), (.0145, z + .030)], 'oro', 'r')
R = .135; cen_ = V((0, 0, .72 + R + .02))
luna = [q @ (cen_ + V((R * math.sin(a), 0, -R * math.cos(a)))) for a in [math.radians(-138 + 276 * i / 40) for i in range(41)]]
pesar(tubo('luna', luna, .02, 'oro', False, 8, [.004 + .024 * math.cos(math.radians(-138 + 276 * i / 40) / 1.62) ** 1.2 for i in range(41)]), mano)
pesar(torno('sol', [(.052 * math.sin(math.pi * i / 8), -.052 * math.cos(math.pi * i / 8)) for i in range(9)], 16, 'ojo', q @ Matrix.Translation(cen_ + V((0, 0, -.045)))), mano)

quitar(cuerpo, lambda p: p.z > ZN + .02 or ZR + .12 < p.z < ZC - .03 and abs(p.x) < .3)
terminar(()); ver_prueba()
