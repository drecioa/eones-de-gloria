# Mueve al león de Ishtar: duerme con la cabeza entre las manos, abre los ojos, se levanta sin mover las zarpas del sitio, ruge y se queda en guardia. Los momentos los usa poderes.ts.
from taller import OBRA
import bpy, math
from mathutils import Vector as V, Matrix
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig = bpy.data.objects['Esqueleto']; B = rig.data.bones; H = {b.name: b.head_local.copy() for b in B}; REST = {b.name: b.matrix_local.copy() for b in B}
def curva(ps, t):
    """Cúbica monótona por los puntos (tiempo, valor): no se para en los intermedios ni se pasa de largo."""
    ts, xs = zip(*ps)
    if t <= ts[0]: return xs[0]
    if t >= ts[-1]: return xs[-1]
    n = len(ts); h = [b - a for a, b in zip(ts, ts[1:])]; d = [(b - a) / w for a, b, w in zip(xs, xs[1:], h)]; i = max(k for k in range(n - 1) if ts[k] <= t)
    m = lambda k: 0 if k in (0, n - 1) or d[k - 1] * d[k] <= 0 else 3 * (h[k - 1] + h[k]) / ((2 * h[k] + h[k - 1]) / d[k - 1] + (h[k] + 2 * h[k - 1]) / d[k])
    u = (t - ts[i]) / h[i]; return xs[i] * (1 + 2 * u) * (1 - u) ** 2 + m(i) * h[i] * u * (1 - u) ** 2 + xs[i + 1] * u * u * (3 - 2 * u) - m(i + 1) * h[i] * u * u * (1 - u)
X = lambda a: Matrix.Rotation(math.radians(a), 3, 'X'); Z = lambda a: Matrix.Rotation(math.radians(a), 3, 'Z')  # X positivo baja el morro
DUR = 3.9
# el pecho se levanta antes que la grupa, y el peso pasa de las patas a las manos
P = dict(
    y=((0, .38), (.95, .38), (1.35, .22), (1.75, .02), (1.95, .05), (2.15, -.05), (2.9, -.04), (3.4, 0)), z=((0, -.545), (.95, -.54), (1.35, -.30), (1.75, -.02), (1.95, -.035), (2.15, -.05), (2.9, -.045), (3.4, 0)),
    lomo=((0, -7), (.95, -7), (1.30, -15), (1.55, -9), (1.8, 1), (1.95, -3), (2.15, 3), (2.9, 3), (3.4, 0)), pecho=((0, 7), (.80, 3), (1.30, -14), (1.8, 0), (1.95, -6), (2.15, 4), (2.9, 4), (3.4, 0)), grupa=((0, 6), (1.2, 2), (1.5, -4), (1.8, 0)),
    cuello=((0, 63), (.42, 63), (.92, 14), (1.30, 2), (1.75, 8), (1.97, -12), (2.18, 20), (2.55, 23), (2.9, 18), (3.4, 2)), cabeza=((0, 10), (.42, 11), (.92, -2), (1.30, 4), (1.75, 8), (1.97, -16), (2.18, -8), (2.55, -4), (2.9, 0), (3.4, 2)),
    giro=((0, 0), (.6, 0), (.95, -5), (1.4, 4), (1.9, 0)), boca=((0, -5), (1.80, -5), (1.97, 4), (2.14, 36), (2.35, 40), (2.80, 34), (3.10, 0), (3.3, -5)), ojos=((0, 1), (.34, 1), (.46, .3), (.54, .75), (.66, 0), (2.0, 0), (2.18, .45), (2.8, .4), (3.1, 0)),
    mano=((0, 0), (1.05, 0)), pie=((0, -71), (1.10, -70), (1.40, -40), (1.75, 0)), cola=((0, 0), (.9, 0), (1.35, .45), (1.8, 1)), codo=((0, .10), (.95, .10), (1.6, 0)))
