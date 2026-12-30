# El planeador de Abbás Ibn Firnás: barquilla de tablas con proa de grifo de bronce, como el de Pisa, alas de seda con costillas de madera y plumas de águila, y un mástil con su yamur. No lleva cola: es lo que Ibn Firnás olvidó.
# Lo mueve aeronave.ts. Avanza hacia -y, en metros. Quien lo pilota va sentado con los pies en «puesto» y los dardos salen de «boca».
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(17)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
def seda(n, osc, cla): material(n, 'cuero', osc, cla, rug=(.42, .62), hueco=[x * .6 for x in osc])
seda('seda_b', (.52, .43, .28), (.84, .76, .58)); seda('seda_v', (.010, .090, .045), (.030, .24, .115)); seda('seda_r', (.20, .014, .012), (.44, .036, .028))
material('cedro', 'madera', (.095, .038, .014), (.29, .135, .050)); material('cana', 'madera', (.19, .100, .034), (.46, .29, .115)); material('oro_c', 'metal', (.42, .23, .05), (.82, .54, .16)); material('bronce_g', 'metal', (.11, .095, .045), (.44, .30, .115), rug=(.30, .46))
material('cuerda', 'tela', (.17, .11, .055), (.42, .30, .165)); material('cuero_p', 'cuero', (.075, .026, .012), (.22, .085, .036)); material('ojo_g', 'laca', (.10, .008, .006), (.30, .020, .012))
for n, a, b in (('pl_parda', (.055, .028, .014), (.20, .105, .048)), ('pl_clara', (.40, .31, .19), (.74, .64, .46))): material(n, 'pelo', a, b, rugosidad=.55, hueco=[x * .7 for x in a])
W = lambda p: {'planeador': 1}
def curva(ps, t):
    ps = [V(p) for p in ps]; x = max(0, min(.99999, t)) * (len(ps) - 1); i = int(x); a, b, c, d = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]; q = x - i
    return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
linea = lambda ps, n=20: [curva(ps, i / n) for i in range(n + 1)]
def cuerda(a, b, cae=.03, r=.011): a, b = V(a), V(b); pesar(tubo('cuerda', [a.lerp(b, i / 8) - V((0, 0, cae * sen(pi * i / 8))) for i in range(9)], r, 'cuerda', False, 5), W)
def pluma(b, d, n, L, an, mat, punta, corte=.68, cae=.07):
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); la = d.cross(n)
    def f(u, v): t = 2 * u - 1; w = min(1, .45 + 2.6 * v) * (1 if v < .72 else max(0, 1 - ((v - .72) / .28) ** 2) ** .5); return b + d * L * v + la * t * an * max(w, .04) + n * (.18 * an * (1 - abs(t)) - cae * L * v * v)
    o = rejilla('pluma', f, 4, 8, mat); o.data.materials.append(MATS[punta])
    for c in o.data.polygons: c.material_index = int((c.center - b).dot(d) > corte * L)
    if sum(c.normal.dot(n) for c in o.data.polygons) < 0: o.data.flip_normals()
    pesar(o, W)

# --- barquilla: tablas solapadas sobre cuadernas, más alta a proa. v va de proa, 0, a popa, 1
Y0, Y1 = -1.25, 1.10
borda = lambda v: .50 + .34 * (1 - v) ** 3 + .16 * v ** 4; quilla = lambda v: -.10 + .42 * paso(.22, 0, v) + .20 * paso(.80, 1, v); manga = lambda v: .43 * max(.02, sen(pi * v) ** .55)
def casco(s, h, v, mas=0): a = h * pi / 2; w = manga(v) + mas; return V((s * w * sen(a) ** .8 if h else 0, mezcla(Y0, Y1, v), mezcla(quilla(v) - mas, borda(v), 1 - cos(a) ** .85)))
for s in (1, -1):
    for i in range(6):
        h0, h1 = i / 6, (i + 1.12) / 6; o = rejilla('tabla', lambda u, v: casco(s, min(1, mezcla(h0, h1, u)), v, .016 * (1 - u) + .004), 3, 30, 'cedro'); grosor(o, -.022 * s); pesar(o, W)
    B = [casco(s, 1, i / 30, .012) + V((0, 0, .008)) for i in range(31)]; pesar(tubo('borda', B, .030, 'cana', False, 8), W); pesar(tubo('filete', [casco(s, .80, i / 30, .030) for i in range(31)], .011, 'oro_c', False, 6), W)
    for v in (.16, .34, .52, .70, .86): pesar(tubo('cuaderna', [casco(s, i / 10, v, -.035) for i in range(11)], .020, 'cana', False, 6), W)
    for i in range(9): v = mezcla(.12, .90, i / 8); p = casco(s, .905, v, .020); disco(p, V((s, 0, 0)), .034, W)
