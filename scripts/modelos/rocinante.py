# Rocinante, según las vistas de Diego: un rocín viejo y flaco, con las costillas y las ancas marcadas, la crin revuelta, silla de cuero, manta raída, cabezada y riendas.
# No es de ningún personaje: poderes.ts lo saca durante «Contra los gigantes», con carro.ts. El origen está a ras de suelo, bajo la silla, y mira hacia -y. Los huesos se llaman como los de los caballos de carro.py, con la letra r, para que galope.py los mueva igual.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(9)
from escultura import *
from mathutils.bvhtree import BVHTree
def tramo(l, t): t = max(0, min(.99999, t)) * (len(l) - 1); i = int(t); return l[i].lerp(l[i + 1], t - i)
sen, cos, pi = math.sin, math.cos, math.pi; OSC = (.060, .046, .042)
material('capa_r', 'pelo', (.40, .31, .235), (.66, .55, .445), rugosidad=.66, baja=(.10, .42, (.33, .255, .195)), manchas=[((0, -1.36, 1.46), .06, .20, OSC), *[((s * .034, -1.375, 1.475), .010, .020, (.010, .007, .006)) for s in (1, -1)]])
material('melena_r', 'pelo', (.33, .215, .115), (.66, .49, .31), rugosidad=.7); material('casco_c', 'laca', (.050, .038, .030), (.125, .098, .078)); material('ojo_c', 'laca', (.004, .003, .003), (.018, .011, .008))
material('silla', 'cuero', (.046, .018, .010), (.160, .064, .034)); material('silla_o', 'cuero', (.030, .012, .008), (.100, .042, .024)); material('manta', 'tela', (.150, .036, .018), (.40, .125, .066)); material('manta_c', 'tela', (.30, .15, .075), (.60, .36, .20)); material('laton_r', 'metal', (.30, .18, .055), (.66, .45, .17))

