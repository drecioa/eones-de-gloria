# Da el acabado (metal gastado, cuero, tela, piel) y lo hornea en texturas para el navegador.
from taller import PERSONAJE, OBRA
import bpy, sys, random, math, json
import numpy as np
bpy.ops.wm.open_mainfile(filepath=OBRA + '/armado.blend')
sc = bpy.context.scene; TAM = 2048; ACABADO = json.loads(sc.get('acabado', '{}'))
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
rig, cuerpo = bpy.data.objects['Esqueleto'], bpy.data.objects.get('Cuerpo')  # el carro de Ramsés no lleva cuerpo
from nodos import *
piezas = [bpy.data.objects[n] for n in sc['piezas']]
crin = [o for o in piezas if o.name.startswith('crin')]; arm = [o for o in piezas if o not in crin]
if crin: activar(*crin); bpy.ops.object.join(); crin = bpy.context.object; crin.name = 'Penacho'
activar(*arm); bpy.ops.object.join(); arm = bpy.context.object; arm.name = 'Armadura'
while arm.data.uv_layers: arm.data.uv_layers.remove(arm.data.uv_layers[0])
arm.data.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
angulo, hueco_uv = ACABADO.get('costuras', (1.15, .0015))  # hasta qué ángulo no se corta una tela y cuánto se separan los trozos: en una tela clara y plisada, el color del vecino asoma por la costura
bpy.ops.uv.smart_project(angle_limit=angulo, island_margin=hueco_uv, area_weight=.2, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
if 'escama' in arm.data.color_attributes:  # cada serpiente se despliega en una sola tira, abierta por el vientre, para que las escamas no se corten
    m, uv, e = arm.data, arm.data.uv_layers[0].uv, arm.data.color_attributes['escama'].data; tira = [c for c in m.polygons if len(c.vertices) == 4 and all(e[i].color[3] > .5 for i in c.vertices)]; dentro = {c.index for c in tira}; area = lambda P: abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2
    resto = [c for c in m.polygons if c.index not in dentro]; k = math.sqrt(sum(area([uv[i].vector for i in c.loop_indices]) for c in resto) / sum(c.area for c in resto))
    for c in tira:
        g = [math.atan2(e[i].color[1] - 1, e[i].color[0] - 1) for i in c.vertices]; g = [a + 2 * math.pi if max(g) - min(g) > math.pi and a < 0 else a for a in g]
        for i, v, a in zip(c.loop_indices, c.vertices, g): uv[i].vector = (a * .033 * k, e[v].color[2] * .028 * k)
enteros = set()
if 'pliego' in arm.data.color_attributes:  # paños de una pieza: su sitio viene en metros, con la talla en el tercer canal
    m, uv, e = arm.data, arm.data.uv_layers[0].uv, arm.data.color_attributes['pliego'].data; enteros = {c.index for c in m.polygons if e[c.loop_start].color[2] > 0}
    area = lambda P: abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2; resto = [c for c in m.polygons if c.index not in enteros]; k = math.sqrt(sum(area([uv[i].vector for i in c.loop_indices]) for c in resto) / sum(c.area for c in resto)) * 1.15
    for i in enteros:
        for q in m.polygons[i].loop_indices: x, y, talla = e[q].color[:3]; uv[q].vector = (x * k * talla, y * k * talla)
if enteros or 'detalle' in ACABADO:  # dibujos menudos, como una greca: sus caras se agrandan en la textura y se vuelve a repartir el sitio
    k, finos = ACABADO.get('detalle', (1, ())); finos = {i for i, m in enumerate(arm.data.materials) if m.name in finos}; uv = arm.data.uv_layers[0].uv
    for c in arm.data.polygons:
        if c.material_index in finos and c.index not in enteros:
            for i in c.loop_indices: uv[i].vector = uv[i].vector * k
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=hueco_uv); bpy.ops.object.mode_set(mode='OBJECT')
# penacho: color por vértice, oscuro en la raíz y distinto en cada cerda
if crin and 'Color' not in crin.data.color_attributes:
    random.seed(3); ca = crin.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(crin.data.vertices):
        k = (.35, .75, 1.15)[(i % 6) // 2] * random.Random(i // 6).uniform(.6, 1.2)
        ca.data[i].color = (.36 * k, .022 * k, .018 * k, 1)

# colores de cada personaje: [oscuro, claro] del metal de adorno, pátina, tela, capa y tinte del pelo
T = {'aquiles': dict(oro=[C(.42, .215, .075), C(.66, .40, .15)], patina=.45, tela=[C(.22, .016, .014), C(.40, .035, .028)], capa=[C(.17, .010, .012), C(.33, .024, .022)], mancha=C(.10, .012, .012), pelo=(.95, .62, .40))}.get(PERSONAJE) or dict(oro=[C(.42, .215, .075), C(.70, .43, .15)], patina=.15, pelo=ACABADO.get('pelo'))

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
    if 'ranas' in p:  # camuflaje de manchas redondas, como la piel de una rana: cada una de un tono y con su contorno
        n, *tonos = p['ranas']; co = s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='MULTIPLY', i_0=s.n('VectorMath', 0, operation='SUBTRACT', i_0=s.n('TexNoise', 'Color', i_Vector=s.obj, i_Scale=30., i_Detail=0.), i_1=(.5, .5, .5)), i_1=(.026, .026, .026)))
        for k, tono in enumerate(tonos):
            d = s.n('TexVoronoi', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=co, i_1=(.37 * k, .21 * k, .13 * k)), i_Scale=float(n), i_Randomness=.7)
            c = s.mez(s.rampa(d, .45, .48, .55, 0.), c, C(*(x * .45 for x in tono))); c = s.mez(s.rampa(d, .42, .44, 1., 0.), c, C(*tono))
    if 'escamas' in p:
        d = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=float(p['escamas'])); c = s.mez(s.rampa(d, .30, .62, 0., .8), c, sucio); al = s.op('MULTIPLY', d, -1.6)
    if 'tubo' in p:  # serpientes: rombos imbricados por el lomo y placas claras en el vientre; su sitio viene en el atributo escama
        panza, k = p['tubo']; e = s.n('VertexColor', 0, layer_name='escama'); g = s.op('DIVIDE', s.op('ARCTAN2', s.op('SUBTRACT', s.n('SeparateXYZ', 1, i_0=e), 1.), s.op('SUBTRACT', s.n('SeparateXYZ', 0, i_0=e), 1.)), 2 * math.pi); b = s.op('MULTIPLY', s.n('SeparateXYZ', 2, i_0=e), k); a = s.op('MULTIPLY', g, 6.)
        P, Q = s.op('ADD', a, b), s.op('SUBTRACT', b, a); lado = lambda v: s.op('ABSOLUTE', s.op('SUBTRACT', s.op('FRACT', v), .5)); d = s.op('MULTIPLY', s.op('MAXIMUM', lado(P), lado(Q)), 2.); vientre = s.rampa(s.op('ABSOLUTE', g), .30, .37)
        c = s.mez(s.op('MULTIPLY', s.n('TexWhiteNoise', 0, i_Vector=s.n('CombineXYZ', 0, i_0=s.op('FLOOR', P), i_1=s.op('FLOOR', Q))), .5), C(*p['claro']), C(*p['oscuro'])); c = s.mez(s.rampa(s.op('ABSOLUTE', g), .10, .30, 0., .55), c, C(*panza)); c = s.mez(s.rampa(d, .30, .75, 0., .5), c, C(*panza)); c = s.mez(s.rampa(d, .74, .92, 0., .95), c, sucio)
        placa = s.op('MULTIPLY', lado(s.op('MULTIPLY', b, 1.4)), 2.); c = s.mez(vientre, c, s.mez(s.rampa(placa, .78, .95), C(*panza), C(*(x * .35 for x in panza)))); al = s.op('MULTIPLY', s.mez(vientre, d, placa), -1.2)
    if 'filas' in p:
        l = s.op('FRACT', s.op('MULTIPLY', s.op('ARCTAN2', x, y), 9.)); r = s.op('ADD', s.rampa(l, .10, .04), s.rampa(l, .90, .96)); c = s.mez(s.op('MULTIPLY', r, .85), c, sucio); al = s.op('ADD', al, s.op('MULTIPLY', r, -.8))
    if 'vetas' in p:  # lapislázuli: nubes claras y motas oscuras
        c = s.mez(s.rampa(s.ruido(15, 6, .7), .48, .60, 0., .6), c, C(*(x * 1.9 + .012 for x in p['claro']))); c = s.mez(s.rampa(s.ruido(24, 5, .7), .52, .62, 0., .8), c, C(*p['oscuro']))
    if 'baja' in p: a, b, color = p['baja']; c = s.mez(s.rampa(s.op('ADD', z, s.op('MULTIPLY', s.ruido(9, 4), .12)), b, a), c, C(*color))  # se oscurece hacia el suelo, como las patas de un caballo
    for centro, a, b, color in p.get('manchas', ()): c = s.mez(s.rampa(s.n('VectorMath', 1, operation='DISTANCE', i_0=s.obj, i_1=centro), a, b, 1., 0.), c, C(*color))
    if 'dibujo' in p:  # imagen en blanco y negro que tiñe el material; su sitio viene en el atributo dibujo. realce es cuánto sobresale lo pintado
        img = bpy.data.images.load(f"{OBRA}/{p['dibujo']}.png", check_existing=True); img.colorspace_settings.name = 'Non-Color'
        t = s.n('RGBToBW', 0, i_0=s.n('TexImage', 0, image=img, extension=p.get('borde', 'REPEAT'), i_Vector=s.n('VertexColor', 0, layer_name='dibujo'))); c = s.mez(t, c, C(*p['tinta'])); al = s.op('ADD', al, s.op('MULTIPLY', t, p.get('realce', .8)))
    if 'grano' in p:  # labrado menudo: cuentas con el fondo oscuro
        d = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=float(p['grano'])); c = s.mez(s.rampa(d, .28, .50, 0., .85), c, sucio); al = s.op('MULTIPLY', d, -1.4)
    return c, al