for v in (0, 1): pesar(tubo('roda', [casco(1, i / 12, v, .012) for i in range(13)], .034, 'cana', False, 8), W)
o = rejilla('suelo', lambda u, v: V(((2 * u - 1) * .27 * sen(pi * mezcla(.12, .88, v)) ** .4, mezcla(-.86, .80, v), .005)), 6, 12, 'cana'); grosor(o, .02); pesar(o, W)
# asiento de cuero con respaldo
o = rejilla('asiento', lambda u, v: V(((2 * u - 1) * .27, mezcla(-.10, .34, v), .36 + .03 * sen(pi * u) * sen(pi * v))), 10, 8, 'cuero_p'); grosor(o, .05); pesar(o, W)
o = rejilla('respaldo', lambda u, v: V(((2 * u - 1) * .27 * (1 - .25 * v * v), .36 + .10 * v + .05 * (2 * u - 1) ** 2 * -1, .34 + .46 * v * (1 - .18 * (2 * u - 1) ** 2))), 10, 10, 'cuero_p'); grosor(o, .045); pesar(o, W)
for s in (1, -1):
    for v in (.3, .7): p = V((s * .17, .345, .34 + .46 * v)); disco(p, V((0, -1, 0)), .022, W)

# --- proa: el grifo de bronce, con cresta, orejas y plumas grabadas
CU = [(0, -1.05, .42), (0, -1.26, .72), (0, -1.36, 1.00), (0, -1.40, 1.22)]; RA = [.165, .150, .125, .118]
def cuello(u, v, mas=0):
    p = curva(CU, v); t = (curva(CU, min(1, v + .02)) - curva(CU, max(0, v - .02))).normalized(); f = V((1, 0, 0)); g = t.cross(f); r = mezcla(RA[0], RA[-1], v ** .8) + mas; a = 2 * pi * u; return p + f * r * .82 * cos(a) + g * r * 1.1 * sen(a)
pesar(rejilla('cuello', cuello, 28, 16, 'bronce_g', True), W)
for f in range(8):  # escamas del cuello
    for i in range(12):
        u, v = (i + .5 * (f % 2)) / 12, mezcla(.90, .06, f / 7); b = cuello(u, v, .004); n = (cuello(u, v, .05) - b).normalized(); d = (cuello(u, max(0, v - .06)) - cuello(u, v)).normalized(); pluma(b, d + n * .16, n, .105, .040, 'bronce_g', 'bronce_g')
for v in (.0, .97): pesar(tubo('aro', [cuello(i / 28, v, .012) for i in range(28)], .020, 'oro_c', True, 7), W)
def cabeza(u, v):  # del cogote, v=0, a la punta del pico, v=1
    a = 2 * pi * u; c = curva([(0, -1.28, 1.27), (0, -1.38, 1.33), (0, -1.52, 1.33), (0, -1.66, 1.28), (0, -1.76, 1.16)], v); r = curva([(.03, .03, 0), (.128, .135, 0), (.110, .115, 0), (.058, .078, 0), (.004, .006, 0)], v); return c + V((r.x * cos(a), 0, r.y * sen(a)))
