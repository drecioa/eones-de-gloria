# Da el acabado (metal gastado, cuero, tela, piel) y lo hornea en texturas para el navegador.
from taller import PERSONAJE, OBRA
import bpy, sys, random, math, json
import numpy as np
bpy.ops.wm.open_mainfile(filepath=OBRA + '/armado.blend')
sc = bpy.context.scene; TAM = 2048; ACABADO = json.loads(sc.get('acabado', '{}'))
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
rig, cuerpo = bpy.data.objects['Esqueleto'], bpy.data.objects['Cuerpo']
def activar(*os):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active = os[0]
piezas = [bpy.data.objects[n] for n in sc['piezas']]
crin = [o for o in piezas if o.name.startswith('crin')]; arm = [o for o in piezas if o not in crin]
if crin: activar(*crin); bpy.ops.object.join(); crin = bpy.context.object; crin.name = 'Penacho'
activar(*arm); bpy.ops.object.join(); arm = bpy.context.object; arm.name = 'Armadura'
while arm.data.uv_layers: arm.data.uv_layers.remove(arm.data.uv_layers[0])
arm.data.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=.2, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
# penacho: color por vértice, oscuro en la raíz y distinto en cada cerda
if crin and 'Color' not in crin.data.color_attributes:
    random.seed(3); ca = crin.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(crin.data.vertices):
        k = (.35, .75, 1.15)[(i % 6) // 2] * random.Random(i // 6).uniform(.6, 1.2)
        ca.data[i].color = (.36 * k, .022 * k, .018 * k, 1)

class N:
    """Atajo para montar nodos."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.m = m
    def n(s, tipo, salida=0, **kw):
        x = s.t.nodes.new('ShaderNode' + tipo)
        for k, v in kw.items():
            if k.startswith('i_'):
                k = k[2:]; k = int(k) if k.isdigit() else k.replace('_', ' ')
                if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
                else: x.inputs[k].default_value = v
            else: setattr(x, k, v)
        return x.outputs[salida]
    def ruido(s, esc, det=6, asp=.55, coord=None): return s.n('TexNoise', 0, i_Vector=coord or s.obj, i_Scale=esc, i_Detail=det, i_Roughness=asp)
    def rampa(s, x, a, b, c=0., d=1.): return s.n('MapRange', 0, i_0=x, i_1=a, i_2=b, i_3=c, i_4=d)
    def op(s, o, a, b=0., c=0.): return s.n('Math', 0, operation=o, i_0=a, i_1=b, i_2=c)
    def mez(s, f, a, b): 
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    @property
    def obj(s): return s.n('TexCoord', 3)
    def ao(s, dist, dentro=False): return s.n('AmbientOcclusion', 1, i_Distance=dist, inside=dentro, samples=8)
def C(r, g, b): return (r, g, b, 1)

# colores de cada personaje: [oscuro, claro] del metal de adorno, pátina, tela, capa y tinte del pelo
T = {'aquiles': dict(oro=[C(.42, .215, .075), C(.66, .40, .15)], patina=.45, tela=[C(.22, .016, .014), C(.40, .035, .028)], capa=[C(.17, .010, .012), C(.33, .024, .022)], mancha=C(.10, .012, .012), pelo=(.95, .62, .40)),
     'juana': dict(oro=[C(.55, .30, .08), C(.80, .52, .17)], patina=0., tela=[C(.030, .026, .075), C(.070, .060, .150)], capa=[C(.52, .49, .44), C(.74, .71, .65)], mancha=C(.30, .27, .24), pelo=(.33, .185, .11))}.get(PERSONAJE) or dict(oro=[C(.42, .215, .075), C(.70, .43, .15)], patina=.15, pelo=ACABADO.get('pelo'))

def flor(x, y):
    """Máscara de una flor de lis en el cuadrado [-1, 1]."""
    x = np.abs(x); dentro = np.zeros(x.shape, bool)
    for pts in ([(0, 1), (.09, .82), (.17, .60), (.15, .36), (.07, .10), (0, .08)],  # pétalo central
                [(.06, .06), (.17, .30), (.30, .50), (.48, .55), (.62, .44), (.64, .25), (.55, .12), (.45, .14), (.49, .26), (.42, .35), (.32, .28), (.24, .06)],
                [(0, .02), (.27, .02), (.27, -.10), (0, -.10)],
                [(0, -.14), (.07, -.14), (.10, -.38), (0, -.68)], [(.09, -.14), (.22, -.14), (.27, -.26), (.40, -.26), (.36, -.42), (.20, -.42)]):
        if len(pts) == 12:  # suaviza el pétalo curvo
            for _ in range(2): pts = [tuple(np.add(np.multiply(p, 1 - k), np.multiply(q, k))) for p, q in zip(pts, pts[1:] + pts[:1]) for k in (.25, .75)]
        d = np.zeros(x.shape, bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 != y1: d ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        dentro |= d
    return dentro
def mascara(nombre, ancho, alto, flores, borde):
    """Dibujo dorado de una tela de ancho x alto metros: flores (x, y, tamaño) y una cenefa. Devuelve la imagen."""
    k = 1024 / max(ancho, alto); w, h = round(ancho * k), round(alto * k); y, x = np.mgrid[0:h, 0:w] / k
    m = np.zeros((h, w), bool)
    for fx, fy, t in flores: m |= flor((x - fx) / t, (y - fy) / t)
    if borde: m |= borde(x, y)
    img = bpy.data.images.new(nombre, w, h); px = np.ones((h, w, 4), np.float32); px[..., :3] = m[..., None]; img.pixels.foreach_set(px.ravel()); img.pack(); return img
def dibujo(s, nombre):
    """Proyecta el dibujo de Juana sobre el peto, la capa o el estandarte según la posición en reposo."""
    eje = lambda v, o: s.n('VectorMath', 1, operation='DOT_PRODUCT', i_0=s.n('VectorMath', 0, operation='SUBTRACT', i_0=s.obj, i_1=o), i_1=v)
    if nombre == 'peto': o, u, v, w, h, img = (-.075, 0, 1.225), (1, 0, 0), (0, 0, 1), .15, .15, mascara('m_peto', .15, .15, [(.075, .068, .068)], None)
    elif nombre == 'capa': o, u, v, w, h, img = (-.25, 0, .315), (1, 0, 0), (0, 0, 1), .5, 1.13, mascara('m_capa', .5, 1.13, [(x, y, .075) for x, y in [(.11, .19), (.25, .19), (.39, .19)]], lambda x, y: (np.abs(y - .055) < .020) | (np.abs(y - .088) < .004))
    else:
        b = list(sc['bandera']); o, v, u = b[:3], b[3:6], b[6:]; w, h = .98, .66
        img = mascara('m_bandera', w, h, [(.33, .33, .235), (.72, .47, .095), (.72, .20, .095)], lambda x, y: (y < .05 + .05 * x) | (y > .64 - .053 * x - .05) | (x < .045))
    c = s.n('CombineXYZ', 0, i_0=s.op('DIVIDE', eje(u, o), w), i_1=s.op('DIVIDE', eje(v, o), h))
    m = s.n('TexImage', 0, image=img, extension='CLIP', i_Vector=c)
    return s.op('MULTIPLY', m, s.op('LESS_THAN', s.n('SeparateXYZ', 1, i_0=s.obj), 0.)) if nombre == 'peto' else m

def motivo(s, p, c, al, sucio):
    """Dibujos de los materiales propios: franjas, manchas de jaguar, estrellas, escamas o filas de láminas."""
    x, y, z = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(3)]
    if 'franjas' in p:
        eje, n, color = p['franjas']; v = z if eje == 'z' else s.op('SQRT', s.op('ADD', s.op('MULTIPLY', x, x), s.op('MULTIPLY', y, y)))
        c = s.mez(s.op('GREATER_THAN', s.op('FRACT', s.op('MULTIPLY', v, float(n))), .55), c, C(*color))
    if 'rosetas' in p:
        co = s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='SCALE', i_0=s.n('TexNoise', 1, i_Vector=s.obj, i_Scale=30.), i_Scale=.022))
        d = s.n('TexVoronoi', 0, i_Vector=co, i_Scale=float(p['rosetas']) * .62, i_Randomness=.8); anillo = s.op('MULTIPLY', s.rampa(d, .20, .26), s.rampa(d, .46, .40))
        c = s.mez(s.rampa(d, .30, .22, 0., .45), c, C(.20, .085, .020)); c = s.mez(s.op('MULTIPLY', anillo, s.rampa(s.ruido(38, 2), .38, .46)), c, C(.012, .008, .006))
    if 'estrellas' in p:
        v = s.t.nodes.new('ShaderNodeTexVoronoi'); s.t.links.new(s.obj, v.inputs['Vector']); v.inputs['Scale'].default_value = 13.
        c = s.mez(s.op('LESS_THAN', v.outputs[0], s.op('MULTIPLY', s.n('SeparateColor', 0, i_0=v.outputs[1]), .17)), c, C(*p['estrellas']))
    if 'escamas' in p:
        d = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=float(p['escamas'])); c = s.mez(s.rampa(d, .30, .62, 0., .8), c, sucio); al = s.op('MULTIPLY', d, -1.6)
    if 'filas' in p:
        l = s.op('FRACT', s.op('MULTIPLY', s.op('ARCTAN2', x, y), 9.)); r = s.op('ADD', s.rampa(l, .10, .04), s.rampa(l, .90, .96)); c = s.mez(s.op('MULTIPLY', r, .85), c, sucio); al = s.op('ADD', al, s.op('MULTIPLY', r, -.8))
    return c, al
def receta(nombre, s):
    """Devuelve color, rugosidad, metal y altura de cada material."""
    ao = s.ao(.10); hueco = s.rampa(ao, .35, .85, 1, 0); canto = s.rampa(s.ao(.006, True), .55, .9, 1, 0)
    man = s.ruido(9, 8, .62); fino = s.ruido(60, 6, .6); gr = s.ruido(4, 5)
    propio = ACABADO.get('mats', {}).get(nombre)
    if propio and propio.get('limpio'): ao, hueco = 1., 0.  # láminas apiladas: la suciedad de los huecos las dejaría negras
    if propio:
        nombre = {'metal': 'bronce'}.get(propio['tipo'], propio['tipo']); osc, cla = C(*propio['oscuro']), C(*propio['claro']); sucio = C(*(x * .3 for x in propio['oscuro']))
    if nombre in ('laca', 'pelo'):
        c = s.mez(s.rampa(gr, .3, .7), osc, cla); al = s.op('MULTIPLY', fino, .3)
        if nombre == 'pelo':
            hebra = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(190, 190, 9)), i_Scale=1., i_Detail=3)
            c = s.mez(s.rampa(hebra, .35, .65), osc, cla); al = hebra
        c, al = motivo(s, propio, c, al, sucio); c = s.mez(s.op('MULTIPLY', hueco, .7), c, sucio)
        return ao, c, s.rampa(fino, .3, .7, .26, .42) if nombre == 'laca' else .72, 0., al, .0016
    if nombre == 'peto':  # acero con la flor de lis dorada en relieve
        d = dibujo(s, 'peto'); _, a, ra, ma, ha, f = receta('acero', s); _, b, rb, mb, hb, _ = receta('bronce', s)
        return ao, s.mez(d, a, b), s.op('ADD', s.op('MULTIPLY', ra, s.op('SUBTRACT', 1., d)), s.op('MULTIPLY', rb, d)), 1., s.op('ADD', ha, s.op('MULTIPLY', d, 1.5)), f
    if nombre == 'malla':
        aros = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=170.)
        return ao, s.mez(s.rampa(aros, .25, .6), C(.30, .30, .32), C(.03, .03, .035)), .45, .85, s.op('MULTIPLY', aros, -1.), .003
    if nombre in ('bronce', 'acero'):
        br = nombre == 'bronce'
        rayas = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(260, 18, 60), i_Rotation=(.5, .3, .9)), i_Scale=1., i_Detail=3)
        raya = s.rampa(rayas, .62, .72)
        c = s.mez(s.rampa(man, .35, .68), osc if propio else T['oro'][0] if br else C(.36, .37, .39), cla if propio else T['oro'][1] if br else C(.58, .59, .61))
        suc = s.op('MAXIMUM', s.op('MULTIPLY', hueco, .95), s.op('MULTIPLY', s.rampa(man, .58, .74), .35))
        c = s.mez(suc, c, sucio if propio else C(.075, .045, .022) if br else C(.08, .07, .065))
        if br and not propio: c = s.mez(s.op('MULTIPLY', s.rampa(s.op('MULTIPLY', hueco, gr), .30, .50), T['patina']), c, C(.10, .17, .12))  # pátina
        c = s.mez(s.op('MULTIPLY', canto, .75), c, C(*(min(1, x * 1.3 + .05) for x in cla[:3])) if propio else C(.86, .60, .30) if br else C(.8, .8, .8))
        ru = s.op('ADD', s.rampa(fino, .3, .7, .22, .38), s.op('ADD', s.op('MULTIPLY', suc, .38), s.op('MULTIPLY', raya, .12)))
        ru = s.op('SUBTRACT', ru, s.op('MULTIPLY', canto, .10))
        me = s.op('SUBTRACT', 1., s.op('MULTIPLY', suc, .45))
        golpes = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=42., feature='SMOOTH_F1')
        al = s.op('ADD', s.op('MULTIPLY', golpes, .55), s.op('ADD', s.op('MULTIPLY', raya, -.25), s.op('MULTIPLY', fino, .25)))
        if propio: c, al = motivo(s, propio, c, al, sucio)
        return ao, c, ru, me, al, .0012
    if nombre == 'cuero':
        poro = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=330.)
        c = s.mez(s.rampa(man, .3, .7), *((osc, cla) if propio else (C(.045, .018, .009), C(.17, .072, .032))))
        c = s.mez(s.op('MULTIPLY', canto, .7), c, C(*(x * 1.9 for x in cla[:3])) if propio else C(.36, .19, .10)); c = s.mez(s.op('MULTIPLY', hueco, .8), c, C(.012, .007, .005))
        return ao, c, s.op('ADD', s.rampa(man, .3, .7, .50, .72), s.op('MULTIPLY', canto, .1)), 0., s.op('ADD', s.op('MULTIPLY', poro, .5), man), .0022
    if nombre in ('tela', 'capa', 'bandera'):
        hilo = s.op('MULTIPLY', s.n('TexWave', 0, i_Vector=s.obj, i_Scale=190., i_Distortion=1.2, bands_direction='X'), s.n('TexWave', 0, i_Vector=s.obj, i_Scale=190., i_Distortion=1.2, bands_direction='Z'))
        a, b = (osc, cla) if propio else T['tela' if nombre == 'tela' else 'capa']
        c = s.mez(s.rampa(gr, .3, .7), a, b); c = s.mez(s.op('MULTIPLY', s.rampa(fino, .45, .75), .35), c, C(*(x * .6 for x in osc[:3])) if propio else T['mancha'])
        if propio: c, _ = motivo(s, propio, c, 0., sucio)
        if PERSONAJE == 'juana' and nombre != 'tela': c = s.mez(dibujo(s, nombre), c, C(.55, .33, .07))
        c = s.mez(s.op('MULTIPLY', hueco, .75), c, sucio if propio else C(.03, .004, .005) if PERSONAJE == 'aquiles' else C(.05, .045, .05))
        if nombre == 'capa':  # polvo del camino en el bajo
            z = s.n('SeparateXYZ', 2, i_0=s.obj); c = s.mez(s.op('MULTIPLY', s.rampa(s.op('ADD', z, s.op('MULTIPLY', man, .25)), .85, .56), .55), c, C(.20, .13, .085))
        return ao, c, .88, 0., s.op('ADD', hilo, s.op('MULTIPLY', fino, .8)), .0007
    if nombre == 'madera':
        v = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(60, 60, 5)), i_Scale=2.5, i_Detail=6)
        return ao, s.mez(s.rampa(v, .3, .7), *((osc, cla) if propio else (C(.10, .045, .018), C(.30, .165, .075)))), .58, 0., v, .002
    # esmalte del escudo: pintura roja saltada que deja ver bronce
    salta = s.op('GREATER_THAN', s.op('ADD', man, s.op('MULTIPLY', fino, .25)), .735)
    c = s.mez(s.rampa(gr, .3, .7), C(.17, .010, .010), C(.31, .022, .018)); c = s.mez(s.op('MULTIPLY', hueco, .8), c, C(.03, .006, .005))
    c = s.mez(salta, c, C(.50, .29, .11))
    return ao, c, s.op('ADD', s.rampa(fino, .3, .7, .42, .6), s.op('MULTIPLY', salta, -.08)), s.op('MULTIPLY', salta, .9), s.op('ADD', s.op('MULTIPLY', salta, -.8), s.op('MULTIPLY', fino, .3)), .0018

PIEL = ACABADO.get('piel') or dict(valor=.74 if PERSONAJE == 'aquiles' else .86)
def piel(s, img, labios):
    ao = s.ao(.09); hueco = s.rampa(ao, .3, .85, 1, 0); t = s.n('TexImage', 0, image=img)
    c = s.n('Gamma', 0, i_0=t, i_1=1.12);
    c = s.n('HueSaturation', 0, i_Hue=.497, i_Saturation=PIEL.get('sat', 1.12), i_Value=PIEL['valor'], i_Fac=1., i_Color=c)
    if 'tinte' in PIEL: c = s.n('VectorMath', 0, operation='MULTIPLY', i_0=c, i_1=PIEL['tinte'])
    x, y, z = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(3)]
    pelo = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(520, 520, 150)), i_Scale=1., i_Detail=2)
    if not labios and PERSONAJE == 'aquiles':  # barba corta: mandíbula, mentón y bigote
        ZO = 1.7747; jaw = s.op('MULTIPLY', s.rampa(z, ZO - .052, ZO - .066), s.rampa(z, ZO - .150, ZO - .118)); jaw = s.op('MULTIPLY', jaw, s.rampa(y, -.03, -.055))
        lat = s.op('MULTIPLY', s.op('MULTIPLY', s.rampa(s.op('ABSOLUTE', x), .046, .060), s.rampa(z, ZO - .018, ZO - .05)), s.op('MULTIPLY', s.rampa(z, ZO - .150, ZO - .118), s.rampa(y, -.02, -.045)))
        zona = s.op('MAXIMUM', jaw, lat); den = s.op('MULTIPLY', zona, s.rampa(pelo, .36, .58, .45, 1.))
        c = s.mez(s.op('MULTIPLY', den, .86), c, C(.055, .028, .015))
    else: den = 0.
    man = s.ruido(14, 6); mugre = s.op('MULTIPLY', s.rampa(man, .5, .75), .22)
    c = s.mez(mugre, c, C(.16, .085, .05)); c = s.mez(s.op('MULTIPLY', hueco, .55), c, C(.085, .03, .018))
    g = s.n('RGBToBW', 0, i_0=t); poro = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=520.)
    al = s.op('ADD', s.op('MULTIPLY', g, 1.6), s.op('ADD', s.op('MULTIPLY', poro, .16), s.op('MULTIPLY', den, .5)))
    return ao, c, .42 if labios else s.op('ADD', s.rampa(s.ruido(30), .3, .7, .46, .60), s.op('MULTIPLY', den, .2)), 0., al, .0016

sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.render.bake.use_selected_to_active = False
# lado final de cada textura (color, resto): se ve a distancia de batalla y hay diez personajes en memoria
REDUCIDO = {'armadura': (1024, 512), 'cuerpo': (512, 256)}
def hornear(o, nombre, tam, f):
    imgs = {k: bpy.data.images.new(f'{nombre}_{k}', tam, tam, alpha=False) for k in ('color', 'orm', 'normal')}
    for k in ('orm', 'normal'): imgs[k].colorspace_settings.name = 'Non-Color'
    sal = []
    for sl in o.material_slots:
        if sl.material.users > 1: sl.material = sl.material.copy()
        s = N(sl.material); img = next((n.image for n in s.t.nodes if n.type == 'TEX_IMAGE' and n.image), None)
        s.t.nodes.clear(); s.img = img
        ao, c, ru, me, al, fuerza = f(sl.material.name.split('.')[0] if nombre == 'armadura' else sl.material.name, s)
        orm = s.t.nodes.new('ShaderNodeCombineColor')
        for i, v in enumerate((ao, ru, me)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, orm.inputs[i])
            else: orm.inputs[i].default_value = v
        em = s.t.nodes.new('ShaderNodeEmission'); pr = s.t.nodes.new('ShaderNodeBsdfPrincipled'); out = s.t.nodes.new('ShaderNodeOutputMaterial')
        s.t.links.new(s.n('Bump', 0, i_Height=al, i_Distance=fuerza, i_Strength=.8), pr.inputs['Normal'])
        ti = s.t.nodes.new('ShaderNodeTexImage'); s.t.nodes.active = ti; sal.append((s.t, em, pr, out, ti, {'color': c, 'orm': orm.outputs[0]}))
    activar(o)
    for k in ('color', 'orm', 'normal'):
        for t, em, pr, out, ti, src in sal:
            ti.image = imgs[k]
            if k == 'normal': t.links.new(pr.outputs[0], out.inputs[0])
            else: t.links.new(src[k], em.inputs[0]); t.links.new(em.outputs[0], out.inputs[0])
        sc.cycles.samples = 4 if k != 'normal' else 2
        sc.view_settings.view_transform = 'Standard'
        bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT')
        lado = REDUCIDO[nombre][k != 'color']; imgs[k].scale(lado, lado)
        imgs[k].filepath_raw = f'{OBRA}/{nombre}_{k}.png'; imgs[k].file_format = 'PNG'; imgs[k].save()
    m = bpy.data.materials.new(nombre); s = N(m); pr = s.t.nodes['Principled BSDF']; m.use_backface_culling = nombre == 'cuerpo'
    s.t.links.new(s.n('TexImage', 0, image=imgs['color']), pr.inputs['Base Color'])
    sep = s.t.nodes.new('ShaderNodeSeparateColor'); s.t.links.new(s.n('TexImage', 0, image=imgs['orm']), sep.inputs[0])
    s.t.links.new(sep.outputs[1], pr.inputs['Roughness']); s.t.links.new(sep.outputs[2], pr.inputs['Metallic'])
    s.t.links.new(s.n('NormalMap', 0, i_Color=s.n('TexImage', 0, image=imgs['normal'])), pr.inputs['Normal'])
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = s.t.nodes.new('ShaderNodeGroup'); gn.node_tree = g; s.t.links.new(sep.outputs[0], gn.inputs[0])
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
import time; t = time.time()
hornear(arm, 'armadura', TAM, receta); print('armadura', time.time() - t)
hornear(cuerpo, 'cuerpo', TAM, lambda n, s: piel(s, s.img, n.endswith('lips'))); print('cuerpo', time.time() - t)
# materiales sencillos para lo pequeño
def simple(o, rug, alfa, tinte=None, lado=256):
    if not o: return
    m = o.data.materials[0]; img = next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None); print(o.name, img and tuple(img.size))
    m2 = bpy.data.materials.new(o.name.lower()); s = N(m2); pr = s.t.nodes['Principled BSDF']; pr.inputs['Roughness'].default_value = rug
    if img:
        if tinte:
            px = [0.] * len(img.pixels); img.pixels.foreach_get(px)
            for i in range(0, len(px), 4):
                g = (px[i] + px[i + 1] + px[i + 2]) / 3
                for k in range(3): px[i + k] = min(1, g * tinte[k])
            img.pixels.foreach_set(px); img.pack()
        if max(img.size) > lado: img.scale(lado, lado)
        x = s.t.nodes.new('ShaderNodeTexImage'); x.image = img; s.t.links.new(x.outputs[0], pr.inputs['Base Color'])
        if alfa: s.t.links.new(x.outputs[1], pr.inputs['Alpha'])
    m2.use_backface_culling = False; o.data.materials.clear(); o.data.materials.append(m2)
O = bpy.data.objects.get
simple(O('Eyes'), .08, True, ACABADO.get('ojos')); simple(O('Eyebrows'), .8, True, ACABADO.get('cejas')); simple(O('Eyelashes'), .8, True); simple(O('Hair'), .6, True, T['pelo'], 512)
if crin:
    m = bpy.data.materials.new('penacho'); s = N(m); pr = s.t.nodes['Principled BSDF']; pr.inputs['Roughness'].default_value = .7; m.use_backface_culling = False
    s.t.links.new(s.n('VertexColor', 0, layer_name='Color'), pr.inputs['Base Color']); crin.data.materials.clear(); crin.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/horneado.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/h1.png', (.7, -2.6, 1.3), (0, 0, 1.2), 700, 800, 55, 12)
    ver.render(OBRA + '/h2.png', (.35, -1.1, 1.78), (0, 0, 1.62), 600, 800, 55, 12)
