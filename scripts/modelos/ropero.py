# Ropero: prendas, cascos, armas y escudos completos para vestir a un personaje en unas pocas líneas. Todo es geometría propia.
import sastre, formas
from PIL import Image, ImageDraw
from sastre import *
# tipo, color oscuro y color claro de los materiales más usados
PALETA = {
    'oro': ('metal', (.58, .33, .09), (.86, .58, .20)), 'laton': ('metal', (.40, .24, .09), (.66, .46, .20)), 'cobre': ('metal', (.36, .17, .06), (.62, .35, .13)), 'plata': ('metal', (.36, .38, .43), (.66, .69, .75)),
    'hierro': ('metal', (.13, .14, .16), (.32, .33, .36)), 'placa': ('metal', (.28, .30, .33), (.52, .55, .59)), 'hoja': ('metal', (.45, .46, .48), (.74, .75, .77)), 'bronce_o': ('metal', (.16, .085, .035), (.34, .20, .085)),
    'rojo': ('tela', (.20, .010, .012), (.40, .026, .024)), 'granate': ('tela', (.085, .010, .014), (.18, .022, .028)), 'azul': ('tela', (.010, .022, .115), (.024, .060, .27)), 'marino': ('tela', (.010, .016, .040), (.028, .042, .092)),
    'celeste': ('tela', (.08, .20, .32), (.18, .38, .52)), 'verde': ('tela', (.010, .055, .024), (.030, .13, .055)), 'oliva': ('tela', (.055, .060, .022), (.13, .13, .055)), 'morado': ('tela', (.060, .012, .10), (.14, .032, .21)),
    'negro': ('tela', (.012, .011, .013), (.036, .033, .037)), 'gris': ('tela', (.085, .085, .090), (.18, .18, .19)), 'blanco': ('tela', (.50, .48, .44), (.80, .78, .73)), 'lino': ('tela', (.38, .32, .23), (.64, .56, .43)),
    'pardo': ('tela', (.060, .036, .022), (.14, .088, .054)), 'ocre': ('tela', (.26, .13, .025), (.50, .28, .070)), 'dorado': ('tela', (.42, .23, .045), (.72, .46, .13)), 'naranja': ('tela', (.32, .075, .012), (.60, .17, .035)),
    'cuero_c': ('cuero', (.060, .026, .014), (.19, .085, .040)), 'cuero_n': ('cuero', (.014, .010, .009), (.050, .036, .028)), 'cuero_r': ('cuero', (.10, .014, .010), (.24, .040, .026)), 'cuero_b': ('cuero', (.30, .24, .17), (.60, .51, .39)),
    'laca_r': ('laca', (.16, .008, .007), (.36, .022, .014)), 'laca_n': ('laca', (.008, .008, .011), (.030, .028, .036)), 'laca_a': ('laca', (.010, .025, .15), (.022, .060, .32)), 'laca_v': ('laca', (.006, .070, .032), (.014, .15, .070)), 'laca_t': ('laca', (.010, .11, .095), (.020, .24, .19)),
    'marfil': ('laca', (.50, .42, .28), (.72, .63, .45)), 'obsidiana': ('laca', (.004, .004, .006), (.02, .02, .026)), 'luz': ('laca', (1, .55, .10), (1, .82, .35)),
    'caqui': ('tela', (.16, .11, .055), (.32, .235, .125)), 'verde_o': ('tela', (.040, .046, .020), (.095, .105, .048)), 'acero_a': ('metal', (.20, .21, .24), (.46, .48, .53)), 'esmeralda': ('tela', (.012, .12, .070), (.040, .28, .17)), 'turquesa': ('tela', (.008, .10, .13), (.024, .25, .30)), 'aguamar': ('laca', (.02, .42, .40), (.06, .80, .74)),
    'pelo_n': ('pelo', (.005, .004, .004), (.026, .020, .018)), 'pelo_c': ('pelo', (.055, .026, .012), (.15, .080, .040)), 'pelo_r': ('pelo', (.24, .055, .014), (.50, .15, .045)), 'pelo_b': ('pelo', (.36, .22, .08), (.72, .50, .22)), 'pelo_g': ('pelo', (.30, .29, .27), (.62, .60, .56)),
}
class Paleta(dict):
    def __missing__(s, n): material(n, *PALETA[n]); return s[n]
sastre.MATS = formas.MATS = Paleta(sastre.MATS)

# --- ayudas
def tramo(l, t): t = max(0, min(.99999, t)) * (len(l) - 1); i = int(t); return mezcla(l[i], l[i + 1], t - i)
def suave(l, n, cierra=False):
    for _ in range(n): l = [(l[i - 1 if i or cierra else 0] + l[i] * 2 + l[(i + 1) % len(l) if cierra else min(len(l) - 1, i + 1)]) / 4 for i in range(len(l))]
    return l
def en(*huesos): return lambda p: {h: 1 / len(huesos) for h in huesos}
def rodilla(l): return en('thigh_' + l, 'calf_' + l)
def ante(sup, x, z, sep, cara=-1):
    """Punto a sep metros por delante (o por detrás, con cara=1) de una prenda."""
    k = sup.ray_cast(V((x, cara * .7, z)), V((0, -cara, 0))); return V((x, (k[0].y if k[0] else cara * .12) + cara * sep, z))
def medalla(p, d, r, mat, peso, gema=None):
    q = mira(p, d); pesar(torno('medalla', [(0, .5 * r), (.4 * r, .45 * r), (.55 * r, .22 * r), (.78 * r, .38 * r), (.95 * r, .2 * r), (r, 0)], 22, mat, q), peso)
    if gema: esfera('gema', q @ V((0, 0, .5 * r)), .36 * r, gema, peso)
def correa(mat, sup, x0, z0, x1, z1, ancho=.045, sep=.012, detras=True):
    """Correa plana cruzada sobre el pecho y la espalda."""
    for cara in (-1, 1)[:1 + detras]:
        d = V((x1 - x0, 0, z1 - z0)).normalized(); lat = V((d.z, 0, -d.x)) * ancho; F = []
        for u in (-.5, -.25, 0, .25, .5):
            P = [ante(sup, mezcla(x0, x1, i / 24) + lat.x * u, mezcla(z0, z1, i / 24) + lat.z * u, sep, cara) for i in range(25)]
            for _ in range(3): P = [(P[max(0, i - 1)] + P[i] * 2 + P[min(24, i + 1)]) / 4 for i in range(25)]
            F.append(P)
        o = rejilla('correa', lambda u, v: F[round(u * 4)][round(v * 24)], 4, 24, mat); grosor(o, .005); pesar(o, rigido)
def pelaje(nombre, puntos, color, largo_, peso, ancho=.0062, caida=.012, var=.5):
    """Piel de animal: puntos = [(p, dirección)]."""
    pesar(mechones(nombre, [(p, d, random.uniform(.75, 1.25) * largo_) for p, d in puntos], color, ancho, caida, var), peso)
def manto_piel(color, r1=.20, largo_=.062, n=1700, sobre=(), mat='cuero_c', sep=.030):
    g, w = collar('manto', mat, .082, r1, sep, .0, sobre=sobre); r = []
    for i in range(n):
        u, v = random.random(), random.random() ** .8; p = g(u, v); c = V((p.x, p.y + .018, 0)).normalized(); r.append((p, c * .8 + V((random.uniform(-.3, .3), 0, -1.3 if v > .3 else -.4))))
    pelaje('manto', r, color, largo_, w); return g, w
def capote(mat, sobre=(), ex=1., sep=.04): capa([arbol, *superficie(*sobre)], lambda a: talle(a, ZC) + sep, ZH - 1.53, ex, .015, mat)
def broches(mat, x=.115, z=-.03, r=.030, sobre=None, gema=None):
    for s in (1, -1): medalla(ante(sobre or arbol, s * x, ZH + z, .030), (0, -1, .3), r, mat, rigido, gema)
def lazo_cinto(mat, hebilla='oro', z=0, sep=.040, r=.034):
    banda('cinto', mat, ZT + .022 + z, ZT - .024 + z, sep, .004); medalla(cen(0, talle(0, ZT) + sep + .008, ZT + z), (0, -1, 0), r, hebilla, tronco)

# --- torso y faldas
def musculada(mat, ribete='oro', bajo=.055): prenda('coraza', mat, ZT - bajo, ZN - .035, .022, -.06, (.105, .13), 3, lambda c, n: -.004 * math.exp(-(c.x / .02) ** 2) if c.y < 0 else 0, ribete)
def pteruges(mat='cuero_b', ribete='oro', z=.20, sep=.036, lenguas='cobre', hombros=True):
    for g in range(-168, 192, 24): colgante(f'ptergo{g}', mat, g, 10.5, ZT - .045, ZR + z, 1, sep, ribete, .060)
    if lenguas:
        for g in range(-160, 200, 40): colgante(f'lengua{g}', lenguas, g, 17, ZT - .035, ZT - .115, 1, sep + .008, ribete, .018)
    if hombros:
        for l in 'lr': hombrera('pteruge', mat, l, 1.2, .17, 2, .030, ribete)
def escarcelas(mat, ribete='oro', gs=(28, -28, 82, -82, 180), filas=5, z=.10, sep=.036, ancho=25, abre=.085, salto=.009):
    for g in gs: colgante(f'faldar{g}', mat, g, ancho if abs(g) < 180 else 34, ZT - .03, ZR + z, filas, sep, ribete, abre, salto)
def solapas(mat, sup, z1, r=.013, x=.075):
    """Cuello cruzado de quimono o de túnica oriental: del cuello a la cintura, un lado sobre el otro."""
    for s in (-1, 1):
        l = [ante(sup, s * mezcla(x, -x * .9, t ** 1.25), mezcla(ZN + .005, z1, t), .010 + .006 * (s > 0)) for t in [i / 16 for i in range(17)]]
        l = [V((0, .078, ZN + .026)), V((s * .050, .062, ZN + .026)), V((s * (x + .003), .030, ZN + .020)), V((s * (x + .006), -.010, ZN + .020))] + l; pesar(tubo('solapa', l, r, mat, False, 8), rigido)
def mangas(mat, t0=.05, abre=.075, ribete=None, sep=.018, t1=.86):
    """Mangas anchas que se abren hacia la muñeca."""
    for l in 'lr': aro('manga', l, 'lowerarm', 'hand', t0, t1, sep, mat, ribete, abre)
def casaca(mat, forro, oro='oro', camisa='blanco', largo_=-.20, vuelo=.17, abre=24, vueltas=None):
    """Casaca abierta del siglo XVIII con galones, botones y vueltas en las mangas."""
    prenda('camisa', camisa, ZC, ZN - .01, .009, 1.90, (.070, .085), 6)
    o = prenda('jubon', mat, ZC - .01, ZN + .015, .024, 1.62, (.074, .06), 7, None, oro); teñir(o, forro, lambda p: p.y < 0 and abs(p.x) < .052 + .10 * max(0, p.z - ZT) and p.z < ZN - .06); teñir(o, camisa, lambda p: p.y < 0 and abs(p.x) < .036 and p.z > ZH - .11)
    f = faldon('faldones', mat, ZT + .02, ZR + largo_, vuelo, 10, .018, .026, (0, abre)); pesar(tubo('galon', [f(0, i / 24) for i in range(25)] + [f(i / 90, 1) for i in range(1, 90)] + [f(1, 1 - i / 24) for i in range(25)], .008, oro, False), tronco)
    sup = superficie('jubon')[0]
    for s in (1, -1):
        for i in range(6): esfera('boton', ante(sup, s * (.085 + .012 * i), mezcla(ZT + .08, ZH - .06, i / 5), .006), .012, oro, rigido, (1, .5, 1))
    for l in 'lr': aro('vuelta', l, 'lowerarm', 'hand', .45, .80, .024, vueltas or forro, oro, .014); aro('puno', l, 'lowerarm', 'hand', .80, 1.02, .012, camisa, None, .020)
    return sup
def coleto(mat, forro='rojo', acuchillado=True, oro='oro'):
    """Jubón y calzas abombadas del siglo XVI."""
    prenda('medias', 'negro', .10, ZC + .02, .006); prenda('jubon', mat, ZC, ZN + .012, .020, 1.92, (.070, .055), 8, None, oro)
    for l in 'lr':
        aro('greguesco', l, 'thigh', 'calf', .12, .80, .050, mat, oro, -.012); aro('hombro', l, 'upperarm', 'lowerarm', .02, .50, .030, mat, oro, -.006)
        if acuchillado:
            h, c = H['thigh_' + l], H['calf_' + l]; d = (c - h).normalized()
            for i in range(12):
                a = math.pi * i / 6; n = V((math.cos(a), math.sin(a), 0)); P = []
                for k in range(9):
                    q = h.lerp(c, .16 + .60 * k / 8); r = arbol.ray_cast(q, n); P.append(q + n * ((r[3] if r[0] else .08) + .056 - .012 * k / 8))
                pesar(tubo('cuchillada', P, .008, forro, False, 5, [.002 + .009 * math.sin(math.pi * k / 8) for k in range(9)]), en('thigh_' + l))
def gorguera(mat='blanco', r=.125, z=.012, alto=.018):
    f = lambda u, v: V(((.062 + (r - .062) * v) * math.sin(2 * math.pi * u), -.012 - (.062 + (r - .062) * v) * math.cos(2 * math.pi * u), ZN + z + .030 + alto * v * math.sin(2 * math.pi * u * 26)))
    o = rejilla('gorguera', f, 208, 4, mat, True); grosor(o, .004); pesar(o, en('neck_01'))

# --- brazos y piernas
def brazales(mat, ribete='oro', t0=.28, t1=.95, sep=.012, abre=0):
    for l in 'lr': aro('brazal', l, 'lowerarm', 'hand', t0, t1, sep, mat, ribete, abre)
def pulseras(mat, ribete=None, t0=.48, t1=.62):
    for l in 'lr': aro('pulsera', l, 'upperarm', 'lowerarm', t0, t1, .007, mat, ribete)
