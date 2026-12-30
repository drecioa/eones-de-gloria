# El globo de la Unión, el de Lincoln en la campaña aérea: seda barnizada con franja de estrellas, barras y el águila con su escudo, red de cuerda, aro de carga y barquilla de mimbre con colgaduras.
# Lo mueve aeronave.ts. Avanza hacia -y, con el origen en el suelo de la barquilla. Quien va a bordo se pone de pie en «puesto» y los fusiles disparan desde «boca».
from taller import OBRA
import bpy, bmesh, json, math, random
from PIL import Image, ImageDraw
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(9)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
# --- mimbre: tiras que pasan por encima y por debajo de los montantes
im = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(im)
for f in range(8):
    for c in range(-1, 5):
        x = c * 64 + (f % 2) * 32
        for k in range(14): d.rounded_rectangle((x + 3 + k * .5, f * 32 + 2 + k, x + 61 - k * .5, f * 32 + 30 - k), 12, fill=90 + k * 12)
im.convert('RGB').save(OBRA + '/mimbre.png')

material('seda', 'cuero', (.50, .38, .21), (.80, .67, .44), rug=(.34, .52)); material('azul_g', 'cuero', (.010, .026, .105), (.028, .070, .230), rug=(.34, .52)); material('rojo_g', 'cuero', (.23, .013, .011), (.46, .038, .030), rug=(.34, .52)); material('blanco_g', 'cuero', (.54, .50, .43), (.82, .78, .70), rug=(.36, .55))
material('oro_c', 'metal', (.40, .22, .05), (.78, .50, .15)); material('cuerda', 'tela', (.17, .11, .055), (.42, .30, .165)); material('mimbre', 'tela', (.090, .042, .016), (.17, .085, .034), dibujo='mimbre', tinta=(.60, .36, .15), realce=2.6); material('cuero_g', 'cuero', (.050, .020, .009), (.170, .074, .034))
material('lona_g', 'tela', (.26, .20, .125), (.50, .41, .27)); material('nogal', 'madera', (.085, .036, .014), (.24, .115, .048)); material('hierro_g', 'metal', (.045, .046, .050), (.17, .17, .18)); material('pano_r', 'tela', (.22, .012, .012), (.46, .034, .030)); material('pano_b', 'tela', (.54, .50, .43), (.82, .78, .70)); material('pano_a', 'tela', (.010, .024, .10), (.028, .066, .215))
FINOS = ['mimbre', 'cuero_g', 'lona_g', 'nogal', 'hierro_g', 'pano_r', 'pano_b', 'pano_a']; ACABADO['detalle'] = (3., FINOS)  # la barquilla es pequeña al lado de la seda: más sitio en la textura

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, p, q in (('globo', V(), V((0, 0, .3))), ('puesto', V((0, .03, .02)), V((0, 0, .3))), ('boca', V((0, -1.32, 1.17)), V((0, -.3, 0)))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = p, p + q; h.parent = rig.data.edit_bones['globo'] if n != 'globo' else None
bpy.ops.object.mode_set(mode='OBJECT')
W = lambda p: {'globo': 1}
def capas(o, mats, f):
    """Reparte materiales por las caras: f(columna, fila) da el número del suyo. Las columnas van con u y las filas con v."""
    o.data.materials.clear(); [o.data.materials.append(MATS[m]) for m in mats]
    for c in o.data.polygons: c.material_index = f(c.index)
    return pesar(o, W)

# --- seda: pera de 24 paños que se abomban entre costura y costura. v va de la válvula, 0, al cuello, 1
PF = [(0, 6.16), (.30, 6.13), (.74, 5.96), (1.22, 5.64), (1.55, 5.24), (1.69, 4.80), (1.64, 4.37), (1.40, 3.93), (1.02, 3.53), (.60, 3.17), (.27, 2.90), (.17, 2.62)]; PA = 24
def perfil(v):
    x = max(0, min(.99999, v)) * (len(PF) - 1); i = int(x); t = x - i; q = lambda k: V((*(PF[k] if 0 <= k < len(PF) else (-PF[1][0], PF[1][1]) if k < 0 else (.17, 2.28)), 0)); a, b, c, e = (q(i + k) for k in (-1, 0, 1, 2))
    return (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - e) * t * t + (b * 3 - a - c * 3 + e) * t ** 3) / 2