# --- el caballo, mirando a -y. Se esculpe una mitad y la otra es su espejo
OJO = (.084, -1.115, 1.775); PD, PT = .115, .165
def caballo(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda c, r: bola(Q, c, r); T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb); fino = np.stack((Q[..., 0] / .58, Q[..., 1], Q[..., 2]), -1); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    d = une(B((0, .06, 1.215), (.272, .52, .262)), B((0, -.26, 1.23), (.220, .30, .280)), .10)  # costillar y pecho
    d = une(d, B((0, .55, 1.315), (.212, .330, .215)), .12); d = une(d, T((0, -.24, 1.475), (0, .06, 1.405), .070, .062), .09); d = une(d, T((0, .06, 1.405), (0, .56, 1.500), .062, .072), .08)  # ancas y lomo hundido
    d = une(d, B((.070, -.475, 1.13), (.098, .105, .175)), .10)  # pechos
    d = une(d, huso(fino, (0, -.36, 1.33), (0, -.88, 1.76), .212, .118) * .75, .11); d = une(d, huso(fino, (0, -.44, 1.24), (0, -.90, 1.69), .132, .092) * .75, .10); d = une(d, huso(fino, (0, -.22, 1.50), (0, -.90, 1.865), .050, .050) * .75, .06)  # cuello y crinera
    # flaco: la punta del anca, el ijar hundido, el espinazo y las costillas
    d = une(d, B((.158, .470, 1.470), (.056, .080, .046)), .035); d = une(d, T((.150, .49, 1.44), (.120, .80, 1.36), .035, .040), .05); d = resta(d, B((.300, .385, 1.270), (.125, .085, .150)), .07); d = resta(d, B((.290, .640, 1.36), (.11, .110, .060)), .08)
    cos_ = np.clip((y + .20) / .08, 0, 1) * np.clip((.40 - y) / .08, 0, 1) * np.clip((z - 1.02) / .10, 0, 1) * np.clip((1.40 - z) / .10, 0, 1) * np.clip((x - .08) / .08, 0, 1); d = d - .0125 * np.sin((y - .22 * (z - 1.2)) * 2 * pi / .080) * cos_
    d = d - .004 * np.sin(y * 2 * pi / .055) * np.exp(-(x / .022) ** 2) * np.clip((z - 1.36) / .05, 0, 1) * np.clip((y + .16) / .06, 0, 1) * np.clip((.70 - y) / .06, 0, 1)
    # espaldillas, brazos y manos
    d = une(d, T((.125, -.215, 1.40), (.148, -.470, 1.14), .070, .076), .05); d = une(d, T((.150, -.45, 1.11), (.140, -.32, .955), .080, .070), .05)
    m = une(T((.134, -.325, .97), (PD, -.310, .61), .070, .044), B((PD, -.312, .565), (.047, .052, .062)), .025); m = une(m, B((.142, -.355, .90), (.044, .050, .105)), .022)
    m = une(m, T((PD, -.310, .52), (PD, -.300, .20), .033, .030), .025); m = une(m, T((PD, -.274, .50), (PD, -.272, .20), .014, .016), .010); m = une(m, B((PD, -.293, .190), (.040, .047, .045)), .02); m = une(m, T((PD, -.300, .165), (PD, -.352, .090), .032, .041), .02); d = une(d, m, .045)
    # muslos y patas
    d = une(d, T((.130, .58, 1.22), (.158, .545, 1.00), .135, .082), .06); d = une(d, T((.105, .735, 1.30), (.140, .665, .99), .095, .055), .07)
    m = une(T((.156, .555, 1.01), (PT, .820, .69), .092, .044), B((PT, .842, .635), (.040, .057, .066)), .03); m = une(m, T((.150, .68, .92), (PT, .892, .70), .038, .017), .03); m = une(m, B((PT, .885, .685), (.022, .024, .034)), .015)
    m = une(m, T((PT, .842, .59), (PT, .822, .20), .035, .031), .025); m = une(m, T((PT, .876, .57), (PT, .850, .20), .015, .016), .010); m = une(m, B((PT, .826, .188), (.040, .048, .045)), .02); m = une(m, T((PT, .820, .165), (PT, .768, .090), .032, .041), .02); d = une(d, m, .055)
    # cabeza larga y huesuda
    c = une(B((0, -1.030, 1.815), (.086, .120, .108)), T((0, -1.08, 1.790), (0, -1.315, 1.505), .082, .056), .05); c = une(c, T((0, -1.05, 1.690), (0, -1.265, 1.455), .060, .036), .05); c = une(c, B((.042, -1.010, 1.700), (.046, .105, .108)), .045)
    c = une(c, B((0, -1.330, 1.472), (.058, .062, .056)), .035); c = une(c, B((0, -1.270, 1.420), (.040, .048, .030)), .03); c = une(c, B((.031, -1.368, 1.490), (.023, .022, .030)), .012)
    c = une(c, T((.056, -1.075, 1.830), (.082, -1.145, 1.800), .022, .015), .02); c = une(c, T((.060, -1.15, 1.715), (.044, -1.26, 1.585), .012, .008), .018); c = resta(c, B((.080, -1.190, 1.735), (.018, .050, .030)), .025)
    c = resta(c, B(OJO, (.020, .024, .019)), .010); c = resta(c, B((.038, -1.392, 1.492), (.010, .013, .016)), .006)
    boca = np.abs((z - 1.440) - .42 * (y + 1.36)); c = c + .006 * np.exp(-(boca / .007) ** 2) * np.clip((-1.235 - y) / .03, 0, 1); d = une(d, c, .045)
    a, b = np.array((.050, -.985, 1.890)), np.array((.070, -1.045, 2.060)); e = (b - a) / np.linalg.norm(b - a); t = np.clip((Q - a) @ e / np.linalg.norm(b - a), 0, 1); f = Q - a - t[..., None] * (b - a); w = .034 * np.sin(pi * (.22 + .78 * t)) ** .8 + .003
    o = (np.sqrt((f[..., 0] / w) ** 2 + (f[..., 1] / (w * .75)) ** 2 + (f[..., 2] / w) ** 2) - 1) * w * .75; o = resta(o, B((.064, -1.052, 1.965), (.016, .030, .064)), .006); d = une(d, o, .012)
    for a, b, r in (((.25, -.17, 1.38), (.20, -.31, 1.00), .030), ((.25, .34, 1.40), (.24, .40, 1.08), .018), ((.155, -.40, 1.40), (.095, -.84, 1.70), .024), ((.21, .665, 1.16), (.20, .735, .90), .020)): d = resta(d, T(a, b, r * .8, r * .4), .06)
    casco = np.maximum(T((PD, -.352, .095), (PD, -.392, -.02), .046, .066), -z); casco2 = np.maximum(T((PT, .768, .095), (PT, .728, -.02), .046, .066), -z); return une(d, une(casco, casco2, .001), .006)