def grebas(mat, ribete='oro', t0=.08, t1=.90, sep=.013, rodilleras=True, pie='sandalia'):
    for l in 'lr':
        aro('greba', l, 'calf', 'foot', t0, t1, sep, mat, ribete); sandalia(l) if pie == 'sandalia' else escarpe(l, pie, .05 if pie == mat else 0)
        if rodilleras: cupula('rodillera_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.058, .068, .052), 1.4, mat, rodilla(l))
def botas(mat='cuero_c', t0=.16, ribete=None, sep=.018, campana=None):
    for l in 'lr':
        escarpe(l, mat, 0); aro('bota', l, 'calf', 'foot', t0, 1.02, sep, mat, ribete)
        if campana: aro('campana', l, 'calf', 'foot', t0 + .08, t0 - .20, sep + .004, mat, campana, .030)
def polainas(mat, color, n=130, largo_=.055):
    """Piel atada bajo la rodilla."""
    for l in 'lr':
        k, t = H['calf_' + l], H['foot_' + l]; r = []
        for i in range(n):
            a = random.uniform(0, 2 * math.pi); q = k.lerp(t, random.uniform(.17, .55)); d = V((math.cos(a), math.sin(a), 0)); h = arbol.ray_cast(q, d); r.append((q + d * ((h[3] if h[0] else .06) + .012), d * .6 + V((0, 0, -1))))
        pelaje('polaina' + l, r, color, largo_, en('calf_' + l), .0075, 0)
def arnes(mat, ribete='oro', quijote=True):
    """Placas en brazos y piernas."""
    for l in 'lr':
        s = 1 if l == 'l' else -1; h = H['upperarm_' + l]
        hombrera('guardabrazo', mat, l, 1.3, .18, 3, .040, ribete, .013); cupula('hombro_' + l, h + V((s * .012, 0, .016)), V((s * .7, 0, .75)), (.084, .088, .066), 1.45, mat, lambda p, l=l: {'upperarm_' + l: .6, 'clavicle_' + l: .4})
        aro('brazal', l, 'lowerarm', 'hand', .10, .92, .016, mat, ribete, .006); cupula('codal_' + l, H['lowerarm_' + l] + V((0, .012, 0)), V((s * .3, 1, 0)), (.055, .060, .050), 1.5, mat, en('upperarm_' + l, 'lowerarm_' + l))
        if quijote: aro('quijote', l, 'thigh', 'calf', .30, .92, .014, mat, ribete)
        aro('greba', l, 'calf', 'foot', .10, .98, .015, mat, ribete); escarpe(l, mat); cupula('rodillera_' + l, H['calf_' + l] + V((0, -.022, 0)), V((0, -1, 0)), (.064, .072, .056), 1.45, mat, rodilla(l))

# --- cabeza
def casco(mat, frente=.050, lado=-.060, nuca=-.105, ang=60, sep=.024, ribete=None, abre=0, nombre='casco', cara=None):
    """Cúpula con el borde a tres alturas respecto a los ojos: frente, mejillas y nuca. cara=(ángulo, altura) baja además unas carrilleras."""
    def borde(g):
        g = abs(g); z = mezcla(frente, lado, paso(ang - 8, ang + 8, g)); z = mezcla(z, nuca, paso(110, 150, g))
        return ZO + (min(z, cara[1]) if cara and ang - 6 < g < cara[0] else z)
    f = concha(nombre, mat, borde, sep, abre)
    if ribete: pesar(tubo(nombre + '_r', [f(i / 96, 1) for i in range(96)], .005, ribete), cabeza)
    return f
def penacho(color, alto=.10, sep=.026, de=-48, a=125, riel='oro', transversal=False, n=1500, ancho=.0075):
    """Cresta de crin a lo largo del casco o de lado a lado."""
    def c(g, h):
        r = V((0, math.sin(math.radians(g)), math.cos(math.radians(g)))); r = V((r.y, 0, r.z)) if transversal else r; return V((r.x * (CX + h), CR.y + r.y * (CY + h), CR.z + r.z * (CZ + h))), r
    if transversal: de, a = -72, 72
    if riel: pesar(tubo('riel', [c(mezcla(de, a, i / 24), sep + .004)[0] for i in range(25)], .010, riel, False, 8), cabeza)
    r = []
    for i in range(n):
        g = random.uniform(de, a); p, d = c(g, sep + .008); x = random.uniform(-.011, .011); lat = V((0, x, 0)) if transversal else V((x, 0, 0)); r.append((p + lat, d + lat * 6 + V((0, .12, 0)) * (not transversal)))
    pelaje('cresta', r, color, alto, cabeza, ancho, .0, .3)
def cuernos(mat, largo_=.20, alto=.10, r=.021, z=.075, puntas=True, atras=.0):
    for s in (1, -1):
        P = [V((s * (CX + .012 + largo_ * .55 * math.sin(t * 1.5)), CR.y - .010 + atras * t, ZO + z + alto * t + largo_ * .55 * t ** 2)) for t in [i / 14 for i in range(15)]]
        pesar(tubo('cuerno', P, r, mat, False, 10, [r * (1 - (i / 14) ** 1.6) + .0015 for i in range(15)]), cabeza); pesar(tubo('engaste', P[0:3], r * 1.15, 'oro', False, 10), cabeza) if puntas else 0
def aureola(mat, puntas=8, alto=.052, base_=.030, z=.066, sep=.020, gema=None, frente=.018, fino=5):
    """Corona de puntas."""
    def f(u, v):
        a = 2 * math.pi * u; pico = abs(math.cos(puntas * a / 2)) ** fino if puntas else 0; return V(((CX + sep + .010 * v) * math.sin(a), CR.y - (CY + sep + .010 * v) * math.cos(a), ZO + z + v * (base_ + alto * pico + frente * pico * math.exp(-(math.sin(a / 2) / .2) ** 2))))
    o = rejilla('corona', f, 96, 5, mat, True); grosor(o, .004); pesar(o, cabeza)
    for k in (0, base_ * .85): pesar(tubo('corona_r', [f(i / 96, 0) + V((0, 0, k)) for i in range(96)], .0045, mat), cabeza)
    if gema:
        for i in range(max(puntas, 6)): a = 2 * math.pi * i / max(puntas, 6); esfera('gema', V(((CX + sep + .005) * math.sin(a), CR.y - (CY + sep + .005) * math.cos(a), ZO + z + base_ * .45)), .008, gema, cabeza)
def laurel(mat='oro', z=.070, L=.048, n=14):
    cinta('corona', mat, ZO + z, .007, .012)
    for s in (1, -1):
        for i in range(n):
            a = math.radians(s * (6 + 11 * i)); b = V(((CX + .012) * math.sin(a), CR.y - (CY + .012) * math.cos(a), ZO + z)); tg = V((-s * math.cos(a) * .9, -s * math.sin(a) * .9, 0))
            for k in (1, -1):
                d = (tg + V((math.sin(a) * .16, -math.cos(a) * .16, .55 * k + .22))).normalized(); lat = d.cross(V((math.sin(a), -math.cos(a), 0))).normalized()
                pesar(rejilla('hoja_l', lambda u, v, b=b, d=d, lat=lat: b + d * L * v + lat * (u * 2 - 1) * (.012 * math.sin(math.pi * min(1, v + .04)) + .0005), 2, 4, mat), cabeza)
def abanico(filas, abre=78, z=.35, incl=.42):
    """Tocado de plumas en abanico: filas = [(cuántas, color, largo, ancho, y)]."""
    for j, (n, color, L, ancho, y) in enumerate(filas):
        r = []
        for i in range(n):
            a = math.radians(-abre + 2 * abre * (i + .5 * (1 + j % 2) - .25) / n)
            for k in range(3): r.append((V((math.sin(a) * .08, y + .004 * k, CR.z + CZ * z + math.cos(a) * .080)), V((math.sin(a) + .03 * (k - 1), incl, math.cos(a) + .03 * (k - 1))), L * (1 - .22 * abs(math.sin(a)))))
        pesar(mechones(f'plumas{j}', r, color, ancho, .02, .15), cabeza)
def ala(mat, ancho=.10, alza=lambda a: 0, ribete=None, sep=.026, z=.056):
    """Ala de sombrero; alza(ángulo) levanta el borde."""
    def f(u, v): a = 2 * math.pi * u; k = alza(a); r = sep + ancho * v * (1 - .55 * min(1, k / .10)); return V(((CX + r) * math.sin(a), CR.y - (CY + r) * math.cos(a), ZO + z + .004 + k * v ** 1.3))
    o = rejilla('ala', f, 96, 6, mat, True); grosor(o, .006); pesar(o, cabeza)
    if ribete: pesar(tubo('ala_r', [f(i / 96, 1) for i in range(96)], .007, ribete), cabeza)
def sombrero(mat, copa=.055, ala_=.10, alza=lambda a: 0, ribete=None, toquilla=None, alto=0, sep=.026, z=.056):
    concha('copa', mat, lambda g: ZO + z, sep + alto); ala(mat, ala_, alza, ribete, sep, z)
    if toquilla: cinta('toquilla', toquilla, ZO + z + .018, .020, sep + alto + .006)
def cuello_(p): k = paso(ZH - .08, ZO - .08, p.z); return {'head': k, 'spine_03': 1 - k}
def trenza(mat, p0, p1, r=.016, comba=(0, -.02, 0), anilla='oro', peso=cuello_, n=24):
    P = [p0.lerp(p1, i / n) + V(comba) * math.sin(math.pi * i / n) for i in range(n + 1)]; pesar(tubo('trenza', P, r, mat, False, 8, [r * (1 + .24 * math.sin(i * 1.9) - .30 * i / n) for i in range(n + 1)]), peso)
    if anilla: pesar(tubo('anilla', [P[n - 2] + V((0, 0, .012)), P[n - 2], P[n - 2] - V((0, 0, .012))], r * 1.15, anilla, False, 10), peso)
def trenzas(mat, largo_=.24, r=.017, anilla='oro'):
    for s in (1, -1): trenza(mat, V((s * (CX + .002), CR.y - .045, ZO - .02)), V((s * (CX + .030), CR.y - .105, ZH - largo_ + .04)), r, (s * .012, -.015, 0), anilla)
def moño(mat, z=.03, y=.02, r=.042, palillo='oro', cinta_=None):
    c = V((0, CR.y + y, CR.z + CZ + z)); esfera('moño', c, r, mat, cabeza, (1, 1, .8)); esfera('moño_b', c - V((0, 0, r * .6)), r * .7, mat, cabeza)
    if palillo: pesar(tubo('palillo', [c + V((x, 0, 0)) for x in (-.085, 0, .085)], .005, palillo, False, 6), cabeza)
    if cinta_: pesar(torno('lazo_m', [(r * .75, -.010), (r * .82, 0), (r * .75, .010)], 16, cinta_, Matrix.Translation(c - V((0, 0, r * .55)))), cabeza)
def melena(color, largo_=.30, n=2200, sep=.006, hueco=62, ancho=.007, vuelo=.10, tope=.02):
    """Pelo largo suelto: nace del cráneo y cae por detrás y por los lados. hueco es el semiángulo de la cara que queda libre."""
    r = []
    for i in range(n):
        g = random.uniform(hueco, 360 - hueco); a = math.radians(g); f = random.uniform(.05, 1.5); k = math.sin(f); p = V((k * (CX + sep) * math.sin(a), CR.y - k * (CY + sep) * math.cos(a), max(ZO - .03, CR.z + (CZ + sep) * math.cos(f))))
        r.append((p, V((math.sin(a) * vuelo * 3 * k, -math.cos(a) * vuelo * 3 * k + .10, -1 + .9 * (1 - k)))))
    pesar(mechones('melena', [(p, d, largo_ * random.uniform(.7, 1.1)) for p, d in r], color, ancho, .05, .35), cuello_)
    concha('casquete', tinte_pelo(color), lambda g: ZO + (.058 if abs(g) < hueco - 12 else mezcla(.058, -.060, paso(hueco - 12, hueco + 12, abs(g)))), sep)
def melena_lisa(color, zp, grueso=.008, onda=.0025, puntas=.022, cara=(1.05, 1.40), frente=(.034, .005), peso=cabeza, mete=.10):
    """Pelo liso modelado sobre el cráneo: un casquete ceñido que cae en mechones hasta la altura zp. cara = ángulos entre los que deja libre el rostro; frente = altura del flequillo sobre los ojos y lo que se separa de la piel."""
    piel = arbol; cima = piel.ray_cast(V((0, CR.y, 3)), V((0, 0, -1)))[0].z; ZE = cima - .105  # ecuador del cráneo
    C = V((0, (piel.ray_cast(V((0, -1, ZE + .05)), V((0, 1, 0)))[0].y + piel.ray_cast(V((0, 1, ZE + .05)), V((0, -1, 0)))[0].y) / 2, ZE)); NU, NV, NC = 96, 28, 12
    def radio_(d): h = piel.ray_cast(C, d); return min(.125, (h[0] - C).length) if h[0] else .1
    R = [[radio_(V((math.sin(2 * math.pi * u / NU) * math.cos(e), -math.cos(2 * math.pi * u / NU) * math.cos(e), math.sin(e)))) for u in range(NU)] for e in [math.pi / 2 * (1 - k / NC) for k in range(NC + 1)]]
    R = [[sum(f[(u + k) % NU] for k in (-2, -1, 0, 1, 2)) / 5 for u in range(NU)] for f in R]  # las orejas no hacen bulto
    mech = lambda u: math.sin(u * 2.399) * .5 + math.sin(u * .9 + 1.3) * .5  # cada columna es un mechón, con su largo
    def flanco(u): a = 2 * math.pi * u / NU; return paso(*cara, abs(math.atan2(math.sin(a), math.cos(a))))  # 0 en la cara, 1 a los lados y detrás
    def columna(u, t, extra):
        a = 2 * math.pi * u / NU; da = abs(math.atan2(math.sin(a), math.cos(a))); k = flanco(u); mejilla = k * (1 - paso(1.6, 2.2, da))
        p = C + V((math.sin(a), -math.cos(a), 0)) * (R[NC][u] + grueso + extra * k + onda * 1.2 * (u % 3 - 1) * t) * (1 - (mete + mete * 1.4 * mejilla) * t * k)
        p.z = ZE + (zp + puntas * mech(u) - ZE) * k * t; return p
    def falta(u):  # cuánto hay que abrir la caída para que no toque orejas ni cuello
        m = 0.
        for i in range(1, 17):
            p = columna(u, i / 16, 0.); q, n, _, d = piel.find_nearest(p); m = max(m, d + .010 if (p - q).dot(n) < 0 else .010 - d)
        return min(.04, max(0., m))
    EX = [falta(u) for u in range(NU)]
    for _ in range(2): EX = [max(EX[(u + k) % NU] for k in (-1, 0, 1)) for u in range(NU)]
    for _ in range(3): EX = [sum(EX[(u + k) % NU] for k in (-1, 0, 1)) / 3 for u in range(NU)]
    def pelo(uu, vv):
        u = round(uu * NU) % NU; iv = round(vv * NV); a = 2 * math.pi * u / NU; k = flanco(u)
        if iv <= NC:
            e = math.pi / 2 * (1 - iv / NC); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
            p = C + d * (R[iv][u] + grueso + onda * (u % 2 * 2 - 1) * paso(2, 6, iv) + EX[u] * k * (lambda x: x * x * (3 - 2 * x))(max(0., (iv - 4) / (NC - 4))))
        else: p = columna(u, (iv - NC) / (NV - NC), EX[u])
        zf = ZO + frente[0]  # flequillo recto sobre las cejas, pegado a la frente
        if p.z < zf and k < 1: q, n = piel.find_nearest(V((p.x, p.y, zf)))[:2]; p = p.lerp(q + n * frente[1], 1 - k)
        return p
    return pesar(rejilla('melena', pelo, NU, NV, tinte_pelo(color), True), peso)
def mechon(nombre, l, r, peso, color, veta=.12, afila=.55, lados=6):
    """Mechón con cuerpo que sigue la línea l y acaba en punta desde afila, con el color en los vértices."""
    N = len(l) - 1; o = tubo('crin_' + nombre, l, r, 'crin', False, lados, [r * (.45 + .55 * paso(0, .25, i / N)) * (1 - .92 * paso(afila, 1, i / N)) for i in range(N + 1)]); pesar(o, peso)
    ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); tono = random.uniform(.82, 1.08)
    for i, c in enumerate(ca.data): k = tono * (.62 + .38 * paso(0, .35, i // lados / N)) * (1 - veta + veta * (i % 2)); c.color = (*(x * k for x in color), 1)
def fuera_de(p, sep):
    c, n = arbol.find_nearest(p)[:2]; return c + n * sep if (p - c).dot(n) < sep and (p - c).length < .12 else p
def barba_ondas(color, corto=.055, punta=.115, medio=.055, guia=.046, r_guia=.0078, veta=.12, fino=1):
    """Barba y bigote de mechones con cuerpo, ondulados. punta es lo que alarga el centro, guia lo que se abre el bigote y fino, por debajo de 1, da mechones más finos y juntos."""
    caras = [(p.center.copy(), p.normal.copy()) for p in base.polygons if p.center.y < CR.y + .005 and p.normal.y < .30 and abs(p.center.x) < .085 and -.140 < p.center.z - ZO < -.030]
    random.shuffle(caras); raices = []; K, KB = round(10 * fino), round(9 * fino)
    for c, n in caras:
        x, z = abs(c.x), c.z - ZO
        if z > (-.066 if x < .044 else -.030 - .4 * (.085 - x)) or x < .028 and -.098 < z < -.066 or fino < 1 and x > .028 and z < -.112 and n.z > -.3: continue  # corta, dejaría mechones sueltos en el cuello
        if all((c - a).length > .0135 * fino for a, _ in raices): raices.append((c, n))
    for c, n in raices:
        x = abs(c.x); L = corto + punta * math.exp(-(x / .045) ** 2) * paso(-.085, -.125, c.z - ZO) + medio * paso(-.05, -.11, c.z - ZO); fase = random.uniform(0, 6.28); l = []; s = math.copysign(1, c.x)
        for k in range(K + 1):
            t = k / K; p = c - n * .004 + n * .026 * fino * math.sin(math.pi * min(1, t * .75)) + V((c.x * -.55 * t * t, -.012 * t, -L * t)) + V((1, .3, 0)) * .0095 * fino * math.sin(fase + 9 * t) * paso(0, .4, t); l.append(fuera_de(p, .004 * fino) if t > .15 else p)
        mechon('barba', l, (.0098 + .0040 * math.exp(-(x / .04) ** 2)) * fino, cabeza, color, veta)
    for s in (1, -1):  # bigote: tres mechones por lado, del surco de la nariz a la barba
        for i in range(round(4 / fino)):
            l = []
            for k in range(KB + 1):
                t = k / KB; x = s * (.004 + guia * t ** .85); z = ZO - .058 - .006 * fino * i - .050 * t ** 1.8; h_ = arbol.ray_cast(V((x, -.6, z)), V((0, 1, 0)))[0]; l.append(V((x, (h_.y if h_ else CR.y - CY) - .007 - .007 * math.sin(math.pi * t), z)))
            mechon('bigote', l, r_guia, cabeza, color, veta)
def tinte_pelo(color): n = 'pelo_x'; material(n, 'pelo', tuple(c * .55 for c in color), color); return n
def bigotes(color, largo_=.045, n=45, cae=-.75):
    pelaje('bigote', [(V((s * random.uniform(.006, .030), CR.y - CY + .002 + .008 * random.random(), ZO - .058)), V((s * .9, -.10, cae))) for s in (1, -1) for _ in range(n)], color, largo_, cabeza, .0045, 0)
def perilla(color, largo_=.06, n=80): pelaje('perilla', [(V((random.uniform(-.015, .015), CR.y - CY + .010, ZO - .108)), V((random.uniform(-.2, .2), -.15, -1))) for _ in range(n)], color, largo_, cabeza, .0045, 0)
def barba_corta(color, densidad=5): barba(color, lambda p: .022 + .20 * max(0, ZO - .090 - p.z), densidad, .0055)
def barba_larga(color, largo_=.10, densidad=5): barba(color, lambda p: .050 + 1.0 * max(0, ZO - .080 - p.z) + largo_ * math.exp(-(p.x / .035) ** 2) * (p.z < ZO - .09), densidad, .0080, .008)

# --- armas: van en el puño, con el eje z hacia el índice
def empuñar(l, mat='cuero', pomo='oro', de=-.075, a=.055, r=.016, rp=.024):
    q = agarre(l); tallo(q, 'puno', [(0, de), (r, de + .005), (r * .82, (de + a) / 2), (r, a - .005), (0, a)], mat, l)
    if pomo: esfera('pomo', q @ V((0, 0, de - .014)), rp, pomo, en('hand_' + l))
    return q
def espada(l='r', largo_=.80, ancho=.028, curva=0, guarda=('oro', .11), puno='cuero', pomo='oro', mat='hoja', de=-.075, forma=None, disco=None, cazoleta=None):
    q = empuñar(l, puno, pomo, de); m = en('hand_' + l)
    if disco: tallo(q, 'tsuba', [(0, .056), (.038, .057), (.040, .063), (.038, .068), (0, .069)], disco, l, 20)
    elif guarda: bloque('guarda', guarda[0], q @ Matrix.Translation((0, 0, .066)), (guarda[1], .026, .020), m, .006)
    if cazoleta: pesar(torno('cazoleta', [(.012, .050), (.040, .046), (.058, .058), (.060, .066), (.012, .064)], 22, cazoleta, q), m); pesar(tubo('lazo_g', [q @ V((-.060 * math.sin(math.pi * t) ** .7, 0, mezcla(.055, de, t))) for t in [i / 12 for i in range(13)]], .006, cazoleta, False, 6), m)
    filo(q, 'hoja_e', mat, l, .068, largo_, ancho, curva, .0065, forma or (lambda v: 1 - .25 * v if v < .85 else .79 * ((1 - v) / .15) ** .7)); return q
def asta(l='r', arriba=1.0, abajo=.95, mat='madera', anillas='oro', r=.0145):
    q = agarre(l); tallo(q, 'asta', [(0, -abajo), (r * .8, -abajo + .01), (r, -abajo + .05), (r, arriba), (0, arriba)], mat, l)
    for z in (-abajo + .04, -.12, .12, arriba - .05) if anillas else (): tallo(q, 'anilla', [(r, z - .022), (r + .005, z - .016), (r + .005, z + .016), (r, z + .022)], anillas, l)
    return q
def lanza(l='r', arriba=1.0, abajo=.95, hoja_=(.30, .036), mat='hoja', madera='madera', anillas='oro', borla=None):
    q = asta(l, arriba, abajo, madera, anillas); filo(q, 'moharra', mat, l, arriba - .02, arriba + hoja_[0], hoja_[1], grueso=.010, forma=lambda v: .35 + 2.6 * v if v < .25 else ((1 - v) / .75) ** .85)
    if borla: pesar(mechones('borla', [(q @ V((.014 * math.cos(a), .014 * math.sin(a), arriba - .03)), q.to_3x3() @ V((math.cos(a) * .5, math.sin(a) * .5, -1)), .13) for a in [random.uniform(0, 6.28) for _ in range(120)]], borla, .006), en('hand_' + l))
    return q
def hacha(l='r', z=.50, tam=.13, alto=.20, mat='hoja', mango='madera', doble=False, abajo=.30, pico=None, vara=None):
    q = agarre(l); m = en('hand_' + l); vara = vara or z + .06
    tallo(q, 'mango', [(0, -abajo), (.017, -abajo + .01), (.014, -abajo + .04), (.0145, vara), (0, vara)], mango, l); tallo(q, 'cubo', [(.014, z - .045), (.022, z - .04), (.022, z + .04), (.014, z + .045)], mat, l)
    for s in (1, -1)[:1 + doble]:
        def f(u, v, s=s): w = (u * 2 - 1); r = mezcla(.012, tam * (1 - .16 * w * w), v); return q @ V((s * r, 0, z + w * mezcla(.030, alto / 2, v ** 1.6)))
        o = rejilla('hoja_h', f, 14, 8, mat); grosor(o, .009); pesar(o, m)
        pesar(tubo('filo_h', [f(i / 14, 1) for i in range(15)], .005, 'hoja', False, 5), m)
    if pico: filo(q, 'pico', mat, l, vara - .01, vara + pico, .020, grueso=.008, forma=lambda v: (1 - v) ** .8)
    return q
def guja(l='r', arriba=.95, abajo=1.0, largo_=.42, ancho=.050, curva=-.10, mat='hoja', madera='madera', cuello='oro', borla=None, disco=None):
    """Hoja ancha y curva al final de un asta."""
    q = asta(l, arriba, abajo, madera, cuello); m = en('hand_' + l); tallo(q, 'cubo', [(.014, arriba - .05), (.028, arriba - .04), (.034, arriba), (.022, arriba + .03), (0, arriba + .03)], cuello, l)
    if disco: tallo(q, 'tsuba', [(0, arriba), (.042, arriba + .002), (.042, arriba + .010), (0, arriba + .012)], disco, l, 20)
    filo(q, 'hoja_g', mat, l, arriba + .01, arriba + largo_, ancho, curva, .0075, lambda v: .62 + .55 * v if v < .70 else 1.005 * ((1 - v) / .30) ** .75)
    if borla: pesar(mechones('borla', [(q @ V((.026 * math.cos(a), .026 * math.sin(a), arriba - .02)), q.to_3x3() @ V((math.cos(a) * .4, math.sin(a) * .4, -1)), .15) for a in [random.uniform(0, 6.28) for _ in range(140)]], borla, .006), m)
    return q
def maza(l='r', largo_=.50, mat='hierro', mango='cuero', r=.055, alas=6):
    q = agarre(l); m = en('hand_' + l); tallo(q, 'mango', [(0, -.14), (.018, -.135), (.014, 0), (.015, largo_), (0, largo_)], mango, l); tallo(q, 'cabeza_m', [(.016, largo_ - .04), (.030, largo_ - .02), (.030, largo_ + .10), (.014, largo_ + .13), (0, largo_ + .15)], mat, l)
    for i in range(alas): bloque('ala_m', mat, q @ Matrix.Rotation(2 * math.pi * i / alas, 4, 'Z') @ Matrix.Translation((.045, 0, largo_ + .04)), (r, .010, .11), m, .004)
    return q
def baculo(l='r', arriba=.55, abajo=1.0, mat='madera', remate='oro', gema=None, anillas='oro'):
    q = asta(l, arriba, abajo, mat, anillas); tallo(q, 'remate', [(.014, arriba - .02), (.030, arriba + .01), (.034, arriba + .04), (.018, arriba + .06), (0, arriba + .06)], remate, l)
    if gema: esfera('orbe', q @ V((0, 0, arriba + .095)), .040, gema, en('hand_' + l))
    return q
def arco(l='l', alto=.62, mat='cuero_c', recurvo=.15, comba=.20, empuñadura='rojo', oro='oro'):
    q = agarre(l); m = en('hand_' + l); ej = q.to_3x3() @ V((0, 0, 1)); fr = (H['middle_01_' + l] - H['hand_' + l]).normalized(); fr = (fr - ej * fr.dot(ej)).normalized(); c0 = q.translation
    P = [c0 + ej * alto * math.sin(t * 1.35) / math.sin(1.35) + fr * (-comba * abs(t) ** 1.7 + recurvo * max(0, abs(t) - .72) / .28) for t in [i / 24 - 1 for i in range(49)]]
    pesar(tubo('arco', P, .014, mat, False, 8, [.017 - .009 * abs(i / 24 - 1) for i in range(49)]), m); pesar(tubo('empuñadura', [c0 + ej * z for z in (-.06, 0, .06)], .020, empuñadura, False, 10), m); pesar(tubo('cuerda', [P[2], P[46]], .0028, 'hoja', False, 4), m)
    for t in (6, 42): pesar(tubo('refuerzo', P[t - 2:t + 3], .0165, oro, False, 8), m)
def carcaj(mat='cuero_c', ribete='oro', color=(.55, .50, .44)):
    m = en('pelvis'); p0, p1 = cen(math.radians(-108), talle(-1.88, ZT) + .105, ZT + .10), cen(math.radians(-122), talle(-2.1, ZT) + .17, ZT - .30); d = (p0 - p1).normalized(); r = []
    pesar(tubo('carcaj', [p1.lerp(p0, i / 6) for i in range(7)], .05, mat, False, 12, [.040 + .012 * i / 6 for i in range(7)]), m); pesar(tubo('carcaj_r', [p0 + V((.050 * math.cos(a), .050 * math.sin(a), 0)) for a in [2 * math.pi * i / 16 for i in range(16)]], .007, ribete), m)
    for i in range(9):
        b = p0 + V((random.uniform(-.028, .028), random.uniform(-.028, .028), 0)); pesar(tubo('flecha', [b - d * .05, b + d * .16], .0035, 'madera', False, 5), m); r += [(b + d * (.09 + .012 * k), V((math.cos(a), math.sin(a), 0)) * .5 + d, .040) for k in range(4) for a in (0, 2.1, 4.2)]
    pesar(mechones('flechas', r, color, .006), m)
def pistola(l='r', largo_=.26, r=.013, boca=1.25, culata=0, mat='hierro', cacha='madera', oro='oro', tambor=False):
    """Pistola o trabuco: el cañón sigue los dedos, así que apunta donde apunta el brazo."""
    m = en('hand_' + l); q = agarre(l); up = q.to_3x3() @ V((0, 0, 1)); d = (H['middle_01_' + l] - H['hand_' + l]).normalized(); d = (d - up * d.dot(up)).normalized(); c = q.translation + up * .045
    n = 12; pesar(tubo('canon', [c + d * mezcla(-.02, largo_, i / n) for i in range(n + 1)], r, mat, False, 10, [r * (1 + (boca - 1) * max(0, i / n - .75) * 4) for i in range(n + 1)]), m)
    pesar(tubo('caja', [c + d * (largo_ * .62) - up * .012, c + d * .02 - up * .014, c - d * .035 - up * .030, c - d * .045 - up * .085], .017, cacha, False, 8, [.012, .017, .019, .017]), m); esfera('pomo_p', c - d * .046 - up * .100, .021, oro, m); bloque('llave', oro, mira(c + d * .02 + up * .012, d), (.016, .030, .046), m, .004)
    if tambor: pesar(tubo('tambor', [c + d * .030, c + d * .072], r * 1.9, mat, False, 12), m)
    for t in () if tambor else (.35, .60): pesar(tubo('fleje', [c + d * (largo_ * t - .006), c + d * (largo_ * t + .006)], r * 1.35, oro, False, 10), m)
    if culata: pesar(tubo('culata', [c - d * .03 - up * .02, c - d * culata * .6 - up * .035, c - d * culata - up * .060], .02, cacha, False, 8, [.016, .020, .032]), m)

# --- ropa entera de una época
def largueza(mat, ribete='oro', z=.050, vuelo=.14, manga=1.85, escote=(.070, .070), abre=None, pliegues=20, paño=None):
    """Túnica hasta los pies."""
    faldon('saya', mat, ZT + .01, z, vuelo, pliegues, .018, .014, abre, paño); prenda('tunica', mat, ZC, ZN + .002, .010, manga, escote, 8, None, ribete); return superficie('tunica')[0]
def manto_abierto(mat, forro=None, ribete='oro', z=.10, vuelo=.17, abre=22, manga=.95, boca=.10, sep=.024):
    """Caftán o sobretodo abierto por delante, con las mangas anchas; forro es lo que se ve entre los dos lados."""
    o = prenda('manto_a', mat, ZC, ZN + .004, sep, manga, (.078, .080), 8, None, ribete); k = math.radians(abre) * .16
    if forro: divisa('manto_a', forro, lambda x, z_: abs(x) < k + .02 + .16 * max(0, z_ - ZH + .12))
    f = faldon('manto_f', mat, ZT + .03, z, vuelo, 16, .016, sep + .002, (0, abre)); sup = superficie('manto_a')[0]
    if ribete:
        for s in (0, 1): pesar(tubo('galon', [f(s, i / 24) for i in range(25)], .010, ribete, False), tronco)
        for s in (1, -1): pesar(tubo('galon', [ante(sup, s * (k + .02 + .16 * max(0, z_ - ZH + .12)), z_, .003) for z_ in [mezcla(ZT, ZH + .02, i / 16) for i in range(17)]], .008, ribete, False), rigido)
    if boca: mangas(mat, -.10, boca, ribete, sep + .006, .88)
    return sup
def caballero(tela, capa_=None, ribete='laton', abre=12, largo_=-.02, cinto='cuero_c', guantes='cuero_c'):
    """Cota de malla, sobreveste, cinto, grebas y capa de un caballero medieval."""
    prenda('cota', 'malla', .12, ZN + .01, .008, 1.95, (.064, .045), 4); faldon('loriga', 'malla', ZT, ZR + .02, .070, 14, .008, .012); faldon('sobreveste', tela, ZT - .01, ZR + largo_, .085 - .22 * min(0, largo_), 14, .016, .022, (0, abre)); prenda('sayo', tela, ZT - .03, ZN - .04, .018, -.02, (.095, .11), 10, None, ribete); sup = superficie('sayo')[0]; lazo_cinto(cinto, 'oro', 0, .036, .034)
    for l in 'lr': aro('greba', l, 'calf', 'foot', .10, .96, .014, 'placa', ribete); escarpe(l, 'malla', 0); aro('brazal', l, 'lowerarm', 'hand', .30, .95, .014, guantes, ribete)
    if capa_: capote(capa_, ('sayo',), 1.02, .05); broches('oro', .12, -.03, .028, sup)
    return sup
def divisa(pieza, mat, dentro, cara=-1, detalle=2):
    """Dibuja un emblema en una prenda; detalle afina antes la malla donde va para que el borde salga limpio."""
    o = bpy.data.objects[pieza]; bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(detalle):
        F = [f for f in bm.faces if any(p.y * cara > 0 and dentro(p.x, p.z) for p in (f.calc_center_median(), *[v.co for v in f.verts]))]; E = {e for f in F for e in f.edges if e.calc_length() > .006}
        if E: bmesh.ops.subdivide_edges(bm, edges=list(E), cuts=1, use_grid_fill=True)
    bm.to_mesh(o.data); bm.free(); teñir(o, mat, lambda p: p.y * cara > 0 and dentro(p.x, p.z))
def patada(zc, r): return lambda x, z: math.hypot(x, z - zc) < r and (abs(x) < .018 + .70 * abs(z - zc) ** 1.3 or abs(z - zc) < .018 + .70 * abs(x) ** 1.3)
def latina(zc, a=.016, w=.075, alto=.085, bajo=.14): return lambda x, z: abs(x) < a and -bajo < z - zc < alto or abs(z - zc) < a and abs(x) < w
def almofar(): concha('almofar', 'malla', lambda g: ZO + (.050 if abs(g) < 42 else mezcla(.050, -.155, paso(42, 60, abs(g)))), .012, .02)
def conico(mat='placa', ribete='laton', nasal=True, punta=.046, base_=.050, mat_punta=None):
    """Capacete en punta."""
    casco(mat, .044, .030, .020, 80, .026, ribete, nombre='yelmo'); pesar(torno('punta_y', [(base_ + .012, -.022), (base_ * .62, punta * .30), (base_ * .20, punta * .75), (0, punta)], 18, mat_punta or mat, Matrix.Translation(V((0, CR.y, CR.z + CZ + .020)))), cabeza)
    if nasal: bloque('nasal', ribete if nasal == 2 else mat, mira(V((0, CR.y - CY - .030, ZO + .012)), (0, -1, 0)), (.022, .085, .008), cabeza, .003)
def pantalon(mat, raya=None, caña=None, sep=.013):
    """caña: a qué altura empieza la bota, para no meterlo por debajo."""
    k, t = H['calf_l'].z, H['foot_l'].z; z = .10 if caña is None else k - (caña + .16) * (k - t)
    o = prenda('pantalon', mat, z, ZC + .05, sep)
    if raya: teñir(o, raya, lambda p: abs(p.x) > abs(H['thigh_l'].x) + .045 and abs(p.y - .010) < .016)
def cuello_alto(mat, alto=.045, ribete=None, sep=.012, z=-.010):
    q = H['neck_01']; k = H['head']
    def f(u, v): a = 2 * math.pi * u; c = q.lerp(k, max(0, (z + alto * v) / (k.z - q.z))); c.z = ZN + z + alto * v; d = V((math.sin(a), -math.cos(a), 0)); h = arbol.ray_cast(c, d); return c + d * (min(.095, h[3] if h[0] else .06) + sep)
    o = rejilla('cuello_a', f, 40, 3, mat, True); grosor(o, .004); pesar(o, en('neck_01', 'spine_03'))
    if ribete: pesar(tubo('cuello_ar', [f(i / 40, 1) for i in range(40)], .005, ribete), en('neck_01', 'spine_03'))
def botones(sup, xs=(0,), z0=None, z1=None, n=7, mat='oro', r=.010, abre=0):
    for x in xs:
        for i in range(n): t = i / (n - 1); esfera('boton', ante(sup, x * (1 + abre * t), mezcla(z0 or ZT + .05, z1 or ZN - .055, t), .003), r, mat, rigido, (1, .5, 1))
def zapatos(mat='cuero_n', hebilla=None):
    for l in 'lr':
        escarpe(l, mat, 0)
        if hebilla: bloque('hebilla', hebilla, Matrix.Translation(V((H['foot_' + l].x, H['ball_' + l].y + .02, .085))), (.040, .014, .030), en('foot_' + l), .004)
def guerrera(mat, vivo=None, boton='oro', xs=(0,), z=None, vuelo=.045, cuello=None, cinto='cuero_n', piernas=None, raya=None, caña=.10, vueltas=None, abre=3, bota='cuero_n', n=7):
    """Uniforme de los siglos XIX y XX: guerrera abotonada hasta el cuello, pantalón y botas."""
    pantalon(piernas or mat, raya, caña); o = prenda('guerrera', mat, ZC - .01, ZN + .012, .020, 1.92, (.064, .045), 8); sup = superficie('guerrera')[0]; f = faldon('faldones', mat, ZT + .02, z or ZC - .10, vuelo, 8, .006, .022, (0, abre)); cuello_alto(cuello or mat, .045, vivo, .014); botones(sup, xs, None, None, n, boton, .011, .25)
    if vivo: pesar(tubo('vivo', [f(0, i / 12) for i in range(13)] + [f(i / 60, 1) for i in range(1, 60)] + [f(1, 1 - i / 12) for i in range(13)], .005, vivo, False), tronco)
    if vueltas or vivo:
        for l in 'lr': aro('vuelta', l, 'lowerarm', 'hand', .62, .96, .024, vueltas or mat, vivo or boton)
    if cinto: lazo_cinto(cinto, boton, 0, .040, .030)
    if caña is not None: botas(bota, caña, None, .020)
    else: zapatos(bota)
    return sup
def chaqueta(mat, camisa='blanco', nudo='negro', z=None, cierre=.50, boton='oro', xs=(0,), n=3, vuelo=.05, chaleco=None, solapa=None, ancho=.085, vueltas=None):
    """Chaqueta de solapas con camisa y corbata."""
    o = prenda('chaqueta', mat, ZC - .01, ZN + .012, .021, 1.90, (.066, .048), 8); zc = mezcla(ZT, ZH, cierre); zt = ZN + .005; borde = lambda z_: ancho * max(0, (z_ - zc) / (zt - zc)) ** .8; divisa('chaqueta', camisa, lambda x, z_: z_ > zc and abs(x) < borde(z_))
    if chaleco: teñir(o, chaleco, lambda p: p.y < 0 and zc < p.z < mezcla(zc, zt, .55) and abs(p.x) < borde(p.z))
    sup = superficie('chaqueta')[0]; faldon('faldones', mat, ZT + .02, z or ZC - .10, vuelo, 8, .006, .023, (0, 4)); botones(sup, xs, ZT + .04, zc - .02, n, boton, .011)
    for s in (1, -1):
        g = rejilla('solapa', lambda u, v: ante(sup, s * (borde(z_ := mezcla(zc, zt - .030, v)) + .048 * u * math.sin(math.pi * min(1, .12 + .80 * v)) ** .7), z_, .006 + .005 * u), 4, 16, solapa or mat); grosor(g, .004); pesar(g, rigido)
    if nudo:
        o = rejilla('corbata', lambda u, v: ante(sup, (u - .5) * mezcla(.020, .046, v), mezcla(ZN - .030, zc + .01, v), .006), 3, 12, nudo); grosor(o, .004); pesar(o, rigido); esfera('nudo', ante(sup, 0, ZN - .024, .010), .015, nudo, rigido, (1, .7, .9))
    cuello_alto(camisa, .036, None, .009)
    for l in 'lr':
        aro('puno', l, 'lowerarm', 'hand', .88, 1.02, .010, camisa)
        if vueltas: aro('vuelta', l, 'lowerarm', 'hand', .58, .90, .024, vueltas, boton)
    return sup
def cuello_vuelto(mat='blanco', r=.115, puntas=.05):
    """Cuello de camisa abierto sobre los hombros."""
    g, w = collar('cuello_v', mat, .060, r, .022, -.012, sobre=superficie(*[o.name for o in piezas])); return g, w
def charreteras(mat='oro', color=(.70, .46, .15), x=.175):
    for s in (1, -1):
        c = V((s * x, -.005, caer(s * x, -.005, .012, superficie(*[o.name for o in piezas if o.name != 'capa'])))); esfera('charretera', c, .050, mat, rigido, (1.15, 1, .30)); pelaje('fleco_c', [(c + V((s * .040 * math.sin(a) + s * .012, .046 * math.cos(a), -.006)), V((s * math.sin(a) * .5, math.cos(a) * .4, -1))) for a in [random.uniform(0, 3.14) for _ in range(110)]], color, .055, rigido, .006, 0)
def chorrera(sup, z=.13, mat='blanco'):
    pesar(rejilla('chorrera', lambda u, v: ante(sup, (u - .5) * (.030 + .050 * v), ZH + .03 - z * v, .010 + .010 * math.sin(v * 22)), 6, 22, mat), rigido)
def pasador(sup, colores=('laca_r', 'laca_a', 'oro', 'marfil'), x=.085, z=None, filas=2):
    """Cintas de condecoraciones."""
    for i, c in enumerate(colores * filas):
        k, f = i % len(colores), i // len(colores); bloque('cinta_c', c, mira(ante(sup, x + (k - 1.5) * .022, (z or ZH - .10) - .015 * f, .004), (0, -1, .1)), (.021, .013, .005), rigido, .001)
def estrellas_h(mat='plata', n=3):
    for s in (1, -1):
        for i in range(n): esfera('estrella', V((s * (.105 + .026 * i), -.004, caer(s * (.105 + .026 * i), -.004, .004, superficie(*[o.name for o in piezas])))), .009, mat, rigido, (1, 1, .5))
def armiño(sup, r0=.110, r1=.200):
    g, w = collar('armino', 'blanco', r0, r1, .028, .0, sobre=[sup, *(superficie('capa') if 'capa' in bpy.data.objects else [])]); pelaje('armino', [((p := g(random.random(), random.random())), V((p.x, p.y, 0)).normalized() * .7 + V((0, 0, -.8))) for _ in range(1500)], (.72, .69, .63), .028, w, .0065, .004, .1); pelaje('motas', [((p := g(random.random(), random.random())) + V((0, 0, .004)), V((p.x, p.y, 0)).normalized() * .8 + V((0, 0, -.7))) for _ in range(60)], (.02, .017, .015), .036, w, .007, .004, .1)
def dobladillo(mat, alto=.13, pieza='capa'): zs = min(v.co.z for v in bpy.data.objects[pieza].data.vertices); teñir(bpy.data.objects[pieza], mat, lambda p: p.z < zs + alto)
def chal(mat, color=None, r=.215, sep=.030):
    """Mantón sobre los hombros con flecos."""
    g, w = collar('chal', mat, .075, r, sep, -.03, sobre=superficie(*[o.name for o in piezas]))
    if color: pelaje('fleco_ch', [(g(random.random(), 1), V((random.uniform(-.1, .1), random.uniform(-.1, .1), -1))) for _ in range(500)], color, .075, w, .005, 0)
    return g, w

# --- sombreros y tocados de una época
def tambor(nombre, perfil, mat, z=.058, va=0, ribete=None):
    """Tocado de revolución con la forma del cráneo: perfil = [(cuánto sobresale, altura, 1 o 0 para cerrar arriba)]. va lo inclina hacia delante."""
    n = len(perfil) - 1; f = lambda u, v: (lambda s, h, k, a: V(((CX + s) * k * math.sin(a), CR.y - va * h - (CY + s) * k * math.cos(a), ZO + z + h)))(*perfil[round(v * n)], 2 * math.pi * u)
    o = rejilla(nombre, f, 48, n, mat, True); pesar(o, cabeza)
    for i in ribete[1] if ribete else (): pesar(tubo(nombre + '_r', [f(j / 48, i / n) for j in range(48)], .005, ribete[0]), cabeza)
    return f
def visera(mat='cuero_n', largo_=.050, ang=62, z=.060, cae=.022, sep=.016, ribete=None):
    f = lambda u, v: (lambda g: (lambda r: V(((CX + r) * math.sin(math.radians(g)), CR.y - (CY + r) * math.cos(math.radians(g)), ZO + z - cae * v)))(sep + largo_ * v * max(0, math.cos(math.radians(g * 90 / ang))) ** .5))(mezcla(-ang, ang, u))
    o = rejilla('visera', f, 28, 4, mat); grosor(o, .004); pesar(o, cabeza)
    if ribete: pesar(tubo('visera_r', [f(i / 28, 1) for i in range(29)], .004, ribete, False), cabeza)
def gorra_plato(mat, banda=None, insignia='oro', vis='cuero_n', laurel_=None):
    tambor('gorra', [(.012, 0, 1), (.013, .036, 1), (.044, .060, 1), (.046, .070, 1), (.030, .080, 1), (0, .084, 0)], mat); tambor('gorra_b', [(.015, .002, 1), (.016, .034, 1)], banda or mat); visera(vis, .052, 62, .062, .026, .014, laurel_)
    pesar(tubo('barbuquejo', [V(((CX + .022) * math.sin(a), CR.y - (CY + .022) * math.cos(a), ZO + .068)) for a in [mezcla(-1.1, 1.1, i / 16) for i in range(17)]], .004, laurel_ or vis, False), cabeza); medalla(V((0, CR.y - CY - .040, ZO + .108)), (0, -1, .1), .022, insignia, cabeza)
def casco_acero(mat, estrellas=0):
    casco(mat, .046, .012, -.030, 72, .042, None, .07)
    for i in range(estrellas): x = (i - (estrellas - 1) / 2) * .034; esfera('estrella', V((x, CR.y - CY - .044 + 3 * x * x, ZO + .098)), .012, 'plata', cabeza, (1, .5, 1))
    for s in (1, -1): pesar(tubo('barbuquejo', [V((s * (CX + .010) * (1 - .55 * t), CR.y - .030 - .035 * t, ZO + .02 - .150 * t)) for t in [i / 8 for i in range(9)]], .005, 'cuero_c', False), cabeza)
def pickel(mat='laca_n', metal='oro', aguila=False):
    casco(mat, .056, .024, -.050, 72, .024, metal); visera(mat, .036, 58, .058, .022, .026, metal); medalla(V((0, CR.y - CY - .034, ZO + .100)), (0, -1, .2), .038, metal, cabeza); c = V((0, CR.y, CR.z + CZ + .022))
    if aguila:
        esfera('peana', c, .026, metal, cabeza, (1, 1, .5)); esfera('aguila', c + V((0, 0, .050)), .024, metal, cabeza, (.8, 1, 1.5)); esfera('aguila_c', c + V((0, -.022, .096)), .013, metal, cabeza); pesar(tubo('pico', [c + V((0, -.030, .096)), c + V((0, -.048, .088))], .005, metal, False, 6, [.006, .001]), cabeza)
        for s in (1, -1): pelaje('ala_ag', [(c + V((s * (.010 + .055 * t), .004, .050 + .045 * t)), V((s * .5, .3, -.5 + 1.0 * t))) for t in [random.random() for _ in range(90)]], (.62, .40, .12), .055, cabeza, .009, 0, .15)
    else: pesar(torno('pincho', [(.034, -.008), (.016, .008), (.012, .030), (.004, .090), (0, .098)], 16, metal, Matrix.Translation(c)), cabeza)
def tricornio(mat='negro', ribete='oro', ancho=.150, pluma_=None, sep=.030):
    sombrero(mat, ala_=ancho, alza=lambda a: .125 * (1 - .72 * max(math.exp(-(((a - c + math.pi) % (2 * math.pi) - math.pi) / .42) ** 2) for c in (0, 2.1, 4.19))), ribete=ribete, sep=sep, z=.066)
    if pluma_: pelaje('pluma', [(V((CX + .030, CR.y - .015, ZO + .110)), V((.30 + random.uniform(-.2, .2), .8, .8 + random.uniform(-.2, .2)))) for _ in range(140)], pluma_, .22, cabeza, .010, .10)
def bicornio(mat='negro', ribete='oro', escarapela='laca_r', alto=.150, ancho=.215, cruzado=True, pluma_=None):
    """Sombrero de dos picos: de lado a lado o, con cruzado=False, de delante atrás."""
    concha('copa', mat, lambda g: ZO + .066, .022); gira = (lambda p: p) if cruzado else (lambda p: V((-(p.y - CR.y) * 1.05, CR.y + p.x * 1.10, p.z)))
    for s in (-1, 1):
        def f(u, v, s=s): x = (u * 2 - 1); k = max(0, 1 - abs(x) ** 2.6); return gira(V((x * ancho, CR.y + s * ((CY + .034) * k ** .5 * (1 - .62 * v) + .004), ZO + .060 - .012 * (1 - k) + v * (alto * k ** .75 + .012))))
        o = rejilla('ala_b', f, 40, 8, mat); grosor(o, .005); pesar(o, cabeza)
        if ribete: pesar(tubo('ala_br', [f(i / 40, 1) for i in range(41)], .006, ribete, False), cabeza)
    c = gira(V((.055 if cruzado else 0, CR.y - (CY + .034) * .62 - .010, ZO + .145))); d = gira(V((0, CR.y - 1, 0))) - gira(V((0, CR.y, 0)))
    if not cruzado: c = V((CX * .62 + .030, CR.y - .05, ZO + .140)); d = V((1, 0, .3))
    if escarapela: medalla(c, d, .028, escarapela, cabeza, 'marfil'); pesar(tubo('presilla', [c, c - V((0, 0, .040)), c - V((0, 0, .075))], .005, ribete or 'oro', False), cabeza)
    if pluma_: pelaje('pluma_b', [(c + V((0, 0, .02)), V((random.uniform(-.2, .2), random.uniform(-.2, .2), 1))) for _ in range(100)], pluma_, .14, cabeza, .010, .02)
def turbante(mat='blanco', vueltas=4, r=.036, centro=None, joya=None, pluma_=None, bulto=.036, cola=False, z=.070, alto=.024):
    for i in range(vueltas):
        t = i / max(1, vueltas - 1); s = .014 + bulto * math.sin(math.pi * (.30 + .62 * t)); incl = .020 * (-1) ** i; pesar(tubo('vuelta_t', [V(((CX + s) * math.sin(a), CR.y - (CY + s) * math.cos(a), ZO + z + alto * i + incl * math.sin(a) + .008 * math.sin(a * 9 + i))) for a in [2 * math.pi * k / 48 for k in range(48)]], r, mat, True, 10), cabeza)
    concha('turbante_c', centro or mat, lambda g: ZO + .066, .014 + alto * vueltas * .55); q = V((0, CR.y - CY - bulto - .036, ZO + z + alto * (vueltas - 1) * .55 + .012))
    if joya: medalla(q, (0, -1, .1), .030, 'oro', cabeza, joya)
    if pluma_: pelaje('pluma_t', [(q + V((0, .006, .020)), V((random.uniform(-.2, .2), random.uniform(.0, .35), 1))) for _ in range(150)], pluma_, .20, cabeza, .011, .015)
    if cola: o = rejilla('cola_tu', lambda u, v: V(((u - .5) * (.07 + .05 * v) - .02, CR.y + CY + .030 + .030 * math.sin(v * 2.6), ZO + .06 - .34 * v)), 6, 14, mat); grosor(o, .004); pesar(o, cuello_)
def toca(mat='blanco', frente=.066, abre=.08, cola=-.25, sep=.013, hueco=38, nombre='toca'): concha(nombre, mat, lambda g: ZO + (frente if abs(g) < hueco else mezcla(frente, -.150, paso(hueco, hueco + 28, abs(g))) if abs(g) < 120 else -.150 + (cola + .150) * paso(120, 180, abs(g))), sep, abre)
def griñon(mat='blanco'): bm = trozo(lambda c: ZN - .03 < c.z < ZO + .02 and c.y < CR.y + .07, [lambda c: ZN - .02 - c.z, lambda c: c.z - (ZO - .105 + .55 * max(0, abs(c.x) - .045)), lambda c: c.y - (CR.y + .05)], .010, 10); pesar(objeto('grinon', bm, mat), cuello_)
def corona_cerrada(mat='oro', forro='rojo', gema='laca_r', puntas=8, alto=.050, cupula_=.085, arcos=2):
    aureola(mat, puntas, alto, .030, .066, .020, gema); tambor('forro_c', [(.012, .004, 1), (.012, cupula_ * .45, 1), (-.010, cupula_ * .85, 1), (-.055, cupula_ * 1.15, 1), (0, cupula_ * 1.25, 0)], forro, .066); top = V((0, CR.y, ZO + .066 + cupula_ * 1.32))
    for i in range(arcos): a = math.pi * i / arcos + (math.pi / 4 if arcos > 1 else 0); d = V((math.sin(a), -math.cos(a), 0)); pesar(tubo('arco_c', [V((d.x * (CX + .024) * math.cos(t), CR.y + d.y * (CY + .024) * math.cos(t), ZO + .090 + (cupula_ * 1.32 - .024) * math.sin(t))) for t in [math.pi * k / 20 for k in range(21)]], .007, mat, False, 6), cabeza)
    esfera('orbe_c', top, .017, mat, cabeza); cruz_en(top + V((0, 0, .034)), .024, mat, cabeza)
def cruz_en(c, r, mat, peso, d=.0045): pesar(tubo('cruz', [c + V((0, 0, r * t)) for t in (-1.25, 0, 1)], d, mat, False, 6), peso); pesar(tubo('cruz', [c + V((r * .75 * t, 0, r * .22)) for t in (-1, 0, 1)], d, mat, False, 6), peso)
def gorro_piel(color, mat, alto=.075, punta='oro', cruz_=False, vuelta=.045, mat_piel='cuero_c'):
    """Gorro con vuelta de piel: de la estepa o de zar."""
    tambor('gorro', [(.020, .010, 1), (.018, alto * .5, 1), (-.020, alto * .95, 1), (-.062, alto * 1.25, 1), (0, alto * 1.35, 0)], mat, .066); cinta('vuelta_p', mat_piel, ZO + .076, .046, .020); r = []
    for i in range(1500): a = random.uniform(0, 2 * math.pi); h = random.uniform(-.5, .5); n = V((math.sin(a), -math.cos(a), 0)); r.append((V((n.x * (CX + .022), CR.y + n.y * (CY + .022), ZO + .076 + .044 * h)), n + V((random.uniform(-.4, .4), random.uniform(-.4, .4), h * 1.3))))
    pelaje('vuelta', r, color, vuelta, cabeza); c = V((0, CR.y, ZO + .066 + alto * 1.35))
    if punta: esfera('remate', c, .016, punta, cabeza)
    if cruz_: cruz_en(c + V((0, 0, .034)), .024, punta, cabeza)
def peluca(color, bucles=2, coleta=True, tupe=.016):
    """Peluca blanca del siglo XVIII."""
    r = tinte_pelo(color); concha('peluca', r, lambda g: ZO + (.062 if abs(g) < 46 else mezcla(.062, -.100, paso(46, 70, abs(g)))), tupe)
    if coleta: trenza(r, V((0, CR.y + CY + .010, ZO - .05)), V((0, CR.y + CY + .040, ZH - .10)), .018, (0, .02, 0), None)
    for s in (1, -1):
        for i in range(bucles): z = ZO - .030 - .036 * i; pesar(tubo('bucle_p', [V((s * (CX + .020), CR.y - .050 + .085 * t, z)) for t in (0, .5, 1)], .019, r, False, 12), cabeza)
def tirabuzones(color, z1=-.02, n=16, r=.017, hueco=56, alto=.03, tupe=.026):
    """Melena de rizos: cada mechón baja en espiral."""
    m = tinte_pelo(color); concha('casquete', m, lambda g: ZO + (.064 + alto * .3 if abs(g) < hueco - 14 else mezcla(.064, -.060, paso(hueco - 14, hueco + 10, abs(g)))), tupe)
    for f in range(2):
        for i in range(n):
            g = math.radians(mezcla(hueco, 360 - hueco, (i + .5 * f) / (n - 1 + .5))); L = ZO + .05 - (ZH + z1); q = lambda t: V(((CX + .020 + .020 * f + .045 * t) * math.sin(g), CR.y - (CY + .020 + .020 * f + .030 * t) * math.cos(g) + .02 * t, ZO + .05 - .02 * f - L * t))
            pesar(tubo('tirabuzon', [q(t) + V((.012 * math.cos(t * 34 + i), .012 * math.sin(t * 34 + i), 0)) for t in [k / 26 for k in range(27)]], r, m, False, 6, [r * (.75 + .35 * math.sin(math.pi * min(1, k / 20)) + .18 * math.sin(k * 1.8)) * (1 if k < 24 else .55) for k in range(27)]), cuello_)
    for i in range(26): a = random.uniform(0, 6.28); k = random.uniform(.1, .9); esfera('rizo', V((k * (CX + tupe) * math.sin(a), CR.y - k * (CY + tupe) * math.cos(a), CR.z + (CZ + tupe) * math.sqrt(1 - k * k))), .020 + alto * .3, m, cabeza, (1, 1, .7))
def recogido(mat, sep=.010, moño_=True, z=-.01, r=.052, hueco=44):
    """Pelo recogido en la nuca."""
    concha('pelo_r', mat, lambda g: ZO + (.062 if abs(g) < hueco else mezcla(.062, -.060, paso(hueco, hueco + 26, abs(g)))), sep)
    if moño_: esfera('mono_n', V((0, CR.y + CY + r * .55, ZO + z)), r, mat, cabeza, (1.15, .8, 1))
def barba_rizada(color=(.022, .015, .011), filas=6, bigote=True):
    """Barba de bucles en filas, a la asiria."""
    m = tinte_pelo(color); n = lambda f: 9 - f // 2
    for f in range(filas):
        for i in range(n(f)): x = (i / (n(f) - 1) - .5) * (.150 - .012 * f); esfera('bucle', V((x, CR.y - CY + .022 + 5.2 * x * x - .012 * min(f, 3), ZO - .092 - .026 * f - .55 * x * x)), .0145, m, cabeza, (1, 1, 1.15))
    barba(color, lambda p: .030, 5, .007)
    if bigote: bigotes(color, .045, 50)
def pendientes(mat='oro', gema=None, largo_=.035):
    for s in (1, -1): c = V((s * (CX + .004), CR.y - .008, ZO - .050)); pesar(tubo('pendiente', [c, c - V((0, 0, largo_ * .5)), c - V((0, 0, largo_))], .005, mat, False, 6, [.003, .006, .003]), cabeza); esfera('gota', c - V((0, 0, largo_ + .008)), .010, gema or mat, cabeza)

# --- objetos de la mano
def fusil(l='r', largo_=.86, bayoneta=.32, madera='madera', metal='hierro', oro='oro', de=.62):
    """Fusil cogido por la garganta: el cañón sigue el eje del puño, como una lanza."""
    q = agarre(l); m = en('hand_' + l); e = lambda y_, z_: q @ V((0, y_, z_)); pesar(tubo('canon', [e(0, z_) for z_ in (.10, .4, largo_)], .011, metal, False, 10), m)
    pesar(tubo('caja', [e(.018, largo_ * .82), e(.018, .30), e(.014, .06), e(.006, -.04), e(.020, -.16), e(.040, -.34), e(.052, -de)], .02, madera, False, 10, [.014, .019, .022, .017, .022, .032, .038]), m); bloque('llave', oro, q @ Matrix.Translation((.018, .006, .10)), (.014, .034, .10), m, .004)
    for z_ in (.34, .56, largo_ * .80): pesar(tubo('fleje', [e(.010, z_ - .010), e(.010, z_ + .010)], .024, oro, False, 12), m)
    if bayoneta: filo(q @ Matrix.Translation((.016, 0, 0)), 'bayoneta', 'hoja', l, largo_ - .04, largo_ + bayoneta, .013, 0, .006, lambda v: 1 if v < .8 else (1 - v) / .2)
def orbe(l='l', mat='oro', r=.052, cruz_=True, gema=None):
    c = palma(l, r); m = en('hand_' + l); esfera('orbe', c, r, mat, m); pesar(tubo('orbe_f', [c + V((r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), 0)) for a in [2 * math.pi * i / 24 for i in range(24)]], .006, gema or mat), m)
    if cruz_: cruz_en(c + V((0, 0, r + .026)), .024, mat, m)
def palma(l, sep=.03):
    """Punto delante de la palma, a sep metros."""
    m = H['hand_' + l]; dr = (H['middle_01_' + l] - m).normalized(); idx = (H['index_01_' + l] - H['pinky_01_' + l]).normalized(); n = dr.cross(idx).normalized(); n = -n if n.z > 0 else n; return m.lerp(H['middle_01_' + l], .85) + n * (sep + .012)
def libro(l='l', mat='cuero_r', oro='oro', w=.17, h=.23, g=.045):
    q = agarre(l); m = en('hand_' + l); bloque('libro', mat, q @ Matrix.Translation((0, 0, .05)), (g, w, h), m, .006); bloque('hojas', 'marfil', q @ Matrix.Translation((0, -.006, .05)), (g * .78, w * .98, h * .94), m, .002)
    for s in (1, -1): medalla(q @ V((s * g / 2, 0, .05)), q.to_3x3() @ V((s, 0, 0)), .038, oro, m)
def rollo(l='l', mat='marfil', largo_=.26, r=.026):
    q = agarre(l); m = en('hand_' + l); pesar(tubo('rollo', [q @ V((0, 0, z_)) for z_ in (-largo_ / 2, 0, largo_ / 2)], r, mat, False, 14), m)
    for z_ in (-1, 1): esfera('rollo_b', q @ V((0, 0, z_ * largo_ / 2)), r * .8, 'oro', m)
def lampara(l='l', luz='luz', metal='laton', cae=.24):
    """Farol que cuelga del puño."""
    m = en('hand_' + l); c = agarre(l).translation - V((0, 0, cae)); eje = Matrix.Translation(c)
    pesar(torno('farol', [(0, -.090), (.055, -.088), (.058, -.070), (.040, -.060), (.040, -.056)], 20, metal, eje), m); pesar(torno('vidrio', [(.034, -.056), (.046, -.020), (.042, .030), (.028, .052)], 20, luz, eje), m); pesar(torno('farol_t', [(.034, .050), (.046, .056), (.022, .085), (.018, .100), (0, .102)], 20, metal, eje), m)
    pesar(tubo('asa', [c + V((s * .058, 0, z_)) for s, z_ in ((1, -.06), (1, .03), (.8, .13), (.3, cae - .02), (-.3, cae - .02), (-.8, .13), (-1, .03), (-1, -.06))], .0035, metal, False), m)
def cuenco(l='l', mat='oro', r=.075, dentro='rojo'):
    c = palma(l, .02); m = en('hand_' + l); eje = Matrix.Translation(c - V((0, 0, .02))); pesar(torno('cuenco', [(0, 0), (r * .5, .004), (r * .92, .040), (r, .070), (r * .94, .070), (r * .8, .045), (0, .040)], 26, mat, eje), m)
    for i in range(9): a = i * 2.4; k = r * .62 * math.sqrt(i / 9); esfera('fruta', c + V((k * math.cos(a), k * math.sin(a), .040)), .020, dentro, m)

# --- alas: dos huesos por lado, que mueve animar.py
def pluma(nombre, b, d, L, ancho, n, peso, mat='pluma', curva=.06):
    """Una pluma: lámina con el raquis en relieve, que se curva hacia n."""
    d = d.normalized(); lat = d.cross(n).normalized(); c = lat.cross(d)
    pesar(rejilla(nombre, lambda u, v: b + d * L * v + c * (curva * L * v * v + .10 * ancho * (1 - abs(u * 2 - 1))) + lat * (u * 2 - 1) * ancho * (.35 + .65 * min(1, v * 3)) * (1 if v < .75 else math.sqrt(max(.001, 1 - ((v - .75) / .25) ** 2))), 2, 6, mat), peso)
def alas(m1='pluma', m2='pluma', m3='pluma'):
    """m1 las remeras primarias, m2 las secundarias y m3 las coberteras."""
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

# --- escudos
BRAZO = en('lowerarm_l')
def rodela(R=.36, mat='madera', aro_='hierro', umbo='hierro', fondo=.07, dibujo=None, tinta='oro', aros=()):
    """Escudo redondo. dibujo(x, y) con radio 1 dice qué parte va del color de la tinta."""
    q = eje_escudo(); prof = lambda r: fondo * (1 - (r / R) ** 2); inv = q.inverted()
    o = rejilla('rodela', lambda u, v: q @ V((R * v * math.cos(2 * math.pi * u), R * v * math.sin(2 * math.pi * u), prof(R * v))), 96, 24, mat, True)
    if dibujo: teñir(o, tinta, lambda p: dibujo((k := inv @ p).x / R, k.y / R))
    grosor(o, .010); pesar(o, BRAZO); pesar(torno('rodela_aro', [(R - .022, prof(R - .022) + .012), (R - .008, .014), (R + .006, 0), (R - .008, -.012)], 64, aro_, q), BRAZO)
    for r in aros: pesar(torno('rodela_f', [(r - .008, prof(r) + .001), (r, prof(r) + .007), (r + .008, prof(r) + .001)], 56, aro_, q), BRAZO)
    if umbo: pesar(torno('umbo', [(0, fondo + .052), (.030, fondo + .046), (.052, fondo + .028), (.062, fondo + .006), (.080, fondo + .004), (.082, fondo - .006)], 32, umbo, q), BRAZO)
def adarga(mat, ribete='oro', w=.235, alto=.75, dibujo=None, tinta='oro', punta=True, comba=.055, umbo=None):
    """Escudo largo: con punta (medieval) o teja rectangular (scutum). dibujo(x, y) va de -1 a 1 a lo ancho y de 0 a 1 de arriba abajo."""
    q = eje_escudo()
    def f(u, v): k = w * (math.sqrt(max(0, 1 - ((v - .45) / .55) ** 2)) if punta and v > .45 else 1); x = (u * 2 - 1) * k; return q @ V((x, mezcla(.44, -.56, v) * alto - .01, comba * (1 - (x / w) ** 2) - .02))
    o = rejilla('adarga', f, 48, 72, mat); inv = q.inverted()
    if dibujo: teñir(o, tinta, lambda p: dibujo((k := inv @ p).x / w, .44 - (k.y + .01) / alto))
    grosor(o, .010); pesar(o, BRAZO); pesar(tubo('adarga_r', [f(i / 16, 0) for i in range(16)] + [f(1, i / 26) for i in range(26)] + ([f(.5, 1)] if punta else [f(1 - i / 16, 1) for i in range(17)]) + [f(0, 1 - i / 26) for i in range(1, 26)], .011, ribete), BRAZO)
    if umbo: pesar(torno('umbo', [(0, comba + .050), (.040, comba + .042), (.062, comba + .012), (.082, comba + .002), (.084, comba - .010)], 32, umbo, q), BRAZO)
cruz = lambda a=.16, h=.40, g=.075: lambda x, y: abs(x) < a or abs(y - h) < g
def rayos(n, r0=.25, r1=.85): return lambda x, y: r0 < (r := math.hypot(x, y)) < r1 and abs(((math.atan2(y, x) * n / math.pi + 1) % 2) - 1) < .75 * (r1 - r) / (r1 - r0)

def hundir():
    """Pega al cuerpo el pantalón o la malla donde una greba, una media o un faldón los tapa, para que no asomen."""
    canas = {l: [o for o in piezas if o.name in (f'greba_{l}', f'media_{l}', f'polaina_{l}')] for l in 'lr'}; faldas = [o for o in piezas if o.name == 'faldones']
    alto = lambda o: (min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices))
    zonas = {l: [alto(o) for o in canas[l]] + [(alto(o)[0] + .06, ZT) for o in faldas] for l in 'lr'}
    for o in [o for o in piezas if o.name in ('mono', 'cota', 'pantalon')]:
        for v in o.data.vertices:
            if any(a + .015 < v.co.z < b - .015 for a, b in zonas['l' if v.co.x > 0 else 'r']): p, n = arbol.find_nearest(v.co)[:2]; v.co = p + n * .001