def receta(nombre, s):
    """Devuelve color, rugosidad, metal y altura de cada material."""
    ao = s.ao(.10); hueco = s.rampa(ao, .35, .85, 1, 0); canto = s.rampa(s.ao(.006, True), .55, .9, 1, 0)
    man = s.ruido(9, 8, .62); fino = s.ruido(60, 6, .6); gr = s.ruido(4, 5)
    propio = ACABADO.get('mats', {}).get(nombre)
    if propio and propio.get('limpio'): ao, hueco = 1., 0.  # láminas apiladas: la suciedad de los huecos las dejaría negras
    if propio:
        nombre = {'metal': 'bronce'}.get(propio['tipo'], propio['tipo']); osc, cla = C(*propio['oscuro']), C(*propio['claro']); sucio = C(*(propio.get('hueco') or [x * .3 for x in propio['oscuro']]))
    if nombre in ('laca', 'pelo'):
        c = s.mez(s.rampa(gr, .3, .7), osc, cla); al = s.op('MULTIPLY', fino, .3)
        if nombre == 'pelo':
            hebra = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(190, 190, 9)), i_Scale=1., i_Detail=3)
            c = s.mez(s.rampa(hebra, .35, .65), osc, cla); al = hebra
        c, al = motivo(s, propio, c, al, sucio); c = s.mez(s.op('MULTIPLY', hueco, .7), c, sucio)
        return ao, c, propio['rugosidad'] if propio and 'rugosidad' in propio else s.rampa(fino, .3, .7, .26, .42) if nombre == 'laca' else .72, 0., al, .0016
    if nombre == 'malla':
        aros = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=(propio or {}).get('aros', 170.))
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
        ru = s.op('ADD', s.rampa(fino, .3, .7, *(propio or {}).get('rug', (.22, .38))), s.op('ADD', s.op('MULTIPLY', suc, .38), s.op('MULTIPLY', raya, .12)))
        ru = s.op('SUBTRACT', ru, s.op('MULTIPLY', canto, .10))
        me = s.op('SUBTRACT', 1., s.op('MULTIPLY', suc, .45))
        golpes = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=42., feature='SMOOTH_F1')
        al = s.op('ADD', s.op('MULTIPLY', golpes, .55), s.op('ADD', s.op('MULTIPLY', raya, -.25), s.op('MULTIPLY', fino, .25)))
        if propio and 'oxido' in propio:  # hierro viejo: el óxido entra por las juntas y en picaduras sueltas, mate y sin brillo
            ox = s.rampa(s.op('ADD', s.op('MULTIPLY', hueco, .10), s.op('ADD', s.op('MULTIPLY', fino, .60), s.op('MULTIPLY', man, .40))), .50, .60)
            c = s.mez(s.op('MULTIPLY', ox, .8), c, C(*propio['oxido'])); ru = s.op('ADD', ru, s.op('ADD', .10, s.op('MULTIPLY', ox, .28))); me = s.op('SUBTRACT', me, s.op('MULTIPLY', ox, .45))
        if propio: c, al = motivo(s, propio, c, al, sucio)
        return ao, c, ru, me, al, .0012
    if nombre == 'cuero':
        poro = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=330.)
        c = s.mez(s.rampa(man, .3, .7), *((osc, cla) if propio else (C(.045, .018, .009), C(.17, .072, .032))))
        c = s.mez(s.op('MULTIPLY', canto, .7), c, C(*(x * 1.9 for x in cla[:3])) if propio else C(.36, .19, .10)); c = s.mez(s.op('MULTIPLY', hueco, .8), c, C(.012, .007, .005))
        if propio and 'cuarteado' in propio:  # cuero cuarteado: las grietas dejan ver el tono vivo
            d = s.n('TexVoronoi', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='MULTIPLY', i_0=s.n('TexNoise', 'Color', i_Vector=s.obj, i_Scale=22.), i_1=(.05, .05, .05))), i_Scale=40., feature='DISTANCE_TO_EDGE')
            c = s.mez(s.op('MULTIPLY', s.rampa(d, 0., .11, .55, 0.), s.rampa(man, .38, .62, .10, 1.)), c, C(*propio['cuarteado']))
        if propio and 'oxido' in propio:  # pintura saltada: óxido en los cantos y en desconchones sueltos
            c = s.mez(s.op('MULTIPLY', s.rampa(s.op('ADD', s.op('MULTIPLY', canto, .16), s.op('ADD', s.op('MULTIPLY', fino, .55), s.op('MULTIPLY', man, .45))), .60 - .05 * propio.get('mas', 0), .68), .85), c, C(*propio['oxido']))
        return ao, c, s.op('ADD', s.rampa(man, .3, .7, *(propio or {}).get('rug', (.50, .72))), s.op('MULTIPLY', canto, .1)), 0., s.op('ADD', s.op('MULTIPLY', poro, .5), man), .0022
    if nombre in ('tela', 'capa', 'bandera'):
        hilo = s.op('MULTIPLY', s.n('TexWave', 0, i_Vector=s.obj, i_Scale=190., i_Distortion=1.2, bands_direction='X'), s.n('TexWave', 0, i_Vector=s.obj, i_Scale=190., i_Distortion=1.2, bands_direction='Z'))
        a, b = (osc, cla) if propio else T['tela' if nombre == 'tela' else 'capa']
        c = s.mez(s.rampa(gr, .3, .7), a, b); c = s.mez(s.op('MULTIPLY', s.rampa(fino, .45, .75), .35), c, C(*(x * .6 for x in osc[:3])) if propio else T['mancha'])
        if propio: c, dib = motivo(s, propio, c, 0., sucio)
        c = s.mez(s.op('MULTIPLY', hueco, .75), c, sucio if propio else C(.03, .004, .005) if PERSONAJE == 'aquiles' else C(.05, .045, .05))
        if nombre == 'capa':  # polvo del camino en el bajo
            z = s.n('SeparateXYZ', 2, i_0=s.obj); c = s.mez(s.op('MULTIPLY', s.rampa(s.op('ADD', z, s.op('MULTIPLY', man, .25)), .85, .56), .55), c, C(.20, .13, .085))
        if propio and 'brillo' in propio:  # bordado en hilo de oro: brilla donde la tela no
            img = bpy.data.images[f"{propio['dibujo']}.png"]; t = s.n('RGBToBW', 0, i_0=s.n('TexImage', 0, image=img, extension=propio.get('borde', 'REPEAT'), i_Vector=s.n('VertexColor', 0, layer_name='dibujo')))
            return ao, c, s.rampa(t, 0., 1., .88, .42), s.op('MULTIPLY', t, .55), s.op('ADD', s.op('MULTIPLY', fino, .8), dib), .0010
        return ao, c, .88, 0., s.op('ADD', s.op('ADD', hilo, s.op('MULTIPLY', fino, .8)), dib if propio and 'dibujo' in propio else 0.), .0007
    if nombre == 'madera':
        v = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(60, 60, 5)), i_Scale=2.5, i_Detail=6)
        c = s.mez(s.rampa(v, .3, .7), *((osc, cla) if propio else (C(.10, .045, .018), C(.30, .165, .075))))
        if propio and 'pintura' in propio:  # tabla pintada: la pintura salta en tiras a lo largo de la veta, más en los cantos y cerca del suelo
            q = s.op('ADD', s.op('ADD', s.op('MULTIPLY', v, .55), s.op('MULTIPLY', man, .45)), s.op('ADD', s.op('MULTIPLY', canto, .10), s.rampa(s.n('SeparateXYZ', 2, i_0=s.obj), 0., .9, .07, 0.))); salta = s.rampa(q, .575, .60)
            pin = s.mez(s.rampa(fino, .3, .7), C(*(x * .72 for x in propio['pintura'])), C(*propio['pintura'])); c = s.mez(salta, s.mez(s.op('MULTIPLY', hueco, .6), pin, osc), c); v = s.op('SUBTRACT', s.op('MULTIPLY', v, .5), s.op('MULTIPLY', salta, .5))
        return ao, c, .58, 0., v, .002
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
    if 'surcos' in PIEL: c = s.mez(s.op('MULTIPLY', s.rampa(s.ao(.035), .70, .97, 1, 0), PIEL['surcos']), c, C(.006, .004, .004))  # piel oscura: sin esto los músculos no se leen
    if labios and 'labios' in PIEL: c = s.mez(PIEL.get('cubre', .75), c, C(*PIEL['labios']))
    x, y, z = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(3)]
    if 'sombra' in PIEL and not labios:  # ojos ahumados: una mancha alrededor de cada ojo, más larga hacia la sien
        P = [v.co for v in bpy.data.objects['Eyes'].data.vertices]; ex, ez = (sum(f(p) for p in P) / len(P) for f in (lambda p: abs(p.x), lambda p: p.z)); q = lambda v, c, r: s.op('POWER', s.op('ABSOLUTE', s.op('DIVIDE', s.op('SUBTRACT', v, c), r)), 2.)
        c = s.mez(s.op('MULTIPLY', s.rampa(s.op('ADD', q(s.op('ABSOLUTE', x), ex + .006, .027), q(z, ez + .005, .015)), .35, 1.1, .85, 0.), s.rampa(y, min(p.y for p in P) + .035, min(p.y for p in P) + .02)), c, C(*PIEL['sombra']))
    pelo = s.n('TexNoise', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Scale=(520, 520, 150)), i_Scale=1., i_Detail=2)
    if not labios and (PERSONAJE == 'aquiles' or 'barba' in PIEL):  # barba corta: mandíbula, mentón y bigote
        ZO = PIEL.get('barba', 1.7747); jaw = s.op('MULTIPLY', s.rampa(z, ZO - .052, ZO - .066), s.rampa(z, ZO - .150, ZO - .118)); jaw = s.op('MULTIPLY', jaw, s.rampa(y, -.03, -.055))
        lat = s.op('MULTIPLY', s.op('MULTIPLY', s.rampa(s.op('ABSOLUTE', x), .046, .060), s.rampa(z, ZO - .018, ZO - .05)), s.op('MULTIPLY', s.rampa(z, ZO - .150, ZO - .118), s.rampa(y, -.02, -.045)))
        zona = s.op('MAXIMUM', jaw, lat); den = s.op('MULTIPLY', zona, s.rampa(pelo, .36, .58, .45, 1.))
        c = s.mez(s.op('MULTIPLY', den, .86), c, C(.055, .028, .015))
    else: den = 0.
    man = s.ruido(14, 6); mugre = s.op('MULTIPLY', s.rampa(man, .5, .75), .22)
    c = s.mez(mugre, c, C(.16, .085, .05)); c = s.mez(s.op('MULTIPLY', hueco, .55), c, C(.085, .03, .018))
    g = s.n('RGBToBW', 0, i_0=t); poro = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=520.)
    al = s.op('ADD', s.op('MULTIPLY', g, 1.6), s.op('ADD', s.op('MULTIPLY', poro, .16), s.op('MULTIPLY', den, .5)))
    return ao, c, .42 if labios else s.op('ADD', s.rampa(s.ruido(30), .3, .7, *PIEL.get('rug', (.46, .60))), s.op('MULTIPLY', den, .2)), 0., al, .0016