ENROSCA = [V(v).normalized() for v in ((.25, .5, -.80), (.6, .35, -.72), (.80, -.40, -.42), (.38, -.92, -.02), (.05, -1, .02))]
def resolver(t):
    p = {k: curva(c, t) for k, c in P.items()}; R, O = {}, {}; tiembla = .5 * math.sin(2 * math.pi * 11 * t) * max(0, min(1, (p['boca'] - 20) / 12)); alien = math.sin(2 * math.pi * t / 1.5) * (1 if t < .9 else .35)
    def fk(n, r): pa = B[n].parent; O[n] = O[pa.name] + R[pa.name] @ (H[n] - H[pa.name]) if pa else H[n] + V((0, p['y'], p['z'] + .004 * alien)); R[n] = r
    fk('cuerpo', X(p['lomo'])); fk('pecho', X(p['lomo'] + p['pecho'] - .8 * alien)); fk('grupa', X(p['lomo'] * .5 + p['grupa'])); fk('cuello', Z(p['giro'] * .5) @ X(p['cuello'])); fk('cabeza', Z(p['giro']) @ X(p['cabeza'] + tiembla)); fk('mandibula', R['cabeza'] @ X(p['boca'] + 2 * tiembla))
    for l in 'lr': fk('parpado_' + l, R['cabeza'] @ Matrix.Rotation(math.radians(70 * p['ojos']), 3, V((1, .38 if l == 'l' else -.38, 0))))
    def dos(a, b, c, fin, polo):  # cinemática inversa: las zarpas no se mueven del suelo
        pa = B[a].parent.name; s = O[pa] + R[pa] @ (H[a] - H[pa]); l1, l2 = (H[b] - H[a]).length, (H[c] - H[b]).length; d = fin - s; L = min(d.length, (l1 + l2) * .998); d.normalize(); q = (polo - d * polo.dot(d)).normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); m = s + d * x + q * math.sqrt(max(0, l1 * l1 - x * x)); f = s + d * L
        for n, u, v, r0 in ((a, s, m, H[b] - H[a]), (b, m, f, H[c] - H[b])): O[n] = u; R[n] = r0.rotation_difference(v - u).to_matrix()
        return f
    for l, s in (('l', 1), ('r', -1)):
        O['mano_' + l] = dos('brazo_' + l, 'antebrazo_' + l, 'mano_' + l, H['mano_' + l] + V((0, 0, -.095 * p['codo'] / .10)), V((s * 3 * p['codo'], 1, .25))); R['mano_' + l] = X(p['mano'])
        r = X(p['pie']); dd = H['dedos_' + l] - V((0, 0, 0)); ho = dd + r @ (H['pie_' + l] - H['dedos_' + l]) + V((s * .06 * -p['pie'] / 71, 0, 0)); O['pie_' + l] = dos('muslo_' + l, 'pierna_' + l, 'pie_' + l, ho, V((s * .5 * -p['pie'] / 71, -1, .35))); R['pie_' + l] = r; fk('dedos_' + l, X(0))
    for i in range(1, 6):
        n = f'cola{i}'; r0 = (H[f'cola{i + 1}'] - H[n]).normalized() if i < 5 else (H['cola5'] - H['cola4']).normalized() + V((0, -.6, 0)); r0.normalize(); k = p['cola']; pie_ = r0 + V((.16 * i * math.sin(2 * math.pi * t / 1.7 - .7 * i) * k, .05 * i * k, .03 * i * k)); fk(n, r0.rotation_difference(ENROSCA[i - 1].lerp(pie_.normalized(), k).normalized()).to_matrix())
    return {n: Matrix.Translation(O[n]) @ (R[n] @ REST[n].to_3x3()).to_4x4() for n in R}
act = bpy.data.actions.new('despierta'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; previo = {}
for i in range(round(DUR * 30) + 1):
    M = resolver(i / 30)
    for b in B:
        pb = rig.pose.bones[b.name]; pa = b.parent; loc = (REST[pa.name].inverted() @ REST[b.name]).inverted() @ M[pa.name].inverted() @ M[b.name] if pa else REST[b.name].inverted() @ M[b.name]; l, q, _ = loc.decompose()
        if b.name in previo: q.make_compatible(previo[b.name])
        previo[b.name] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i)
        if not pa: pb.location = l; pb.keyframe_insert('location', frame=i)
sc.frame_end = round(DUR * 30); sc.frame_set(0)
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='MATERIAL')