# --- Egipto
def cruzado(c, n):
    """Realce de un corpiño drapeado: los pliegues van de cada hombro a la cadera contraria y se cruzan en el centro."""
    s = math.copysign(1, c.x + .35 * (c.z - ZT) - .03); return .0045 * math.sin(((c.z - ZT) + s * c.x * 1.7) * 2 * math.pi / .056) * (1 if c.y < .02 else .5)
def usej(filas, oro, esmalte, sobre=('corpino',), sep_=.010):
    """Collar ancho egipcio de placas esmaltadas: crece desde el cuello pegado al cuerpo y a lo que haya en sobre, así todas las filas miden lo mismo."""
    piel = superficie(*sobre) + [arbol]
    def pega(p, sep):  # apoya un punto sobre lo que más sobresalga ahí, piel o túnica
        q, n = min((t.find_nearest(p)[:2] for t in piel), key=lambda k: (p - k[0]).dot(k[1])); return q + n * sep, n
    NF = len(filas); P = []
    for i in range(72):
        a = 2 * math.pi * i / 72; d = V((math.sin(a), -math.cos(a), 0)); c = V((0, H['neck_01'].y, ZN + .012 - .050 * max(0, math.cos(a)) ** 1.5)); p, n = pega(c + d * min(.080, arbol.ray_cast(c, d)[3] or .06), sep_); f_ = [p]
        for _ in range(NF): p, n = pega(p + (d - n * n.dot(d)).normalized() * .0125, sep_); f_.append(p)
        P.append(f_)
    for _ in range(22): P = [[(P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % 72][j]) / 4 if j in (0, NF) else (P[i - 1][j] + P[(i + 1) % 72][j] + P[i][j - 1] + P[i][j + 1] + P[i][j] * 2) / 6 for j in range(NF + 1)] for i in range(72)]
    def fuera_(p): q, n = pega(p, 0); return q + n * max(sep_, (p - q).dot(n))
    P = [[fuera_(p) for p in f_] for f_ in P]; en_hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
    o = rejilla('usej', lambda u, v: P[round(u * 72) % 72][round(v * NF)], 72, NF, oro, True); o.data.materials.append(sastre.MATS[esmalte])
    kf = KDTree(72 * NF); [kf.insert((P[i][j] + P[(i + 1) % 72][j] + P[i][j + 1] + P[(i + 1) % 72][j + 1]) / 4, i * NF + j) for i in range(72) for j in range(NF)]; kf.balance()
    for c in o.data.polygons: k = kf.find(c.center)[1]; c.material_index = int(filas[k % NF] != oro and (k // NF) % 3 > 0)  # los esmaltes van en placas separadas por oro
    grosor(o, .004); pesar(o, en_hombros)
    for j in (0, 3, 6, NF): pesar(tubo(f'usej_r{j}', [P[i][j] + pega(P[i][j], 0)[1] * .003 for i in range(72)], .0055 if j in (0, NF) else .0032, oro), en_hombros)
def kohl(sube=.004, punta=1.55):
    """Raya negra alrededor de cada ojo, rematada hacia la sien; sube es lo que alza la punta y punta, hasta dónde llega (1 es el rabillo del ojo)."""
    material('kohl', 'laca', (.003, .003, .004), (.008, .007, .009))
    for s in (1, -1):
        oj = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x * s > 0]; ex = (min(p.x for p in oj) + max(p.x for p in oj)) / 2; fo = min(p.y for p in oj); cara = lambda x, z: arbol.find_nearest(V((x, fo - .002 + .9 * max(0, abs(x) - abs(ex) - .008), z)))[0] + V((0, -.0008, 0))
        raya = [cara(ex + s * (-.0155 + .031 * t + .016 * max(0, t - 1)), ZO + .0085 * math.sin(math.pi * min(1, t)) ** .8 + sube * max(0, t - 1)) for t in [punta * i / 18 for i in range(19)]]; baja_ = [cara(ex + s * (-.0155 + .031 * t), ZO - .0065 * math.sin(math.pi * t)) for t in [i / 10 for i in range(11)]]
        for l, r in ((raya, .0019), (baja_, .0013)): pesar(tubo('raya', l, r, 'kohl', False, 5, [r * (1.1 - .7 * i / len(l)) for i in range(len(l))]), cabeza)
LLAVE = ('########', '........', '######..', '#....#..', '#.##.#..', '#..#.#..', '####.#.#', '........', '########')
def llave(col, fila): return LLAVE[fila][col % 8] == '#'
def greca(nombre, borde, ancho, vueltas, peso, cierra, fondo, oro):
    """Cinta con la llave griega. borde(u) da el punto y la dirección hacia la que crece. Va sobre una cuadrícula, así el dibujo sale con el borde limpio."""
    nv = len(LLAVE); nu = vueltas * 8
    def f(u, v): p, d = borde(u); return p + d * ancho * v
    o = rejilla(nombre, f, nu, nv, fondo, cierra); o.data.materials.append(sastre.MATS[oro])
    assert len(o.data.polygons) == nu * nv  # las caras salen por columnas
    for c in o.data.polygons: c.material_index = int(llave(c.index // nv, c.index % nv))
    pesar(o, peso)
def cana(l, hueso, sig, t0, t1, sep, abre=lambda t: 0, nu=40, nv=14):
    """Superficie que ciñe un miembro. u=0 mira hacia delante."""
    h, c = H[f'{hueso}_{l}'], H[f'{sig}_{l}']; d = (c - h).normalized(); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); L = (c - h).length; R = []
    for i in range(nu):
        r = x * math.cos(2 * math.pi * i / nu) + y * math.sin(2 * math.pi * i / nu); R.append([(k[3] if (k := arbol.ray_cast(h + d * L * mezcla(t0, t1, j / nv), r))[0] else .05) for j in range(nv + 1)])
    for _ in range(3): R = [[max(R[i][j], (R[i - 1][j] + R[(i + 1) % nu][j] + R[i][max(0, j - 1)] + R[i][min(nv, j + 1)]) / 4) for j in range(nv + 1)] for i in range(nu)]
    eje = lambda p: h + d * (p - h).dot(d)
    return lisa([[h + d * L * mezcla(t0, t1, j / nv) + (x * math.cos(2 * math.pi * i / nu) + y * math.sin(2 * math.pi * i / nu)) * (min(.12, R[i][j]) + sep + abre(j / nv)) for j in range(nv + 1)] for i in range(nu)], lambda p: p - eje(p))
def fuera_piel(p, sep): q, n = arbol.find_nearest(p)[:2]; return p + n * max(0, sep - (p - q).dot(n))
def usej_placas(oro, esmalte, ancho=.262, baja=.062, barras=0):
    """Collar ancho egipcio de dos filas de esmaltes entre tres cercos de oro. Devuelve su superficie y sus pesos. baja = cuánto cae por debajo del hombro. barras: en vez de esas dos filas, una sola de barras anchas, tantas por cada cuarto de vuelta."""
    NA, NF = 72, 10; zd, zt_ = ZH - baja, ZH - baja + .010; hombro = caer(ancho - .027, -.02, .022)
    yd, yt = arbol.ray_cast(V((.05, -.8, zd)), V((0, 1, 0)))[0].y - .020, arbol.ray_cast(V((.05, .8, zt_)), V((0, -1, 0)))[0].y + .056
    def rigido_(i, j):  # un cono del cuello a un borde ovalado que descansa en el pecho, los hombros y la espalda
        a, v = 2 * math.pi * i / NA, j / NF; c, n = math.cos(a), math.sin(a); dentro = V((.116 * n, H['neck_01'].y + .006 - .112 * c, ZN + .004 - .020 * max(0, c))); fuera = V((ancho * n, (yd if c > 0 else yt) * abs(c), mezcla(hombro, zd if c > 0 else zt_, c * c))); return dentro.lerp(fuera, v)
    P = [[rigido_(i, j) for j in range(NF + 1)] for i in range(NA)]
    suaviza = lambda P: [[(P[i - 1][j] + P[(i + 1) % NA][j] + P[i][j - 1] + P[i][j + 1]) / 4 if 0 < j < NF else (P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % NA][j]) / 4 for j in range(NF + 1)] for i in range(NA)]
    for _ in range(14): P = [[fuera_piel(p, .013) for p in f_] for f_ in suaviza(P)]
    for _ in range(5): P = suaviza(P)  # sin la arruga que deja la clavícula
    usej_ = lisa(P, lambda p: V((p.x, p.y, .25))); hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
    chapa('usej', usej_, esmalte, hombros, NA, NF)
    for v, an in ((.045, .020), (.42, .013), (.93, .032))[::1 + bool(barras)]: relieve('usej_r', usej_, vuelta(v, 72), an, oro, hombros, .0085, True)
    for i in range(4 * barras): relieve('usej_t', usej_, recta(((i + .5) / (4 * barras), .08), ((i + .5) / (4 * barras), .90), 4), lambda t: .008 + .007 * t, oro, hombros, .0055)
    for i in range(0 if barras else 44):
        if min(i, 44 - i) > 1: relieve('usej_t', usej_, recta((i / 44, .08), (i / 44, .40), 2), .0048, oro, hombros, .0062)
        if min(i, 44 - i) > 1: relieve('usej_t', usej_, recta(((i + .5) / 44, .44), ((i + .5) / 44, .88), 3), .0055, oro, hombros, .0062)
    return usej_, hombros
# --- hojas y ramas de laurel en relieve sobre una prenda. eje(p) es el punto de dentro del que sale la superficie
def cerca(sups, p, eje): q, n = min((t.find_nearest(p)[:2] for t in sups), key=lambda k: (p - k[0]).length); return q, n if n.dot(q - eje(q)) > 0 else -n
def hoja(c, d, L, W, sups, peso, eje, alto=.0045, nombre='hoja', mat='oro'):
    _, n = cerca(sups, c, eje); d = (d - n * d.dot(n)).normalized(); lat = n.cross(d)
    def f(u, v): w = 2 * u - 1; q, m = cerca(sups, c + d * L * v + lat * w * W * max(.02, math.sin(math.pi * min(1, v * .92 + .06))) ** .8, eje); return q + m * (.001 + alto * (1 - .75 * abs(w)) * (1 - .5 * v))
    pesar(rejilla(nombre, f, 4, 5, mat), peso)
def rama(pts, n, L, W, sups, peso, eje, abre=38, r=.0028, t0=.12, alto=.0045, mat='oro'):
    """Tallo que pasa por pts, con n pares de hojas y una en la punta."""
    P = [V([tramo([p[k] for p in pts], i / 16) for k in range(3)]) for i in range(17)]; P = suave(P, 3); Q = [cerca(sups, p, eje) for p in P]
    pesar(tubo('tallo', [q + m * .002 for q, m in Q], r, mat, False, 5), peso)
    for i in range(n):
        t = mezcla(t0, .88, i / max(1, n - 1)); k = min(15, int(t * 16)); d = (P[k + 1] - P[k]).normalized(); m = Q[k][1]; e = 1 - .25 * t
        for s in (1, -1): hoja(P[k].lerp(P[k + 1], t * 16 - k), Matrix.Rotation(math.radians(abre * s), 3, m) @ d, L * e, W * e, sups, peso, eje, alto, mat=mat)
    hoja(P[-1], P[-1] - P[-2], L * .85, W * .85, sups, peso, eje, alto, mat=mat)
def manto_hombros(FILAS, sups, tope=.105):
    """Tela que rodea los hombros. tope es hasta dónde, más allá del hombro, mira qué hay debajo. FILAS = [(canto del cuello, canto de fuera)], de un extremo al otro; se aparta de lo que haya debajo."""
    NU, NV, hx = 40, 120, H['upperarm_l'].x; CE = V((0, .010, ZH - .16))
    def curva(k, t): x = t * (len(FILAS) - 1); i = min(len(FILAS) - 2, int(x)); f = x - i; p = [V(FILAS[max(0, min(len(FILAS) - 1, i + j))][k]) for j in (-1, 0, 1, 2)]; return (p[1] * 2 + (p[2] - p[0]) * f + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * f * f + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * f ** 3) / 2
    DIR = [[curva(0, j / NV).lerp(curva(1, j / NV), i / NU) - CE for j in range(NV + 1)] for i in range(NU + 1)]
    def choca(d):  # lo que sobresale el cuerpo vestido en esa dirección, sin seguir el brazo más allá del hombro
        n = d.normalized(); L = min(d.length + tope - .005, (hx + tope) / max(.01, abs(n.x))); return max([min(L, d.length) * .85, *[(k[0] - CE).length for t in (arbol, *sups) if (k := t.ray_cast(CE + n * L, -n, L * .5))[0]]]) + .010
    SU = [[choca(d) for d in f] for f in DIR]; blando = lambda R: [[sum(R[max(0, min(NU, i + a))][max(0, min(NV, j + b))] for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (0, 2), (0, -2))) / 7 for j in range(NV + 1)] for i in range(NU + 1)]; RR = SU
    for _ in range(14): RR = [[max(a, b) for a, b in zip(*f)] for f in zip(SU, blando(RR))]
    for _ in range(3): RR = blando(RR)
    return lisa([[CE + DIR[i][j].normalized() * RR[i][j] for j in range(NV + 1)] for i in range(NU + 1)], lambda p: p - CE, False)