def S(u, v, mas=0):
    p = perfil(v); q = perfil(v + .004) - perfil(v - .004); n = V((-q.y, q.x)).normalized(); n = n if v < .02 or n.x > 0 or v > .9 else -n; a = 2 * pi * u; r = p.x * (1 + .022 * abs(sen(PA * a / 2)) ** .7 * paso(0, .12, v)) + n.x * mas
    return V((r * cos(a), r * sen(a), p.y + n.y * mas))
def a_z(z):
    a, b = 0., 1.
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if perfil(m).y > z else (a, m)
    return a
VA, VB = a_z(4.92), a_z(4.33); NU = PA * 4
capas(rejilla('corona', lambda u, v: S(u, mezcla(0, VA, v)), NU, 22, 'seda', True), ['seda'], lambda i: 0)
capas(rejilla('franja', lambda u, v: S(u, mezcla(VA, VB, v)), NU, 8, 'azul_g', True), ['azul_g'], lambda i: 0)
capas(rejilla('barras', lambda u, v: S(u, mezcla(VB, 1, v)), NU, 26, 'rojo_g', True), ['rojo_g', 'blanco_g'], lambda i: (i // 26 // 4) % 2)
for v in (VA, VB): relieve('ribete', S, vuelta(v, NU), .085, 'oro_c', W, .014, True)
for k in range(12):
    c = ((k + .5) / 12, (VA + VB) / 2); R = .23; ru, rv = R / (2 * pi * 1.68), R * (VB - VA) / .59; bm = bmesh.new(); o = bm.verts.new(S(*c, .030))
    P = [bm.verts.new(S(c[0] + ru * q * sen(a), c[1] - rv * q * cos(a), .018)) for a, q in ((pi * i / 5, .42 if i % 2 else 1) for i in range(10))]; [bm.faces.new((o, P[i], P[(i + 1) % 10])) for i in range(10)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    e = objeto('estrella', bm, 'blanco_g', False); [e.data.flip_normals() for _ in (0,) if e.data.polygons[0].normal.dot(V((cos(2 * pi * c[0]), sen(2 * pi * c[0]), 0))) < 0]; pesar(e, W)
# águila de oro con el escudo de la Unión, a los dos costados
for u0 in (0, .5):
    c = (u0, a_z(5.34)); sol_alado(lambda u, v, mas=0: S(u, v, mas + .035), (u0, c[1] - .035), .118, .105, .34, W, 3, 7, .0)
    esc = lambda u, v, m=.12: S(c[0] + (2 * u - 1) * .030 * (1 if v < .55 else max(.02, math.sqrt(max(0, 1 - ((v - .55) / .47) ** 2)))), c[1] + (v - .5) * .125, m + .03 * sen(pi * u))
    o = rejilla('escudo', esc, 21, 12, 'rojo_g'); grosor(o, -.05); capas(o, ['rojo_g', 'blanco_g', 'azul_g'], lambda i, o=o: 0)
    for q in o.data.polygons: i = q.index; q.material_index = 2 if i % 12 < 4 and i < 252 else (i // 12 // 3) % 2 if i < 252 else 0
    pesar(tubo('canto', [esc(0, k / 12) for k in range(13)] + [esc(1, 1 - k / 12) for k in range(13)], .022, 'oro_c', True, 6), W)
    b = S(c[0], c[1] - .085, .13); f = (S(*c, 1) - S(*c)).normalized(); t = V((0, 0, 1)).cross(f); arr = f.cross(t); pesar(torno('cabeza', [(0, .17), (.055, .15), (.085, .09), (.080, .02), (.10, -.08), (.12, -.16)], 14, 'blanco_g', mira(b, arr)), W); pesar(torno('pico', [(.050, 0), (.040, .06), (.020, .11), (0, .13)], 10, 'oro_c', mira(b + arr * .085 + t * .06, t - arr * .35)), W)

# --- red: rombos hasta medio globo y cuerdas rectas que bajan al aro
VR = a_z(3.88); ZA, RA = 2.50, .50; aro = lambda k, r=RA, z=ZA: V((r * cos(2 * pi * k), r * sen(2 * pi * k), z)); NR = 16
for s in (1, -1):
    for k in range(NR): pesar(tubo('red', [S(k / NR + s * 3 / NR * t, mezcla(.055, VR, t), .010) for t in [i / 26 for i in range(27)]], .0135, 'cuerda', False, 4), W)
for k in range(NR): a = k / NR; pesar(tubo('baja', [S(a, VR, .012), aro(a)], .015, 'cuerda', False, 5), W)
pesar(tubo('cincha', [S(k / NU, VR, .014) for k in range(NU)], .024, 'cuerda', True, 6), W); pesar(tubo('aro', [aro(k / 40) for k in range(40)], .042, 'nogal', True, 9), W)
for k in range(NR): p = aro(k / NR); pesar(tubo('nudo', [p + V((0, 0, -.05)), p + V((0, 0, .06))], .052, 'cuerda', False, 7), W)
pesar(torno('valvula', [(0, .13), (.10, .13), (.12, .09), (.27, .08), (.31, .05), (.31, -.06)], 28, 'nogal', Matrix.Translation((0, 0, 6.15))), W); pesar(torno('valvula_h', [(.30, .065), (.335, .06), (.335, .02), (.30, .02)], 28, 'hierro_g', Matrix.Translation((0, 0, 6.15))), W); pesar(tubo('cuello', [V((.185 * cos(a), .185 * sen(a), 2.66)) for a in [2 * pi * i / 24 for i in range(24)]], .022, 'cuerda', True, 6), W)

# --- barquilla: rectángulo redondeado que se abre hacia arriba
AX, AY, H = .60, .56, 1.04
def B(u, z, m=0.):
    a = 2 * pi * u; s, c = sen(a), cos(a); f = lambda x: math.copysign(abs(x) ** .55, x); k = mezcla(.86, 1, z / H) + .02 * sen(pi * z / H); p = V((f(c) * AX * k, f(s) * AY * k, z)); n = V((c / AX, s / AY, 0)).normalized(); return p + n * m
LP = [0.]  # recorrido del borde, en metros, para que el mimbre y las colgaduras no se estiren en las esquinas
for i in range(400): LP.append(LP[-1] + (B((i + 1) / 400, H) - B(i / 400, H)).length)
def en(l):
    l %= LP[-1]; i = next(i for i in range(400) if LP[i + 1] >= l); return (i + (l - LP[i]) / (LP[i + 1] - LP[i])) / 400
NC = 72; o = rejilla('cesta', lambda u, v: B(en(u * LP[-1]), H * v), NC, 14, 'mimbre', True); grosor(o, -.045); ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER')
for c in o.data.polygons:
    P = []
    for i in c.loop_indices: p = o.data.vertices[o.data.loops[i].vertex_index].co; a = math.atan2(math.copysign(abs(p.y / AY) ** (1 / .55), p.y), math.copysign(abs(p.x / AX) ** (1 / .55), p.x)) / (2 * pi) % 1; P.append((i, LP[round(a * 400)] / LP[-1], p.z))
    alto = max(q[1] for q in P)
    for i, l, z in P: ca.data[i].color = ((l + 1 if alto - l > .5 else l) * 10, z / H * 3, 0, 1)
pesar(o, W); pesar(torno('suelo', [(0, .05), (.52, .05), (.54, .0), (.50, -.05), (0, -.05)], 32, 'nogal', Matrix.Identity(4)), W)
for z, r, m in ((H + .01, .050, 'cuero_g'), (.03, .040, 'cuero_g')): pesar(tubo('borde', [B(en(LP[-1] * i / NC), z, -.02) for i in range(NC)], r, m, True, 9), W)
for i in range(30): u = en(LP[-1] * i / 30); p = B(u, H + .01, -.02); q = B(en(LP[-1] * i / 30 + .02), H + .01, -.02); pesar(tubo('cosido', [p, q], .0565, 'cuerda', False, 9), W)
E8 = [en(LP[-1] * (i + .5) / 8) for i in range(8)]
for u in E8: p = B(u, H, .01); a = math.atan2(p.y, p.x) / (2 * pi); pesar(tubo('tirante', [B(u, H - .22, .035), B(u, H + .02, .045), aro(a)], .021, 'cuerda', False, 6), W); pesar(tubo('lazada', [B(u, H - .24, .035), B(u, H - .14, .040)], .036, 'cuerda', False, 7), W)
# colgaduras en abanico: azul arriba, blanco y rojo
NS = 8; paso_c = LP[-1] / NS
for k in range(NS):
    def f(u, v, l0=k * paso_c): a = pi * u; x, y = cos(a) * v * paso_c * .50, sen(a) * v * .46; return B(en(l0 + x), H - .02 - y - .02 * v, .050 + .020 * v * sen(a * 11) * (.4 + .6 * sen(a)) + .012 * v)
    o = rejilla('colgadura', f, 44, 9, 'pano_a'); mt = [0, 0, 0, 0, 1, 1, 1, 2, 2]; grosor(o, .010); capas(o, ['pano_a', 'pano_b', 'pano_r'], lambda i: 0); C0 = [f(0, 0), f(1, 0)]
    for q in o.data.polygons: p = q.center; m_ = min(range(9), key=lambda j: min((f(u / 22, (j + .5) / 9) - p).length for u in range(23))); q.material_index = mt[m_]
    p = B(en(k * paso_c), H - .03, .070); disco(p, B(en(k * paso_c), H - .03, .2) - p, .060, W)
# lastre, ancla y bandera
for k in range(NS):
    if k in (2, 6): continue
    u = en((k + .5) * paso_c); p = B(u, .47, .115); pesar(torno('saco', [(0, -.20), (.060, -.195), (.092, -.14), (.098, -.05), (.080, .06), (.040, .115), (.032, .13), (.060, .165), (0, .15)], 14, 'lona_g', Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 6), 4, 'Z')), W); pesar(tubo('ata', [p + V((0, 0, .11)), p + V((0, 0, .14))], .043, 'cuerda', False, 8), W); pesar(tubo('cuelga', [p + V((0, 0, .13)), B(u, H - .02, .07)], .013, 'cuerda', False, 5), W)
for s in (1, -1):
    p = B(en(LP[-1] * (.125 if s > 0 else .375)), .52, .13); pesar(tubo('ancla', [p + V((0, 0, .46)), p + V((0, 0, -.22))], .022, 'hierro_g', False, 8), W)
    for i in range(4): a = pi / 4 + i * pi / 2; g = V((cos(a), sen(a), 0)); pesar(tubo('garfio', [p + V((0, 0, -.20)), p + g * .09 + V((0, 0, -.25)), p + g * .17 + V((0, 0, -.17)), p + g * .185 + V((0, 0, -.05))], .02, 'hierro_g', False, 7, [.021, .021, .018, .004]), W)
A0, A1 = V((.0, .54, .80)), V((0, 1.30, 2.30)); pesar(tubo('asta', [A0, A1], .024, 'nogal', False, 9), W); pesar(torno('punta', [(0, .13), (.030, .06), (.036, .02), (.020, -.02), (0, -.03)], 12, 'oro_c', mira(A1, A1 - A0)), W); da = (A1 - A0).normalized()
def tela(u, v): p = A1 - da * (.06 + .72 * v); return p + V((.10 * u * sen(u * 7 + v * 1.2), 1.12 * u, -.16 * u * u + .035 * sen(u * 9)))
o = rejilla('bandera', tela, 30, 13, 'pano_r'); capas(o, ['pano_r', 'pano_b', 'pano_a'], lambda i: 2 if i // 13 < 12 and i % 13 < 7 else (i % 13) % 2); grosor(o, .008); pesar(o, W)
for i in range(4):
    for j in range(3): u, v = .05 + .10 * i, .09 + .18 * j; n = (tela(u + .01, v) - tela(u, v)).cross(tela(u, v + .01) - tela(u, v)).normalized(); [tapon(tela(u, v) + n * k * .004, n * k, .034, .012, 'pano_b', W, 5, .002) for k in (1, -1)]
# fusiles apoyados en el borde de proa
for x in (-.36, -.22, .22, .36):
    a, b = V((x, -.10, 1.20)), V((x * 1.10, -1.30, 1.17)); q = lambda t, z=0.: a.lerp(b, t) + V((0, 0, z)); pesar(tubo('canon', [q(.22), q(1.0)], .019, 'hierro_g', False, 10), W); pesar(tubo('madera', [q(-.12, -.10), q(.04, -.055), q(.16, -.022), q(.30, -.022), q(.86, -.020)], .03, 'nogal', False, 9, [.046, .040, .032, .028, .022]), W)
    for t in (.42, .62, .82): pesar(tubo('abrazadera', [q(t, -.010), q(t + .018, -.010)], .035, 'oro_c', False, 10), W)
    caja('llave', Matrix.Translation(q(.20, .012) + V((.024, 0, 0))), (.016, .13, .036), 'hierro_g', W, .005); pesar(tubo('martillo', [q(.17, .02) + V((.026, 0, 0)), q(.15, .065) + V((.026, 0, 0))], .010, 'hierro_g', False, 6), W)

for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
