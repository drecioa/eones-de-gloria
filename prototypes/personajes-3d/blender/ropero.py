# Ropero: prendas, cascos, armas y escudos completos para vestir a un personaje en unas pocas líneas. Todo es geometría propia.
import sastre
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
    'pelo_n': ('pelo', (.005, .004, .004), (.026, .020, .018)), 'pelo_c': ('pelo', (.055, .026, .012), (.15, .080, .040)), 'pelo_r': ('pelo', (.24, .055, .014), (.50, .15, .045)), 'pelo_b': ('pelo', (.36, .22, .08), (.72, .50, .22)), 'pelo_g': ('pelo', (.30, .29, .27), (.62, .60, .56)),
}
class Paleta(dict):
    def __missing__(s, n): material(n, *PALETA[n]); return s[n]
sastre.MATS = Paleta(sastre.MATS)

# --- ayudas
def mira(p, d): return Matrix.Translation(p) @ V(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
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
def sombrero(mat, copa=.055, ala_=.10, alza=lambda a: 0, ribete=None, toquilla=None, alto=0, sep=.026, z=.056):
    """Copa y ala; alza(ángulo) levanta el borde."""
    concha('copa', mat, lambda g: ZO + z, sep + alto)
    def f(u, v): a = 2 * math.pi * u; k = alza(a); r = sep + ala_ * v * (1 - .55 * min(1, k / .10)); return V(((CX + r) * math.sin(a), CR.y - (CY + r) * math.cos(a), ZO + z + .004 + k * v ** 1.3))
    o = rejilla('ala', f, 96, 6, mat, True); grosor(o, .006); pesar(o, cabeza)
    if ribete: pesar(tubo('ala_r', [f(i / 96, 1) for i in range(96)], .007, ribete), cabeza)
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
def pistola(l='r', largo_=.26, r=.013, boca=1.25, culata=0):
    """Pistola o trabuco: el cañón sigue los dedos, así que apunta donde apunta el brazo."""
    m = en('hand_' + l); q = agarre(l); up = q.to_3x3() @ V((0, 0, 1)); d = (H['middle_01_' + l] - H['hand_' + l]).normalized(); d = (d - up * d.dot(up)).normalized(); c = q.translation + up * .045
    n = 12; pesar(tubo('canon', [c + d * mezcla(-.02, largo_, i / n) for i in range(n + 1)], r, 'hierro', False, 10, [r * (1 + (boca - 1) * max(0, i / n - .75) * 4) for i in range(n + 1)]), m)
    pesar(tubo('caja', [c + d * (largo_ * .62) - up * .012, c + d * .02 - up * .014, c - d * .035 - up * .030, c - d * .045 - up * .085], .017, 'madera', False, 8, [.012, .017, .019, .017]), m); esfera('pomo_p', c - d * .046 - up * .100, .021, 'oro', m); bloque('llave', 'oro', mira(c + d * .02 + up * .012, d), (.016, .030, .046), m, .004)
    for t in (.35, .60): pesar(tubo('fleje', [c + d * (largo_ * t - .006), c + d * (largo_ * t + .006)], r * 1.35, 'oro', False, 10), m)
    if culata: pesar(tubo('culata', [c - d * .03 - up * .02, c - d * culata * .6 - up * .035, c - d * culata - up * .060], .02, 'madera', False, 8, [.016, .020, .032]), m)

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
    o = rejilla('adarga', f, 24, 36, mat); inv = q.inverted()
    if dibujo: teñir(o, tinta, lambda p: dibujo((k := inv @ p).x / w, .44 - (k.y + .01) / alto))
    grosor(o, .010); pesar(o, BRAZO); pesar(tubo('adarga_r', [f(i / 16, 0) for i in range(16)] + [f(1, i / 26) for i in range(26)] + ([f(.5, 1)] if punta else [f(1 - i / 16, 1) for i in range(17)]) + [f(0, 1 - i / 26) for i in range(1, 26)], .011, ribete), BRAZO)
    if umbo: pesar(torno('umbo', [(0, comba + .050), (.040, comba + .042), (.062, comba + .012), (.082, comba + .002), (.084, comba - .010)], 32, umbo, q), BRAZO)
cruz = lambda a=.16, h=.40, g=.075: lambda x, y: abs(x) < a or abs(y - h) < g
def rayos(n, r0=.25, r1=.85): return lambda x, y: r0 < (r := math.hypot(x, y)) < r1 and abs(((math.atan2(y, x) * n / math.pi + 1) % 2) - 1) < .75 * (r1 - r) / (r1 - r0)

def fin(brazos=.1, piernas=False, torso=True, craneo_=None, tapa=None, extras=('Eyes', 'Eyebrows', 'Eyelashes', 'Hair')):
    """Quita la piel que tapa la ropa (brazos: 1 es el codo y 2 la muñeca; craneo_: altura sobre los ojos), y guarda."""
    quitar(cuerpo, lambda p: torso and ZC - .02 < p.z < ZH - .10 and abs(p.x) < H['upperarm_l'].x + .02 and por_brazo(p) < .1 or brazos > .5 and ZC - .1 < p.z < ZN - .04 and por_brazo(p) < brazos or piernas and .12 < p.z < ZC + .02 and abs(p.x) < .34 or craneo_ is not None and p.z > ZO + craneo_ or tapa is not None and tapa(p))
    terminar(extras); ver_prueba()