# --- huesos
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig)
HU = dict(cuerpo=((0, 0, 1.25), None), pecho=((0, -.10, 1.24), 'cuerpo'), grupa=((0, .28, 1.30), 'cuerpo'), cuello=((0, -.36, 1.36), 'pecho'), nuca=((0, -.64, 1.60), 'cuello'), cabeza=((0, -.96, 1.83), 'nuca'),
    **{f'crin{i}_{l}': ((s * .02, *p), pa) for i, p, pa in ((1, (-.46, 1.64), 'cuello'), (2, (-.80, 1.84), 'nuca')) for l, s in (('l', 1), ('r', -1))}, cola1=((0, .86, 1.44), 'grupa'), cola2=((0, .97, 1.18), 'cola1'), cola3=((0, 1.00, .86), 'cola2'), estribo_l=((.27, .03, 1.30), 'cuerpo'), estribo_r=((-.27, .03, 1.30), 'cuerpo'))
for l, s in (('l', 1), ('r', -1)):
    HU |= {f'brazo_{l}': ((s * .14, -.42, 1.16), 'pecho'), f'mano_{l}': ((s * .138, -.325, .955), f'brazo_{l}'), f'canam_{l}': ((s * PD, -.312, .565), f'mano_{l}'), f'cascom_{l}': ((s * PD, -.295, .185), f'canam_{l}'),
           f'muslo_{l}': ((s * .13, .57, 1.28), 'grupa'), f'pata_{l}': ((s * .155, .545, 1.00), f'muslo_{l}'), f'canap_{l}': ((s * PT, .845, .635), f'pata_{l}'), f'cascop_{l}': ((s * PT, .828, .185), f'canap_{l}')}
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
j = rig.data.edit_bones.new('r_jinete'); j.head = (0, 0, 0); j.tail = (0, 0, .12)  # el jinete va pegado a este: el suelo visto desde el lomo
for k, (p, pa) in HU.items(): b = rig.data.edit_bones.new('r_' + k); b.head = p; b.tail = V(p) + V((0, -.12, 0)); b.parent = rig.data.edit_bones['r_' + pa] if pa else None
j.parent = rig.data.edit_bones['r_cuerpo']
bpy.ops.object.mode_set(mode='OBJECT')
TRAMOS = [('pecho', (0, -.38, 1.22), (0, -.12, 1.24), .27), ('cuerpo', (0, -.06, 1.22), (0, .22, 1.24), .27), ('grupa', (0, .32, 1.30), (0, .68, 1.30), .23), ('cuello', (0, -.42, 1.37), (0, -.62, 1.55), .15), ('nuca', (0, -.68, 1.62), (0, -.90, 1.80), .10), ('cabeza', (0, -1.00, 1.83), (0, -1.33, 1.47), .075)]
for l, s in (('l', 1), ('r', -1)): TRAMOS += [(f'{k}_{l}', (s * a[0], *a[1:]), (s * b[0], *b[1:]), r) for k, a, b, r in (('brazo', (.15, -.44, 1.09), (.14, -.33, .985), .075), ('mano', (.136, -.325, .92), (PD, -.31, .61), .046), ('canam', (PD, -.31, .53), (PD, -.30, .22), .028), ('cascom', (PD, -.302, .16), (PD, -.38, .02), .040), ('muslo', (.14, .57, 1.18), (.157, .55, 1.03), .12), ('pata', (.156, .58, .96), (PT, .82, .70), .055), ('canap', (PT, .842, .60), (PT, .825, .22), .030), ('cascop', (PT, .815, .16), (PT, .74, .02), .040))]
A_, B_, R_ = np.array([t[1] for t in TRAMOS]), np.array([t[2] for t in TRAMOS]), np.array([t[3] for t in TRAMOS])
def w(p):  # cada punto sigue a los tramos que le quedan más cerca
    p = np.array(p); d = B_ - A_; t = np.clip(((p - A_) * d).sum(1) / (d * d).sum(1), 0, 1); e = np.linalg.norm(p - A_ - t[:, None] * d, axis=1) - R_; k = np.exp(-(e - e.min()) / .024); k[k < k.max() * .04] = 0; i = np.argsort(-k)[:4]; return {f'r_{TRAMOS[j][0]}': float(k[j]) for j in i}