pesar(rejilla('cabeza', cabeza, 26, 22, 'bronce_g', True), W); pesar(tubo('comisura', [V((mezcla(.105, .030, i / 6), mezcla(-1.52, -1.71, i / 6), mezcla(1.285, 1.185, i / 6))) for i in range(7)], .008, 'oro_c', False, 5), W)
pesar(tubo('comisura', [V((-mezcla(.105, .030, i / 6), mezcla(-1.52, -1.71, i / 6), mezcla(1.285, 1.185, i / 6))) for i in range(7)], .008, 'oro_c', False, 5), W)
pesar(tubo('mandibula', [V((0, -1.46, 1.225)), V((0, -1.58, 1.20)), V((0, -1.68, 1.165))], .04, 'bronce_g', False, 10, [.070, .048, .010]), W)
for i in range(9): t = i / 8; a = V((0, mezcla(-1.44, -1.20, t), 1.455 - .16 * t * t)); pesar(torno('cresta', [(.026, -.05), (.024, .01), (.012, .05), (0, .065)], 8, 'oro_c', mira(a, V((0, .25 + t * .8, 1 - .5 * t)))), W)
for s in (1, -1):
    disco(V((s * .108, -1.495, 1.365)), V((s, -.25, .1)), .034, W); pesar(torno('ojo', [(0, .020), (.013, .014), (.018, 0)], 10, 'ojo_g', mira(V((s * .112, -1.496, 1.366)), V((s, -.25, .1)))), W)
    o = rejilla('oreja', lambda u, v: V((s * (.075 + .055 * v), -1.36 + .03 * v + (2 * u - 1) * .045 * (1 - v) ** .7, 1.42 + .20 * v)) + V((s * .020 * (1 - abs(2 * u - 1)), 0, 0)), 6, 8, 'bronce_g'); grosor(o, .012); pesar(o, W)

# --- alas: larguero, seis costillas en abanico, seda tensada con ondas entre costilla y costilla, y plumas en el borde de salida
LAR = [(.30, -.62, .50), (.85, -.84, .84), (1.48, -.76, 1.00), (2.10, -.40, .94), (2.55, .14, .72)]; NC = 6
def ala(u, v, mas=0):
    """u corre por el larguero, de la raíz a la punta; v, del larguero al borde de salida."""
    a = curva(LAR, u); c = mezcla(1.42, .42, u ** 1.15); an = mezcla(0, .62, u ** 1.4); k = (u * (NC - 1)) % 1; onda = sen(pi * k)
    c *= 1 - .13 * onda * paso(.4, 1, v); p = a + V((sen(an), cos(an), 0)) * c * v; return p + V((0, 0, .15 * c * sen(pi * v ** .7) - .13 * v * c - .035 * onda * sen(pi * v) + mas))
