# Viste a Merlín: túnica estrellada, esclavina, sombrero de pico, barba larga y báculo de cristal. Todo es geometría propia.
from sastre import *
BLANCO = (.60, .59, .57)
material('noche', 'tela', (.010, .016, .085), (.024, .040, .19), estrellas=(.55, .58, .68)); material('plata', 'metal', (.42, .44, .48), (.72, .74, .78)); material('gris', 'tela', (.22, .23, .28), (.40, .42, .48))
material('cristal', 'laca', (.10, .40, .85), (.45, .80, 1)); material('raiz', 'madera', (0, 0, 0), (.23, .12, .055))
ACABADO['piel'] = dict(valor=.86); ACABADO['pelo'] = (1.35, 1.33, 1.28); ACABADO['cejas'] = (3, 3, 3)

prenda('tunica', 'noche', ZC - .02, ZN, .014, 1.3, (.070, .07), 10)
f = faldon('saya', 'noche', ZT + .01, .045, .190, 17, .022, .016)
pesar(tubo('saya_r', [f(i / 150, 1) for i in range(150)], .008, 'plata'), largo)
def estola(u, v):  # sigue los pliegues de la saya, un poco por delante
    p = f((u - .5) * .080 % 1, v); return p + V((p.x, p.y, 0)).normalized() * .012
pesar(rejilla('estola', estola, 14, 26, 'gris'), tronco)
for u in (0, 1): pesar(tubo('estola_r', [estola(u, k / 26) for k in range(27)], .005, 'plata', False), tronco)
def pecho(u, v):
    x = mezcla(-.055, .055, u); z = mezcla(ZH + .02, ZT, v); k = arbT.ray_cast(V((x, -.6, z)), V((0, 1, 0))); return V((x, (k[0].y if k[0] else -.1) - .026, z))
o = rejilla('estola_p', pecho, 6, 14, 'gris'); grosor(o, .003); pesar(o, rigido)
banda('cinto', 'cuero', ZT + .025, ZT - .020, .040, ribete='plata')
for l in 'lr':
    # mangas anchas que cuelgan por debajo de la muñeca
    e, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - e).normalized(); ab = (V((0, 0, -1)) + d * d.z).normalized(); la = d.cross(ab)
    def manga(u, v, e=e, m=m, d=d, ab=ab, la=la):
        a = 2 * math.pi * u; r = mezcla(.060, .105, v ** 1.4); c = e.lerp(m, mezcla(-.20, 1.04, v)); return c + la * r * math.sin(a) + ab * (r * math.cos(a) * (1 + .75 * v * v * (math.cos(a) > 0))) + d * .05 * v * math.cos(a)
    w = lambda p, l=l, e=e, d=d: {'lowerarm_' + l: (q_ := paso(-.05, .05, (p - e).dot(d))), 'upperarm_' + l: 1 - q_}
    pesar(rejilla('manga_' + l, manga, 36, 12, 'noche', True), w); pesar(tubo('manga_r' + l, [manga(i / 36, 1) for i in range(36)], .008, 'plata'), w)
    escarpe(l, 'cuero', 0)
capa([arbol, *superficie('tunica')], lambda a: talle(a, ZC) + .04, ZH - 1.53, 1.02, .22, 'noche')
collar('esclavina', 'noche', .075, .235, .026, .02, 'plata', sobre=superficie('tunica'))
for s in (1, -1):
    k = arbol.ray_cast(V((s * .085, -.6, ZH - .030)), V((0, 1, 0))); c = (k[0] or V((s * .085, -.12, ZH))) + V((0, -.036, 0))
    esfera('broche', c, .026, 'plata', rigido, (1, .4, 1)); esfera('zafiro', c + V((0, -.008, 0)), .015, 'cristal', rigido, (1, .6, 1))

barba(BLANCO, lambda p: .10 + .26 * paso(.075, .0, abs(p.x)) * (p.z < ZO - .085), 5, .0075, .0)
# --- sombrero: ala ancha y pico doblado hacia atrás
cs = V((0, CR.y + .004, ZO + .062))
def sombrero(u, v):
    a = 2 * math.pi * u; A = V((math.sin(a), -math.cos(a), 0))
    if v < .3:
        t = v / .3; r = mezcla(.235, 1, t); k = 1 - t; return cs + V((A.x * (CX + .016 + .125 * k), A.y * (CY + .016 + .125 * k), -.022 * k * k + .014 * k * math.sin(2 * a + 1)))
    t = (v - .3) / .7; r = (1 - t) ** .85; dob = V((.05 * t * t, .20 * t ** 2.6, .43 * t - .10 * t ** 4)); ar = 1 + .05 * math.sin(t * 22) * t * (1 - t) * 4
    return cs + V((A.x * (CX + .016) * r * ar, A.y * (CY + .016) * r * ar, 0)) + dob
o = rejilla('sombrero', sombrero, 56, 40, 'noche', True); pesar(o, cabeza)
pesar(tubo('ala', [sombrero(i / 56, 0) for i in range(56)], .006, 'plata'), cabeza)
cinta('banda', 'gris', ZO + .082, .034, .021, 'plata'); esfera('gema', V((0, CR.y - CY - .028, ZO + .084)), .020, 'cristal', cabeza, (1, .5, 1.1))

# --- báculo de raíz con el cristal entre las garras
q = agarre('r'); mano = lambda p: {'hand_r': 1}
eje = [q @ V((.008 * math.sin(z * 9), .008 * math.cos(z * 7), z)) for z in [-1.13 + 1.75 * i / 40 for i in range(41)]]
pesar(tubo('baculo', eje, .017, 'raiz', False, 8, [.013 + .007 * i / 40 + .003 * math.sin(i * 1.3) for i in range(41)]), mano)
for k in range(4):
    a = math.pi * k / 2 + .4; l = [q @ V((math.cos(a + t) * .068 * math.sin(math.pi * min(1, t * .86 + .08)), math.sin(a + t) * .068 * math.sin(math.pi * min(1, t * .86 + .08)), .60 + .25 * t)) for t in [i / 12 for i in range(13)]]
    pesar(tubo('garra', l, .01, 'raiz', False, 6, [.013 - .010 * i / 12 for i in range(13)]), mano)
o = torno('cristal', [(0, -.080), (.034, -.030), (.030, .040), (0, .095)], 6, 'cristal', q @ Matrix.Translation((0, 0, .72)))
for p in o.data.polygons: p.use_smooth = False
pesar(o, mano)

quitar(cuerpo, lambda p: p.z < ZN + .01 and por_brazo(p) < 1.75 or p.z > ZO + .085)
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['Hair'].data); cortar(bm, lambda p: p.z - (ZO + .066)); bm.to_mesh(bpy.data.objects['Hair'].data); bm.free()
terminar(); ver_prueba()