hu = lambda *k: lambda p: {'r_' + x: 1 for x in k}; cab, cue = hu('cabeza'), hu('cuerpo')

o = esculpir('caballo', caballo, (-.34, -1.44, -.02), (.34, .98, 2.10), .0115, 'capa_r'); o.data.materials.append(MATS['casco_c'])
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, .088), plane_no=(0, 0, 1)); bm.to_mesh(o.data); bm.free()  # el corte limpio de la corona del casco
for c in o.data.polygons: c.material_index = int(c.center.z < .088)
pesar(o, w); arbol = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
fuera = lambda o, d, sep, lejos=.9: (lambda k: (k if k else o) + d.normalized() * sep)(arbol.ray_cast(o + d.normalized() * lejos, -d.normalized())[0])  # lo más saliente en esa dirección
for l in (1, -1): pesar(torno('ojo', [(.0245 * sen(pi * i / 8), -.0245 * cos(pi * i / 8)) for i in range(9)], 14, 'ojo_c', Matrix.Translation((l * (OJO[0] - .003), OJO[1], OJO[2]))), cab)
def anillo(c, x, y, eje, ancho, sep, nu=64, nv=5):
    """Banda ceñida al caballo: gira alrededor de c en el plano de x e y, y crece a lo largo de eje. u=0 mira hacia y."""
    P = [[fuera(c + eje * (j / nv - .5) * ancho, y * cos(2 * pi * i / nu) + x * sen(2 * pi * i / nu), sep) for j in range(nv + 1)] for i in range(nu)]
    for _ in range(4): P = [[max(((P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % nu][j]) / 4, P[i][j]), key=lambda p: (p - c).length) for j in range(nv + 1)] for i in range(nu)]
    return lisa(P, lambda p: p - c - eje * (p - c).dot(eje))
EJ = V((1, 0, 0)); aro = lambda c, d, r, k, g=.0065: pesar(tubo('aro', [mira(c, d) @ V((r * cos(a), r * sen(a), 0)) for a in [2 * pi * i / 18 for i in range(18)]], g, 'laton_r', True, 6), k)

# --- manta raída con flecos, sobre el lomo: LO(v, z o ángulo) es la superficie del costado
NA, NY = 48, 20; Y0, Y1 = -.235, .345; ang = lambda i: (i / NA * 2 - 1) * 1.92
LP = [[fuera(V((0, mezcla(Y0, Y1, j / NY), 1.20)), V((sen(ang(i)), 0, cos(ang(i)))), .012) for j in range(NY + 1)] for i in range(NA + 1)]
for _ in range(5): LP = [[(LP[max(0, i - 1)][j] + LP[min(NA, i + 1)][j] + LP[i][max(0, j - 1)] + LP[i][min(NY, j + 1)] + LP[i][j] * 2) / 6 if 0 < i < NA else LP[i][j] for j in range(NY + 1)] for i in range(NA + 1)]
LP = [[p + (p - V((0, p.y, 1.20))).normalized() * .010 for p in f] for f in LP]; LO = lisa(LP, lambda p: p - V((0, p.y, 1.20)), False)
manta = lambda u, v, m=0: LO(u, v, .003 + .004 * sen(9 * v + 5 * u) * abs(2 * u - 1) ** 2 + .012 * abs(2 * u - 1) ** 5 + m) - V((0, 0, .006 * sen(23 * v) * abs(2 * u - 1) ** 8)); o = rejilla('manta', manta, 60, 24, 'manta'); grosor(o, .006); pesar(o, cue)
for v in (.055, .945): relieve('manta_r', manta, [(i / 60, v) for i in range(61)], .020, 'manta_c', cue, .009)
for v in (.13, .87): relieve('manta_r', manta, [(i / 60, v + .020 * (1 if i % 4 < 2 else -1)) for i in range(61)], .008, 'manta_c', cue, .008)
for u in (.030, .970): relieve('manta_r', manta, [(u, i / 24) for i in range(25)], .022, 'manta_c', cue, .009)
def fleco(p, d): L = random.uniform(.028, .046); pesar(tubo('fleco', [p, p + d * L * .5 + V((0, 0, -.004)), p + d * L * .9 + V((0, 0, -.012))], .0042, 'manta_c', False, 4, [.0045, .0040, .0016]), cue)
for i in range(44):
    u = mezcla(.02, .98, i / 43)
    if abs(u - .5) > .12: [fleco(manta(u, v, .002), (manta(u, v) - manta(u, .5)).normalized() * .9 + V((0, 0, -.25))) for v in (0, 1)]