def peso_hombros(p):
    """La tela sigue al hombro solo a medias, para que no se estire al levantar el brazo."""
    w = {}
    for k, x in pesos_cuerpo(p).items(): k = 'clavicle_' + k[-1] if k.startswith(('lowerarm', 'hand')) else k; w[k] = w.get(k, 0) + x
    r = {'spine_03': .30 + w.pop('neck_01', 0) * .7}
    for k, x in w.items(): r[k] = r.get(k, 0) + .7 * x * (.55 if k.startswith('upperarm') else 1); 
    for l in 'lr': r['clavicle_' + l] = r.get('clavicle_' + l, 0) + .7 * .45 * w.get('upperarm_' + l, 0)
    return r
def interpola(pts, x):  # pts = [(x, y...)], ordenados
    for a, b in zip(pts, pts[1:]):
        if x <= b[0]: t = max(0, (x - a[0]) / (b[0] - a[0])); return [mezcla(p, q, t) for p, q in zip(a[1:], b[1:])]
    return list(pts[-1][1:])
def cresta(lomo, F0, F1, alto_l, ancho_l, largo_c, CARM, B_, O_, n=2300):
    """Cresta de crin de proa a nuca sobre su soporte. lomo(f, h) da el punto del casco a f grados de la coronilla, levantado h, y hacia dónde sale."""
    SEC = [(1, 0), (.62, .35), (.62, .7), (1, 1), (-1, 1), (-.62, .7), (-.62, .35), (-1, 0)]
    def soporte(u, v): f = mezcla(F0, F1, v); x, h = SEC[round(u * 7)]; p, _ = lomo(f - 6 * h * (1 - v), alto_l(f) * h - .004 * (h == 0)); return p + V((x * ancho_l(f), 0, 0))
    o = rejilla('soporte', soporte, 7, 30, B_); pesar(o, cabeza)
    for u in (3 / 7, 4 / 7): pesar(tubo('soporte_r', [soporte(u, i / 30) for i in range(31)], .0036, O_, False, 5), cabeza)
    o = rejilla('proa', lambda u, v: (lambda p: V((p.x * (2 * u - 1), p.y, p.z)))(soporte(round(v * 3) / 7, 0)), 1, 3, O_); grosor(o, .003); pesar(o, cabeza)
    def crin_(f, t, x):  # cada cerda sale hacia fuera y se vence hacia la nuca
        p, r = lomo(f, alto_l(f) - .004); tg = V((0, r.z, -r.y)); L = largo_c(f); return p + r * L * t * (1 - .22 * t) + tg * L * (.16 * t + .42 * t * t) - V((0, 0, .035)) * t * t * paso(70, F1, f) + V((x * ancho_l(f) * (1 + .45 * math.sin(math.pi * min(1, t * .62))), 0, 0))
    o = rejilla('crin_alma', lambda u, v: crin_(mezcla(F0, F1, v), .90 * (1 - abs(2 * u - 1)) ** .8, math.copysign(.80, u - .5) * (1 - (1 - abs(2 * u - 1)) ** 6) * paso(-.02, .07, v)), 10, 40, 'crin'); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, k in enumerate(ca.data): k.color = (*(c * (.40 + .30 * (i // 11 % 2)) for c in CARM), 1)
    pesar(o, cabeza); puntas = []
    for i in range(n): f = random.uniform(F0, F1 if i > 160 else F0 + 3); x = random.uniform(-1, 1); t = random.uniform(.15, .74); a, b = crin_(f, t, x), crin_(f, min(1, t + .2), x); puntas.append((a, b - a + V((x * .012, 0, 0)), largo_c(f) * mezcla(.55, .36, t)))
    pesar(mechones('cresta', puntas, tuple(c * 1.25 for c in CARM), .0030, .006, .38), cabeza)
def nemes_real(oro, esmalte, gema, cobra=1., vuelo=1.15):
    """Tocado de faraón: franjas que salen en abanico de las sienes por la coronilla y bajan rectas hasta los hombros, con la diadema y la cobra erguida. vuelo: cuanto menor, antes se ensancha. Devuelve su superficie, los pesos y la fila de la frente."""
    ZF, ZP_ = ZO + .058, ZH + .058; YC = CR.y + .004; RX, RY = CX + .017, CY + .024; ZT_ = CR.z + CZ + .018
    NG, NB, NA_ = 96, 30, 40  # de lado a lado; filas bajo la frente; filas del abanico
    def bajo_(g_, t):  # t: 0 en la frente y 1 en el hombro. g_: 0 y 1 son los dos cantos de la cara
        z = mezcla(ZF, ZP_, t); rx = mezcla(RX, .206, t ** vuelo); ry = mezcla(RY, .158, t); yc = YC + .016 * paso(.3, 1, t)
        g0 = mezcla(mezcla(66, 72, paso(0, .22, t)), math.degrees(math.asin(.094 / .206)), paso(.30, .80, t)); a = math.radians(mezcla(g0, 360 - g0, g_)); k = 1 / (abs(math.sin(a)) ** 2.6 + abs(math.cos(a)) ** 2.6) ** (1 / 2.6); k = mezcla(1, k, paso(.2, .8, t)); return V((rx * k * math.sin(a), yc - ry * k * math.cos(a), z))
    YP = bajo_(0, 0).y
    def abanico_(g_, f):  # f: 0 mira hacia atrás y 1 llega a la frente
        ph = math.radians(168) * f; a = math.radians(mezcla(90, -90, g_)); d = V((math.sin(a), math.cos(a) * math.cos(ph), math.cos(a) * math.sin(ph))); o = V((0, YP - YC, 0)); A, B, C_ = RX, RY, ZT_ - ZF
        e = lambda v: V((v.x / A, v.y / B, v.z / C_)); p, q = e(o), e(d); b = p.dot(q); c = p.dot(p) - 1; s = (-b + math.sqrt(max(0, b * b - q.dot(q) * c))) / q.dot(q); return V((0, YC, ZF)) + o + d * s
    NEM = [[abanico_(i / NG, 1 - j / NA_) if j < NA_ else bajo_(i / NG, (j - NA_) / NB) for j in range(NA_ + NB + 1)] for i in range(NG + 1)]
    for _ in range(4): NEM = [[(NEM[i][max(0, j - 1)] + NEM[i][j] * 2 + NEM[i][min(NA_ + NB, j + 1)]) / 4 for j in range(NA_ + NB + 1)] for i in range(NG + 1)]
    nemes = lisa(NEM, lambda p: V((p.x, p.y - YC, max(0, p.z - ZF))), False); VF = NA_ / (NA_ + NB)
    cae = lambda p: {'head': (k := paso(ZH + .05, ZO - .04, p.z)), 'spine_03': 1 - k}
    chapa('nemes', nemes, esmalte, cae, 96, 70, 0, 0, 1, False, .006)
    def franja(v0, v1): S = lambda u, v, mas=0: nemes(u, mezcla(v0, v1, v), mas + .0042 * min(1, 5 * v, 5 - 5 * v)); chapa('franja', S, oro, cae, 96, 5, .0006, 0, 1, False, .003)
    for i in range(6): c = VF * (i + .62) / 6; franja(c - .026, c + .026)
    for i in range(5): c = mezcla(VF, 1, (i + .60) / 5); franja(c - .020, min(1, c + .020))
    for u in (.004, .996): relieve('nemes_b', nemes, [(u, mezcla(VF * .98, .998, i / 30)) for i in range(31)], .013, oro, cae, .010)
    relieve('nemes_p', nemes, [(i / 72, .994) for i in range(73)], .014, oro, cae, .009)
    def frente_(u, v, mas=0):  # diadema de oro de sien a sien
        a = (u - .5) * math.radians(150); z = ZF + .006 + (.5 - v) * .026; return V(((RX + .006 + mas) * math.sin(a), YC - (RY + .006 + mas) * math.cos(a), z))
    chapa('frontal', frente_, oro, cabeza, 64, 4, .002, 0, 1, False, .006)
    for v in (.05, .95): relieve('frontal_c', frente_, [(i / 64, v) for i in range(65)], .006, oro, cabeza, .006)
    fr = frente_(.5, .3, .004)  # cobra erguida: cuello, capucha abierta y cabeza
    CO = [fr + V(p) * cobra for p in ((0, .004, -.012), (0, -.010, .004), (0, -.020, .020), (0, -.019, .040), (0, -.014, .058), (0, -.018, .073), (0, -.034, .078), (0, -.050, .073))]
    CO = [CO[i].lerp(CO[i + 1], t / 4) for i in range(7) for t in range(4)] + [CO[-1]]; pesar(tubo('cobra', CO, .008, oro, False, 10, [cobra * (.0095 + .004 * math.exp(-((i - 24) / 3) ** 2) - .005 * paso(25, 28, i)) for i in range(29)]), cabeza)
    o = rejilla('capucha', lambda u, v: fr + cobra * V((.030 * math.sin(math.pi * v) ** .7 * (u * 2 - 1), -.022 + .010 * (u * 2 - 1) ** 2 + .006 * v, .008 + .060 * v)), 10, 12, oro); grosor(o, .005); pesar(o, cabeza)
    for s in (1, -1): esfera('cobra_o', CO[26] + cobra * V((s * .0085, -.001, .004)), .0032 * cobra, gema, cabeza)
    pesar(tubo('cobra_c', [V((0, *p)) for p in ((fr.y + .004, ZF + .034), (fr.y + .022, ZF + .064), (fr.y + .050, ZT_ + .002), (fr.y + .085, ZT_ + .006))], .008, oro, False, 8, [.010, .009, .008, .004]), cabeza)
    return nemes, cae, VF
def falda_corta(ZF_, NP):
    """Falda de la cintura a la altura ZF_, con NP pliegues, que cae por fuera de los muslos. Con pl=0 da la superficie lisa."""
    PIERNA = [[0.] * 72 for _ in range(12)]
    for j in range(12):  # lo que sobresalen los muslos a cada altura, para que la tela caiga por fuera
        z = mezcla(1.03, ZF_, j / 11); r = [min(.235, radio(2 * math.pi * i / 72, z, 0)) for i in range(72)]; r = [max(r[(i + k) % 72] for k in (-1, 0, 1)) for i in range(72)]; PIERNA[j] = [max(PIERNA[j - 1][i] if j else 0, sum(r[(i + k) % 72] for k in range(-3, 4)) / 7) for i in range(72)]
    def muslo(a, v): x, y = a / (2 * math.pi) * 72 % 72, max(0, min(.999, v)) * 11; i, j = int(x), int(y); f = lambda j: mezcla(PIERNA[j][i], PIERNA[j][(i + 1) % 72], x - i); return mezcla(f(j), f(j + 1), y - j)
    def falda(u, v, mas=0, pl=1):
        a = 2 * math.pi * u; z = mezcla(1.100, ZF_, v); r0 = talle(a, max(z, ZC)) + .012; r1 = 1 / math.hypot(math.sin(a) / .238, math.cos(a) / .180); r = max(mezcla(r0, max(r0 + .010, r1), v ** .85), (muslo(a, (1.03 - z) / (1.03 - ZF_)) + .004) * paso(.15, .5, v))
        f = (u * NP) % 1; return cen(a, r + pl * (.004 + .013 * v ** .7) * ((f / .80 if f < .80 else (1 - f) / .20) - .45) + (1 - pl) * .006 + mas, z)
    return falda
def empeine(l):
    """Malla de lado a lado del pie y de los dedos al tobillo, para tender las tiras de una sandalia."""
    pl = [v.co for v in base.vertices if v.co.x * (1 if l == 'l' else -1) > 0 and v.co.z < .10]; y0, y1 = min(p.y for p in pl), H['foot_' + l].y - .028; PI = []
    for i in range(25):
        PI.append([])
        for j in range(17):
            y = mezcla(y0 + .035, y1, j / 16); xs = [p.x for p in pl if abs(p.y - y) < .012 and p.z < .05]; c = V(((min(xs) + max(xs)) / 2, y, .012)); r = V((math.cos(math.pi * i / 24), 0, math.sin(math.pi * i / 24))); k = arbol.ray_cast(c + r * .16, -r); PI[-1].append((k[0] if k[0] and (k[0] - c).dot(r) > 0 else c + r * .04) + r * .004)
    for _ in range(4): PI = [[(PI[max(0, i - 1)][j] + PI[min(24, i + 1)][j] + PI[i][max(0, j - 1)] + PI[i][min(16, j + 1)]) / 4 if 0 < i < 24 else PI[i][j] for j in range(17)] for i in range(25)]; PI = [[(q_ := arbol.find_nearest(p))[0] + q_[1] * max(.004, (p - q_[0]).dot(q_[1])) for p in f_] for f_ in PI]
    return lisa(PI, lambda p: V((0, 0, 1)) + V((p.x - H['foot_' + l].x, 0, 0)) * 8, False)
def tira(filas, sups, sep, nu, nv, vueltas=10):
    """Paño que ciñe el cuerpo entre dos cantos, dados con unos pocos puntos."""
    def linea(k, t): x = t * (len(filas) - 1); i = min(len(filas) - 2, int(x)); f = x - i; p = [V(filas[max(0, min(len(filas) - 1, i + j))][k]) for j in (-1, 0, 1, 2)]; return (p[1] * 2 + (p[2] - p[0]) * f + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * f * f + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * f ** 3) / 2
    P = [[linea(0, j / nv).lerp(linea(1, j / nv), i / nu) for j in range(nv + 1)] for i in range(nu + 1)]
    def fuera(p, pega=False):  # lo que más sobresalga ahí, piel u otra prenda
        q, n = arbol.find_nearest(p)[:2]; d = sep + max([0, *[(k[0] - q).dot(n) for t in sups if (k := t.ray_cast(q + n * .07, -n, .07))[0]]]); return q + n * (d if pega else max(d, (p - q).dot(n)))
    P = [[fuera(p, True) for p in f] for f in P]
    for _ in range(vueltas): P = [[fuera((P[i][max(0, j - 1)] + P[i][min(nv, j + 1)] + P[i][j]) / 3) for j in range(nv + 1)] for i in range(nu + 1)]
    for _ in range(3): P = [[(P[i][max(0, j - 1)] + P[i][j] * 2 + P[i][min(nv, j + 1)]) / 4 for j in range(nv + 1)] for i in range(nu + 1)]
    return lisa(P, lambda p: p - V((0, -.02, min(p.z, ZH - .10))), False)
def flecha_egipcia(M, w):
    """Flecha: culatín de hueso, emplumado de hoja y astil oscuro. El origen es el culatín y va hacia -z."""
    pesar(torno('culatin', [(0, 0), (.0062, 0), (.0066, -.012), (.0050, -.016)], 8, 'vane', M), w); pesar(torno('astil', [(.0052, -.014), (.0052, -.66), (0, -.66)], 7, 'astil', M), w)
    for z in (-.020, -.158): pesar(torno('atado', [(.0052, z + .008), (.0078, z + .006), (.0078, z - .006), (.0052, z - .008)], 8, 'bronce_f', M), w)
    for a in (0, math.pi):
        r = V((math.cos(a), math.sin(a), 0)); t = V((-r.y, r.x, 0)); o = rejilla('pluma', lambda u, v: M @ (r * (.004 + u * .026 * math.sin(math.pi * (.06 + .90 * v)) ** .75) + V((0, 0, -.028 - .120 * v)) + t * .0012 * math.sin(v * 40)), 2, 10, 'vane'); grosor(o, .0018); pesar(o, w)
def arco_egipcio(oro, pala_, puno, hueso='hand_l', ALTO=.70):
    """Arco con casquillos y una cinta de oro en espiral. Las palas y la cuerda llevan huesos propios para poder tensarlo; hueso es el que lleva el puño."""
    q = agarre('l'); ej = (q.to_3x3() @ V((0, 0, 1))).normalized(); fr = (H['middle_01_l'] - H['hand_l']).normalized(); fr = (fr - ej * fr.dot(ej)).normalized(); lat = ej.cross(fr); C0 = q.translation; ALTO = .70
    def tabla(t, *ps): i = next((k for k in range(len(ps) - 2) if t <= ps[k + 1][0]), len(ps) - 2); (a, x), (b, y) = ps[i:i + 2]; k = max(0, min(1, (t - a) / (b - a))); return mezcla(x, y, k * k * (3 - 2 * k) * .35 + k * .65)
    atras = lambda t: tabla(t, (0, 0), (.30, .004), (.55, .020), (.70, .044), (.82, .070), (.94, .109), (1, .143)); gordo = lambda t: tabla(t, (0, .0205), (.20, .0195), (.55, .0195), (.72, .0165), (.90, .0110), (1, .0075)); eje_ = lambda t, s: C0 + ej * s * ALTO * t - fr * atras(t)
    def pala(t, a, s, mas=0): g = (eje_(min(1, t + .01), s) - eje_(max(0, t - .01), s)).normalized(); n = (fr - g * fr.dot(g)).normalized(); return eje_(t, s) + (n * math.cos(a) + lat * math.sin(a)) * (gordo(t) + mas)
    mano = lambda p: {hueso: 1}; pesar(rejilla('puno', lambda u, v: (lambda t: pala(abs(t), 2 * math.pi * u, 1 if t > 0 else -1, .0015 + .0014 * abs(math.sin(9 * math.pi * v + 2 * math.pi * u))))(mezcla(-.142, .142, v)), 16, 34, puno, True), mano)
    for s, h in ((1, 'arco_a'), (-1, 'arco_b')):
        w = lambda p, h=h: {h: 1}; pesar(rejilla('pala', lambda u, v: pala(mezcla(.16, .965, v), 2 * math.pi * u, s), 12, 40, pala_, True), w)
        pesar(rejilla('espiral', lambda u, v: (lambda t: pala(t, 2 * math.pi * 2.6 * ((t - .50) / .47) ** .85 * s + (u - .5) * 2.9 * min(1, v * 7 + .02) + 1.2, s, .0026 * min(1, 6 * u, 6 - 6 * u) + .0002))(mezcla(.50, .975, v)), 8, 90, oro), w)
        pesar(rejilla('casquillo', lambda u, v: (lambda i: pala((.135, .135, .142, .165, .170, .182, .187, .208, .214, .214)[i], 2 * math.pi * u, s, (0, .005, .0085, .0085, .005, .005, .0085, .0085, .005, 0)[i]))(round(v * 9)), 20, 9, oro, True), mano)
        esfera('cabo', eje_(.985, s), .0135, oro, w, (1, 1, 1.35)); m_, e_ = C0 - fr * .143, eje_(.975, s) - fr * .008; g = (m_ - e_).normalized(); x = g.orthogonal().normalized(); y = g.cross(x)  # media cuerda: solo tiene vértices en las puntas, así siempre queda recta
        pesar(rejilla('cuerda', lambda u, v: (e_ if v < .5 else m_) + (x * math.cos(2 * math.pi * u) + y * math.sin(2 * math.pi * u)) * .0032, 6, 1, oro, True), lambda p, h=h: {'cuerda' if (p - m_).length < .02 else h: 1})
    sc['arco'] = [*C0, *ej, *fr, ALTO, .143]
# --- costura fina: lo cosido encima de una prenda la sigue. Quien use linea o cincha define el material hilo_p.
def lana(p):
    """Pesos del cuerpo repartidos alrededor, para que lo cosido encima se doble con la guerrera sin arrugarse."""
    w = {}
    for d in ((0, 0, 0), (.035, 0, 0), (-.035, 0, 0), (0, 0, .035), (0, 0, -.035), (.02, 0, .02), (-.02, 0, .02), (.02, 0, -.02), (-.02, 0, -.02)):
        for k, x in pesos_cuerpo(p + V(d)).items(): w[k] = w.get(k, 0) + x
    return w
def como(o):
    """Los mismos pesos que el punto más cercano de otra pieza."""
    kd_ = KDTree(len(o.data.vertices)); [kd_.insert(v.co, v.index) for v in o.data.vertices]; kd_.balance(); g = [x.name for x in o.vertex_groups]
    return lambda p: {g[x.group]: x.weight for x in o.data.vertices[kd_.find(p)[1]].groups}
tramo2 = lambda P, t: (lambda k, i: (mezcla(P[i][0], P[i + 1][0], k - i), mezcla(P[i][1], P[i + 1][1], k - i)))(k := max(0, min(.99999, t)) * (len(P) - 1), int(k))  # punto de una quebrada
def fijo(p, w=lana): k = w(p); return lambda q: k  # pieza rígida: todos sus puntos siguen al mismo sitio
def saca(o):
    """Una lámina abierta tiene que mirar hacia fuera: del revés, el horneado la tomaría por un hueco y la dejaría negra."""
    if sum(f.normal.dot(V((f.center.x * .6, f.center.y, 0))) for f in o.data.polygons) < 0: o.data.flip_normals()
    return o
def linea(nombre, P, mat='hilo_p', r=.0013, peso=lana, cierra=False): return pesar(tubo(nombre, P, r, mat, cierra, 4), peso)
def cincha(nombre, P, ancho, mat, sup, alto=.006, cierra=False, peso=lana, hilos=True, pega=True):
    """Correa plana que sigue los puntos P apoyada en una prenda, con su pespunte."""
    n = len(P); Q, N = [], []
    for p in P: q, m = sup.find_nearest(p)[:2]; m = m if m.dot(p - V((0, 0, p.z))) > 0 else -m; Q.append(q if pega else p); N.append(m)
    for _ in range(4): N = [(N[max(0, i - 1)] + N[i] * 2 + N[min(n - 1, i + 1)]).normalized() for i in range(n)]
    for _ in range(3): Q = [(Q[max(0, i - 1)] + Q[i] * 2 + Q[min(n - 1, i + 1)]) / 4 if 0 < i < n - 1 else Q[i] for i in range(n)]
    lat = [(Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]).cross(N[i]).normalized() for i in range(n)]; F = [(-.5, -1.8), (-.5, .55), (-.42, 1), (0, 1.1), (.42, 1), (.5, .55), (.5, -1.8)]
    pesar(saca(rejilla(nombre, lambda u, v: (lambda i, k: Q[i] + lat[i] * ancho * k[0] + N[i] * (alto * k[1] + .002))(round(u * (n - 1)), F[round(v * 6)]), n - 1, 6, mat)), peso)
    for s in (1, -1) if hilos else (): linea(nombre + '_h', [Q[i] + lat[i] * ancho * .38 * s + N[i] * (alto * 1.05 + .002) for i in range(n)], peso=peso)
    return Q, N, lat
def marco_h(p, n, t, w, h, mat, peso, r=.0042, pua=True):
    """Hebilla rectangular: t es hacia dónde corre la correa."""
    n = n.normalized(); t = (t - n * t.dot(n)).normalized(); s = n.cross(t); e = lambda a, b, c=0: p + t * a + s * b + n * c
    L = [(-w, -h * .7), (-w, h * .7), (-w * .8, h), (w * .8, h), (w, h * .7), (w, -h * .7), (w * .8, -h), (-w * .8, -h)]
    pesar(tubo('hebilla', [e(a, b) for (a, b), (c, d) in zip(L, L[1:] + L[:1]) for a, b in ((a, b), ((a + c) / 2, (b + d) / 2))], r, mat, True, 8), peso)
    if pua: pesar(tubo('pua', [e(-w * .1, 0, .001), e(w * .5, 0, .004), e(w * 1.05, 0, .003)], r * .55, mat, False, 6), peso)
def bota_cordones(l, cuero, suela, cordon, ojete):
    """Bota de trabajo o de campaña: puntera cosida, cordones por el empeine y suela gruesa. La caña la pone cada uno."""
    escarpe(l, cuero, 0); ES = piezas[-1]; PI = ES.data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
    for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.30, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.24, 1.36, paso(-.05, .02, v.co.y)) + .010))
    PI = [v.co for v in ES.data.vertices]; yt = max(p.y for p in PI); AE = superficie('escarpe_' + l)[0]; xc = sum(p.x for p in PI if p.y < -.12) / sum(p.y < -.12 for p in PI); pie_ = lambda p, l=l: {'foot_' + l: 1}
    baja = lambda x, y, h=.001: (lambda q: q[0] + V((0, 0, h)) if q[0] else None)(AE.ray_cast(V((x, y, .25)), V((0, 0, -1)))); yp = min(p.y for p in PI) + .078
    pesar(tubo('puntera', [q for x in range(-36, 37, 4) if (q := baja(xc + x * .001, yp + .000012 * x * x))], .0020, cuero, False, 4), lambda p, l=l: {'ball_' + l: 1})
    for x in (.021, -.021): pesar(tubo('ojetera', [q for i in range(9) if (q := baja(xc * .45 + H['foot_' + l].x * .55 + x, yp + .030 + .062 * i / 8))], .0026, cuero, False, 4), pie_)
    for i in range(4):
        y = yp + .040 + .0155 * i; x0 = xc * .45 + H['foot_' + l].x * .55
        for a in (1, -1):
            if (P := [q for t in range(7) if (q := baja(x0 + a * mezcla(-.017, .017, t / 6), y + .0155 * t / 6, .0028))]): pesar(tubo('cordon', P, .0021, cordon, False, 5), pie_); esfera('ojete', P[0], .0036, ojete, pie_, (1, 1, .6))
    ya, NS = min(p.y for p in PI), 26; bajos = [p for p in PI if p.z < .06]; CO = []  # la suela sigue el contorno del zapato y sobresale un dedo
    for i in range(NS):
        y = mezcla(ya + .016, yt - .012, i / (NS - 1)); f = [p.x for p in bajos if abs(p.y - y) < .012]; CO.append((y, min(f), max(f)))
    for _ in range(3): CO = [tuple((CO[max(0, i - 1)][k] + 2 * CO[i][k] + CO[min(NS - 1, i + 1)][k]) / 4 for k in range(3)) for i in range(NS)]
    lazo = [V((b + .005, y, 0)) for y, _, b in CO] + [V((mezcla(CO[-1][2], CO[-1][1], t), yt + .004, 0)) for t in (.2, .5, .8)] + [V((a_ - .005, y, 0)) for y, a_, _ in CO[::-1]] + [V((mezcla(CO[0][1], CO[0][2], t), ya - .004 - .016 * math.sin(math.pi * t) ** .8, 0)) for t in (.15, .35, .5, .65, .85)]; cs = sum(lazo, V()) / len(lazo)
    corte_ = [(0, .034), (.95, .034), (1, .031), (1, .016), (.97, .014), (.985, .012), (.985, .001), (0, .001)]
    pesar(rejilla('suela', lambda u, v: (lambda c, p: cs + (p - cs) * c[0] + V((0, 0, c[1])))(corte_[round(v * 7)], lazo[round(u * len(lazo)) % len(lazo)]), len(lazo), 7, suela, True), lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)})
    return xc, yp  # centro y final de la puntera