for s in (1, -1):
    E = lambda p, s=s: V((p.x * s, p.y, p.z)); A = lambda u, v, m=0: E(ala(u, v, m))
    o = rejilla('seda', lambda u, v: A(u, v), 60, 16, 'seda_b'); o.data.materials.append(MATS['seda_v']); o.data.materials.append(MATS['seda_r'])
    for c in o.data.polygons: v = (c.index % 16) / 16; c.material_index = 1 if v < .30 else 2 if .80 <= v < .87 else 0
    if sum(c.normal.z for c in o.data.polygons) < 0: o.data.flip_normals()
    grosor(o, -.010); pesar(o, W)
    pesar(tubo('larguero', [A(i / 40, 0) for i in range(41)], .04, 'cana', False, 9, [mezcla(.046, .018, i / 40) for i in range(41)]), W)
    for v in (.31, .80, .87): pesar(tubo('galon', [A(i / 60, v, .006) for i in range(61)], .010, 'oro_c', False, 5), W)
    for k in range(NC):
        u = k / (NC - 1); pesar(tubo('costilla', [A(u, i / 14, .012) for i in range(15)], .02, 'cana', False, 7, [mezcla(.026, .013, i / 14) for i in range(15)]), W)
        p = A(u, .0); pesar(tubo('atadura', [p + V((.0, .034 * cos(a), .034 * sen(a))) + V((s * .05 * (i / 24 - .5), 0, 0)) for i in range(25) for a in [i * pi / 3]], .010, 'cuerda', False, 5), W)
        if k < NC - 1:  # estrella de ocho puntas en cada paño, dos cuadrados cruzados
            c0 = u + .5 / (NC - 1); R = mezcla(.155, .085, u)
            C = A(c0, .155, .012); X = (A(c0 + .01, .155) - A(c0 - .01, .155)).normalized(); Y = (A(c0, .17) - A(c0, .14)).normalized(); N = X.cross(Y); N = N if N.z > 0 else -N
            for i in range(8): L = [C + (X * cos(pi / 4 * k) + Y * sen(pi / 4 * k)) * R for k in (i, i + 2)]; pesar(tubo('lazo', L, .011, 'oro_c', False, 5), W)
            disco(C, N, R * .30, W)
    for i in range(26):  # plumas: una fila larga bajo la seda y otra corta por encima
        u = mezcla(.015, .985, i / 25); b = A(u, .93, -.014); d = (A(u, 1) - A(u, .86)).normalized(); pluma(b, d + V((0, 0, .06)), V((0, 0, 1)), mezcla(.62, .46, u) * random.uniform(.94, 1.06), .072, 'pl_parda', 'pl_clara' if i % 2 else 'pl_parda', .30)
    for i in range(34): u = mezcla(.01, .99, i / 33); b = A(u, .885, .008); d = (A(u, 1) - A(u, .86)).normalized(); pluma(b, d + V((0, 0, .05)), V((0, 0, 1)), .25, .052, 'pl_clara', 'pl_parda', .62)
    for i in range(5): t = i / 4; b = A(1, mezcla(0, .8, t)); an = mezcla(-.15, .85, t); pluma(b, E(V((cos(an), sen(an), -.12))), V((0, 0, 1)), mezcla(.74, .56, t), .080, 'pl_parda', 'pl_clara', .60)
    # tirantes: del mástil a las costillas por arriba y de la borda por abajo
    for k in (2, 4): cuerda((0, -.70, 1.90), A(k / (NC - 1), .02, .03)); cuerda(casco(s, .55, .34, .03), A(k / (NC - 1), .03, -.03), .02)
    for v in (.27, .82): pesar(tubo('herraje', [casco(s, 1, v), E(curva(LAR, 0)) if v < .5 else A(0, .93), A(.03, .02 if v < .5 else .92)], .026, 'bronce_g', False, 7), W)

# --- mástil con yamur, las tres bolas doradas de los alminares, y timón de mano
pesar(tubo('mastil', [V((0, -.70, z)) for z in (0, .6, 1.2, 1.92)], .03, 'cana', False, 9, [.034, .032, .028, .022]), W)
for z, r in ((1.98, .070), (2.10, .052), (2.195, .036)): pesar(torno('yamur', [(r * sen(pi * i / 10), -r * cos(pi * i / 10)) for i in range(11)], 16, 'oro_c', Matrix.Translation((0, -.70, z))), W)
pesar(tubo('aguja', [V((0, -.70, 1.88)), V((0, -.70, 2.33))], .010, 'oro_c', False, 6), W)
def gallardete(u, v, m=0): return V((.05 * sen(u * 7) * u, -.68 + .85 * u, 1.80 - .05 * u + (v - .5) * -.22 * (1 - u * .75) + .03 * sen(u * 6 + 1) * u))
o = rejilla('gallardete', gallardete, 22, 6, 'seda_v'); grosor(o, .007); pesar(o, W); pesar(tubo('gallardete_o', [gallardete(i / 22, 0) for i in range(23)] + [gallardete(1 - i / 22, 1) for i in range(23)], .008, 'oro_c', True, 5), W)
pesar(tubo('palanca', [V((.16, -.42, .02)), V((.16, -.43, .40)), V((.16, -.40, .80))], .017, 'cana', False, 7), W); pesar(torno('pomo', [(0, .045), (.026, .035), (.034, .010), (.020, -.02)], 12, 'oro_c', Matrix.Translation((.16, -.398, .82))), W)

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, p in (('planeador', V()), ('puesto', V((0, .02, .025))), ('boca', V((0, -1.80, 1.20)))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = p, p + V((0, 0, .3)); h.parent = rig.data.edit_bones['planeador'] if n != 'planeador' else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