for i in range(26): [fleco(manta(u, mezcla(.01, .99, i / 25), .002), V((0, 0, -1))) for u in (0, 1)]

# --- silla: asiento hondo con el borrén delantero alzado y el trasero más alto, faldones y estribos
YS0, YS1 = -.150, .285; alto_s = lambda y: interpola_([(-.150, 1.640), (-.115, 1.628), (-.05, 1.570), (.05, 1.535), (.15, 1.552), (.235, 1.632), (.285, 1.668)], y)
def interpola_(P, x):
    P = [(P[0][0] * 2 - P[1][0], P[0][1]), *P, (P[-1][0] * 2 - P[-2][0], P[-1][1])]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        if x <= c[0]: t = max(0, (x - b[0]) / (c[0] - b[0])); return (2 * b[1] + (c[1] - a[1]) * t + (2 * a[1] - 5 * b[1] + 4 * c[1] - d[1]) * t * t + (3 * b[1] - a[1] - 3 * c[1] + d[1]) * t ** 3) / 2
    return P[-1][1]
def asiento(u, v, m=0):
    t = 2 * u - 1; y = mezcla(YS0, YS1, v); an = mezcla(.105, .165, sen(pi * min(1, v * 1.15) / 2)) * (1 - .25 * paso(.85, 1, v)); q = V((t * an, y + .030 * t * t * (1 if v < .5 else -1), alto_s(y) - (.030 + .070 * paso(.35, 0, v) + .055 * paso(.65, 1, v)) * abs(t) ** 2.2)); a = math.atan2(q.x, q.z - 1.20); pi_ = LO(.5 + a / 3.84, (y - Y0) / (Y1 - Y0), .012)
    k = paso(.80, 1, abs(t)); return q.lerp(V((q.x, q.y, max(pi_.z, q.z - .03))), k) + V((0, 0, m))