def estrella(p, n, r, mat, peso, alto=.35, sube=V((0, 0, 1)), k=.42):
    """Estrella de cinco puntas en relieve, con sus aristas."""
    n = n.normalized(); s = (sube - n * sube.dot(n)).normalized(); d = s.cross(n); bm = bmesh.new(); c = bm.verts.new(p + n * r * alto)
    a = [(r if i % 2 == 0 else r * k) for i in range(10)]; B1 = [bm.verts.new(p + (s * math.cos(i * math.pi / 5) + d * math.sin(i * math.pi / 5)) * a[i] + n * r * .10) for i in range(10)]; B0 = [bm.verts.new(v.co - n * r * .22) for v in B1]
    for i in range(10): j = (i + 1) % 10; bm.faces.new((c, B1[i], B1[j])); bm.faces.new((B1[i], B0[i], B0[j], B1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return pesar(objeto('estrella', bm, mat, False), peso)
# --- telas y chapas con un dibujo en blanco y negro que hornear.py tiñe
def lienzo_(n, w, h): im = Image.new('L', (w * 2, h * 2)); return im, ImageDraw.Draw(im), lambda *p: [(x * 2, y * 2) for x, y in p], lambda: im.resize((w, h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{n}.png')
def lobulo(d, e, x, y, g, L, w):
    """Hoja en forma de gota: nace en (x, y) hacia g grados (0 = arriba) y acaba redonda."""
    r = math.radians(g); u, n = (math.sin(r), -math.cos(r)), (math.cos(r), math.sin(r)); P = [(t, w * math.sin(math.pi * min(1, t * .62 + .06)) if t < .86 else w * .95 * math.sqrt(max(0, 1 - ((t - .86) / .14) ** 2))) for t in [i / 14 for i in range(15)]]
    d.polygon(e(*[(x + u[0] * L * t + n[0] * k, y + u[1] * L * t + n[1] * k) for t, k in P], *[(x + u[0] * L * t - n[0] * k, y + u[1] * L * t - n[1] * k) for t, k in reversed(P)]), fill=255)
def acanto(d, e, x, y, s, k, g0=4):
    """Hoja de acanto que sale del tallo en (x, y) hacia el lado s, sube y se vence hacia fuera; k es su largo."""
    px, py, g, l = x, y, g0, []
    for i in range(10): l.append((px, py, g)); r = math.radians(g); px += s * math.sin(r) * k / 9; py -= math.cos(r) * k / 9; g += 6.5
    d.line(e(*[q[:2] for q in l]), fill=255, width=round(.12 * k * 2), joint='curve')
    for i, giro, L, w in ((2, 62, .42, .115), (4, 58, .44, .125), (6, 54, .38, .115), (3, -34, .36, .10), (6, -44, .40, .115), (8, 40, .30, .10), (8, -8, .34, .11)): lobulo(d, e, l[i][0], l[i][1], s * (l[i][2] + giro), L * k, w * k * .86)
def pano(nombre, P, celda, peso, k=0, entero=False):
    """Tela o chapa por una malla de puntos P[u][v]. celda(i, j) da el material y, si lleva dibujo, la función que dice su sitio en él: (columna, fila) -> (x, y)."""
    nu, nv = len(P) - 1, len(P[0]) - 1; o = rejilla(nombre, lambda u, v: P[round(u * nu)][round(v * nv)], nu, nv, 'blanco'); assert len(o.data.polygons) == nu * nv
    nombres = []; ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER'); o.data.materials.clear()
    for c in o.data.polygons:
        i, j = divmod(c.index, nv); mat, f = celda(i, j)
        if mat not in nombres: nombres.append(mat); o.data.materials.append(sastre.MATS[mat])
        c.material_index = nombres.index(mat)
        for q in c.loop_indices if f else ():
            p = o.data.vertices[o.data.loops[q].vertex_index].co; a, b = min(((a, b) for a in (i, i + 1) for b in (j, j + 1)), key=lambda t: (P[t[0]][t[1]] - p).length); x, y = f(a, b); ca.data[q].color = (x, 1 - y, 0, 1)
    if entero:  # se despliega en la textura de una pieza por cara, sin costuras: en una tela clara se verían
        pl = o.data.color_attributes.new('pliego', 'FLOAT_COLOR', 'CORNER'); U = [largos([f_[j] for f_ in P]) for j in range(nv + 1)]; L = [largos(f_) for f_ in P]; m = len(o.data.polygons)
        for c in o.data.polygons:
            i, j = divmod(c.index, nv)
            for q in c.loop_indices: p = o.data.vertices[o.data.loops[q].vertex_index].co; a, b = min(((a, b) for a in (i, i + 1) for b in (j, j + 1)), key=lambda t: (P[t[0]][t[1]] - p).length); pl.data[q].color = (5 + U[b][a] - U[b][-1] / 2, 5 - sum(l[b] for l in L) / len(L), 1, 1)  # más 5, que un color negativo se queda en cero
    if k: grosor(o, k)
    if entero:  # detrás de la cara van la de dentro, que se ve poco y gasta la mitad, y el canto, que va aparte
        for c in list(o.data.polygons)[m:]:
            for q in c.loop_indices: x = o.data.color_attributes['pliego'].data[q]; x.color = (x.color[0], x.color[1], .5 if c.index < 2 * m else 0, 1)
    pesar(o, peso); return o
arbol_de = lambda P: BVHTree.FromPolygons([p for f in P for p in f], [(i * len(P[0]) + j, (i + 1) * len(P[0]) + j, (i + 1) * len(P[0]) + j + 1, i * len(P[0]) + j + 1) for i in range(len(P) - 1) for j in range(len(P[0]) - 1)])
def largos(l): r = [0]; [r.append(r[-1] + (b - a).length) for a, b in zip(l, l[1:])]; return r
def fin(brazos=.1, piernas=False, torso=True, craneo_=None, tapa=None, extras=('Eyes', 'Eyebrows', 'Eyelashes', 'Hair')):
    """Quita la piel que tapa la ropa (brazos: 1 es el codo y 2 la muñeca; craneo_: altura sobre los ojos), y guarda."""
    hundir()
    calzado = any(o.name.startswith('escarpe_') for o in piezas)  # el pie de dentro sobra y asomaría
    quitar(cuerpo, lambda p: calzado and p.z < .10 or torso and ZC - .02 < p.z < ZH - .10 and abs(p.x) < H['upperarm_l'].x + .02 and por_brazo(p) < .1 or brazos > .5 and ZC - .1 < p.z < ZN - .04 and por_brazo(p) < brazos or piernas and .12 < p.z < ZC + .02 and abs(p.x) < .34 or craneo_ is not None and p.z > ZO + craneo_ or tapa is not None and tapa(p))
    terminar(extras); ver_prueba()