# lado final de cada textura (color, resto): se ve a distancia de batalla y hay diez personajes en memoria
REDUCIDO = {'armadura': (1024, 512), 'cuerpo': (512, 256)}
import time; t = time.time()
hornear(arm, 'armadura', TAM, receta, REDUCIDO['armadura']); print('armadura', time.time() - t)
arm.data.materials[0].use_backface_culling = bool(ACABADO.get('maciza'))  # si toda la tela tiene grosor sobra pintarla por dentro: el revés oscuro asomaría como puntitos en el filo de cada pliegue
if cuerpo: hornear(cuerpo, 'cuerpo', TAM, lambda n, s: piel(s, s.img, n.endswith('lips')), REDUCIDO['cuerpo']); print('cuerpo', time.time() - t)
# materiales sencillos para lo pequeño
def simple(o, rug, alfa, tinte=None, lado=256, iris=None):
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
        if iris:  # ojo de reptil: iris de color con la pupila en rendija
            n = img.size[0]; px = np.empty(n * n * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(n, n, 4); Y, X = np.mgrid[0:n, 0:n] / n
            for cx, cy in ((.289, .293), (.705, .705)):  # centros de los dos iris en la textura de MakeHuman
                x, y = (X - cx) / .114, (Y - cy) / .114; r = np.hypot(x, y); g = .62 + .38 * np.sin(np.arctan2(y, x) * 34) ** 2 * r; k = (g * np.clip((1.02 - r) / .16, .12, 1) * np.clip((np.hypot(x / .20, y / .86) - .95) / .2, 0, 1))[..., None]; px[r < 1, :3] = (np.array(iris) * k)[r < 1]
            img.pixels.foreach_set(px.ravel()); img.pack()
        if max(img.size) > lado: img.scale(lado, lado)
        x = s.t.nodes.new('ShaderNodeTexImage'); x.image = img; s.t.links.new(x.outputs[0], pr.inputs['Base Color'])
        if alfa: s.t.links.new(x.outputs[1], pr.inputs['Alpha'])
    m2.use_backface_culling = False; o.data.materials.clear(); o.data.materials.append(m2)
O = bpy.data.objects.get
simple(O('Eyes'), .08, True, ACABADO.get('ojos'), iris=ACABADO.get('iris')); simple(O('Eyebrows'), .8, True, ACABADO.get('cejas')); simple(O('Eyelashes'), .8, True); simple(O('Hair'), .6, True, T['pelo'], 512)
if crin:
    m = bpy.data.materials.new('penacho'); s = N(m); pr = s.t.nodes['Principled BSDF']; pr.inputs['Roughness'].default_value = .7; m.use_backface_culling = False
    s.t.links.new(s.n('VertexColor', 0, layer_name='Color'), pr.inputs['Base Color']); crin.data.materials.clear(); crin.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/horneado.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/h1.png', (.7, -2.6, 1.3), (0, 0, 1.2), 700, 800, 55, 12)
    ver.render(OBRA + '/h2.png', (.35, -1.1, 1.78), (0, 0, 1.62), 600, 800, 55, 12)