o = rejilla('asiento', asiento, 28, 28, 'silla'); grosor(o, .012); pesar(o, cue)
for v, r in ((0, .017), (1, .017)): pesar(tubo('borren', [asiento(mezcla(.03, .97, i / 24), v, .004) for i in range(25)], r, 'silla_o', False, 8), cue)
for u in (.0, 1.): pesar(tubo('ribete', [asiento(u, i / 24, .004) for i in range(25)], .009, 'silla_o', False, 6), cue)
for v0, v1, u_ in ((.03, .16, .12), (.84, .97, .10)): pesar(rejilla('bajo_silla', lambda u, v: (lambda a, b: a.lerp(b, v))(asiento(u, 0 if v0 < .5 else 1, -.004), (lambda q: LO(.5 + math.atan2(q.x, q.z - 1.20) / 3.84, (q.y - Y0) / (Y1 - Y0), .012))(asiento(u, 0 if v0 < .5 else 1))), 24, 3, 'silla_o'), cue)
for s in (1, -1):
    lado = lambda y, z, m=0, s=s: (lambda a: LO(.5 + s * a / 3.84, (y - Y0) / (Y1 - Y0), m))(min(1.9, math.atan2(.27, z - 1.20)))
    for nombre, yc, an, z0, z1, m, mat in (('faldon', .045, .165, 1.455, 1.110, .012, 'silla'), ('faldoncillo', .060, .125, 1.480, 1.270, .022, 'silla')):
        def f(u, v, k=0, yc=yc, an=an, z0=z0, z1=z1, m=m): t = 2 * u - 1; r = an * (1 - .10 * v) * (max(.0, 1 - max(0, (v - .62) / .38) ** 2.4) ** .5 if v > .62 else 1); return lado(yc + t * max(r, .004), mezcla(z0, z1, v), m + k)
        o = rejilla(nombre, f, 18, 22, mat); grosor(o, .006); pesar(o, cue); pesar(tubo(nombre + '_r', [f(0, i / 22, .007) for i in range(23)] + [f(1, 1 - i / 22, .007) for i in range(23)], .0042, 'silla_o', False, 6), cue)
    w_e = lambda p, s=s: (lambda k: {'r_cuerpo': 1 - k, 'r_estribo_' + ('l' if s > 0 else 'r'): k})(paso(1.33, 1.24, p.z)); fu = lado(.03, 1.30, .032)
    ac = [lado(.03, 1.46, .030), lado(.03, 1.38, .032), fu, *[V((fu.x + s * .012, .03, z)) for z in (1.22, 1.12, 1.03)]]; pesar(rejilla('accion', lambda u, v: tramo(ac, v) + V((0, (u - .5) * .030, 0)), 2, 14, 'silla_o'), w_e); grosor(piezas[-1], .006); xe = ac[-1].x; EB = V((xe, .03, 1.03))
    pesar(tubo('estribo', [EB + V((0, y, z)) for y, z in ((0, .012), (-.018, .0), (-.032, -.03), (-.052, -.10), (-.060, -.142), (-.050, -.150), (0, -.150), (.050, -.150), (.060, -.142), (.052, -.10), (.032, -.03), (.018, .0))], .0085, 'laton_r', True, 8), w_e)
    pesar(rejilla('piso', lambda u, v: EB + V(((v - .5) * .050, (u - .5) * .105, -.146)), 6, 3, 'laton_r'), w_e); grosor(piezas[-1], .007); pesar(tubo('hebilla', [EB + V((s * .006, y * .020, .105 + z * .018)) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for _ in (0, 1)], .0036, 'laton_r', True, 6), w_e)
CI = anillo(V((0, -.055, 1.21)), EJ, V((0, 0, 1)), V((0, 1, 0)), .06, .012); relieve('cincha', CI, [(i / 64, .5) for i in range(19, 46)], .052, 'silla_o', cue, .010)
PE = anillo(V((0, -.22, 1.18)), EJ, V((0, -1, .10)).normalized(), V((0, .10, 1)).normalized(), .06, .008); relieve('petral', PE, [((i / 64) % 1, .5) for i in range(-21, 22)], .030, 'silla', w, .009)

# --- cabezada: todo va sobre una sola superficie que recorre la cara de la nuca al hocico
o_, f_ = V((0, -1.030, 1.850)), V((0, -1.318, 1.492)); L = f_ - o_; e_ = L.normalized(); fr = V((0, L.z, -L.y)).normalized(); fr = fr if fr.y < 0 else -fr; nv = 14
CA = lisa([[fuera(o_ + L * j / nv, fr * cos(2 * pi * i / 40) + EJ * sen(2 * pi * i / 40), .005, .30) for j in range(nv + 1)] for i in range(40)], lambda p: p - o_ - e_ * (p - o_).dot(e_))
relieve('muserola', CA, vuelta(.66, 40), .026, 'silla', cab, .008, True); relieve('ahogadero', CA, [(mezcla(.30, .70, i / 22), .02 + .30 * sen(pi * i / 22)) for i in range(23)], .018, 'silla', cab, .007); relieve('frontalera', CA, [(mezcla(-.28, .28, i / 26), .07) for i in range(27)], .024, 'silla', cab, .009)
nu_ = [CA(.28, .07, .006), V((.062, -.985, 1.885)), V((.040, -.945, 1.925)), V((0, -.930, 1.935)), V((-.040, -.945, 1.925)), V((-.062, -.985, 1.885)), CA(-.28, .07, .006)]; pesar(tubo('nuquera', [tramo(nu_, i / 20) for i in range(21)], .010, 'silla', False, 6), cab)
BO = {}
for s in (1, -1):
    relieve('carrillera', CA, [(.5 - s * mezcla(.20, .27, i / 14), mezcla(.05, .90, i / 14)) for i in range(15)], .020, 'silla', cab, .008); p = CA(.5 - s * .27, .90, .012); aro(p, V((1, 0, 0)), .027, cab); BO[s] = p
    for u, v in ((.5 - s * .205, .08), (.5 - s * .255, .66)): p = CA(u, v, .008); pesar(torno('boton', [(0, .006), (.008, .005), (.013, 0), (.013, -.003)], 10, 'laton_r', mira(p, CA(u, v, .03) - p)), cab)
# riendas: cuelgan del bocado, pasan a los lados del cuello y se juntan en la cruz, donde las coge la mano izquierda
CRUZ = V((.02, -.265, 1.665))
for s in (1, -1):
    R1 = [BO[s], V((s * .110, -1.13, 1.36)), V((s * .150, -.90, 1.245)), V((s * .175, -.66, 1.300)), V((s * .145, -.42, 1.470)), CRUZ + V((s * .012, 0, 0))]
    def rn(t): x = t * 5; i = min(4, int(x)); a, b, c, d = R1[max(0, i - 1)], R1[i], R1[i + 1], R1[min(5, i + 2)]; q = x - i; return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
    pesar(tubo('rienda', [rn(i / 34) for i in range(35)], .0085, 'silla', False, 6), lambda p: (lambda k, j: {'r_cabeza': k, 'r_nuca': (1 - k) * j, 'r_cuerpo': (1 - k) * (1 - j)})(paso(-.95, -1.25, p.y), paso(-.35, -.85, p.y)))
pesar(tubo('cabo', [CRUZ + V((0, .0, 0)), CRUZ + V((.02, .05, -.02)), CRUZ + V((.05, .09, -.08)), CRUZ + V((.07, .10, -.15))], .0085, 'silla', False, 6), cue)

# --- crin, flequillo y cola revueltos
azar = random.Random(11)
def mechon(o, v0, v1, largo, r, peso, k=8, rizo=.012):
    p = [o]; fa = azar.uniform(0, 6.28)
    for i in range(k): p.append(p[-1] + v0.lerp(v1, min(1, i / 4)).normalized() * largo / k + V((sen(fa + i * 1.1), cos(fa * 1.7 + i * .9), .5 * sen(fa + i * 1.4))) * rizo)
    pesar(tubo('mechon', p, r, 'melena_r', False, 5, [r * max(.08, sen(pi * (.24 + .76 * i / k)) ** .8) for i in range(k + 1)]), peso)
cr = [V(p) for p in ((0, -.985, 1.930), (0, -.86, 1.935), (0, -.70, 1.835), (0, -.54, 1.725), (0, -.40, 1.620), (0, -.27, 1.555))]
for i in range(96):
    t = i / 95 * 4.999; j = int(t); c = cr[j].lerp(cr[j + 1], t - j); s = 1 if i % 5 < 3 else -1; q = arbol.ray_cast(c + V((0, 0, .3)), V((0, 0, -1)))[0] or c; k = w(q)
    mechon(q + V((s * azar.uniform(0, .018), 0, -.010)), V((s * .5, .55, .75)), V((s * azar.uniform(.18, .42), azar.uniform(.45, 1.05), -.85)), azar.uniform(.27, .44), azar.uniform(.013, .021), lambda p, k=k, q=q, b=f'r_crin{1 + (t < 2.6)}_{"l" if s > 0 else "r"}': {**{h: x * (1 - f) for h, x in k.items()}, b: sum(k.values()) * f} if (f := paso(.03, .20, (p - q).length)) else k)
for i in range(12): mechon(V((azar.uniform(-.034, .034), -1.000, 1.915)), V((0, -.8, .6)), V((azar.uniform(-.5, .5), -.50, -1)), azar.uniform(.15, .25), .012, cab, 6, .006)
def cola(p): h = 1.46 - p.z + max(0, p.y - .95) * .4; b = paso(.16, .36, h); c = paso(.42, .70, h); return {'r_cola1': 1 - b, 'r_cola2': b * (1 - c), 'r_cola3': b * c}
for i in range(44):
    a = azar.uniform(0, 2 * pi); r = azar.uniform(.2, 1) ** .5; o = V((.030 * r * cos(a), .840 + .02 * r * sen(a), 1.452 + .026 * r * sen(a))); mechon(o, V((.10 * cos(a), .62, -.10)), V((.15 * cos(a) * r, .10 + .13 * sen(a), -1)), azar.uniform(.70, 1.12), azar.uniform(.020, .030), cola, 10, .014)

for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
