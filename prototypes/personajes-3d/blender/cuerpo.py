# Genera el cuerpo de cada personaje con MakeHuman.
from taller import TALLER, PERSONAJE, OBRA
import comun, bpy, glob, sys, os
bpy.ops.wm.read_factory_settings(use_empty=True)
S = comun.iniciar()
H, T, L = S('services.humanservice','HumanService'), S('services.targetservice','TargetService'), S('services.locationservice','LocationService')
D = TALLER + '/assets/deb/usr/share/makehuman/data/'
MUSCULO = {f'{p}-{q}': w for p, q, w in [(f'arms/{l}', x, y) for l in 'lr' for x, y in (('upperarm-shoulder-muscle-incr', .5), ('upperarm-muscle-incr', .6), ('lowerarm-muscle-incr', .5))] + [(f'legs/{l}', x, .4) for l in 'lr' for x in ('upperleg-muscle-incr', 'lowerleg-muscle-incr')]}
FICHAS = {
    'aquiles': dict(
        macro=dict(gender=1.0, age=0.58, muscle=1.0, weight=0.62, proportions=0.95, height=0.62), piel='young_caucasian_male/young_caucasian_male2', pelo='long01',
        rasgos={'nose/nose-greek-incr': .5, 'chin/chin-prominent-incr': .35, 'chin/chin-width-incr': .4, 'chin/chin-bones-incr': .5,
                'cheek/l-cheek-bones-incr': .5, 'cheek/r-cheek-bones-incr': .5, 'eyebrows/eyebrows-trans-down': .35,
                'neck/measure-neck-circ-incr': .3, 'head/head-rectangular': .3,
                **{f'arms/{l}-upperarm-shoulder-muscle-incr': .6 for l in 'lr'}, **{f'arms/{l}-upperarm-muscle-incr': .7 for l in 'lr'},
                **{f'arms/{l}-lowerarm-muscle-incr': .6 for l in 'lr'}, **{f'legs/{l}-upperleg-muscle-incr': .5 for l in 'lr'},
                **{f'legs/{l}-lowerleg-muscle-incr': .5 for l in 'lr'}}),
    'juana': dict(
        macro=dict(gender=0.0, age=0.56, muscle=0.75, weight=0.42, proportions=0.9, height=0.62, cupsize=0.35), piel='young_caucasian_female/young_caucasian_female', pelo='bob02',
        rasgos={'eyebrows/eyebrows-trans-down': .3, 'cheek/l-cheek-bones-incr': .3, 'cheek/r-cheek-bones-incr': .3}),
    'thor': dict(
        macro=dict(gender=1.0, age=0.6, muscle=1.0, weight=0.75, proportions=0.85, height=0.72), piel='middleage_caucasian_male/middleage_caucasian_male', pelo='long01',
        rasgos={'chin/chin-width-incr': .5, 'head/head-rectangular': .4, 'eyebrows/eyebrows-trans-down': .4, 'neck/measure-neck-circ-incr': .6, **MUSCULO}),
    'anubis': dict(
        macro=dict(gender=1.0, age=0.55, muscle=1.0, weight=0.45, proportions=1.0, height=0.75), piel='young_african_male/young_african_male', pelo=None, rasgos=MUSCULO),
    'samurai': dict(
        macro=dict(gender=1.0, age=0.6, muscle=0.8, weight=0.55, proportions=0.8, height=0.55), piel='middleage_asian_male/middleage_asian_male', pelo=None, raza='asian', rasgos={}),
    'cleopatra': dict(
        macro=dict(gender=0.0, age=0.55, muscle=0.55, weight=0.42, proportions=1.0, height=0.60, cupsize=0.5), piel='young_caucasian_female/young_caucasian_female', pelo=None,
        rasgos={'nose/nose-greek-incr': .2, 'nose/nose-scale-horiz-decr': .35, 'chin/chin-width-decr': .5, 'chin/chin-height-decr': .3, 'chin/chin-jaw-drop-decr': .2, 'head/head-oval': .5, 'head/head-age-decr': .3,
                'mouth/mouth-lowerlip-volume-incr': .5, 'mouth/mouth-upperlip-volume-incr': .5, 'mouth/mouth-scale-horiz-decr': .15, **{f'eyes/{l}-eye-scale-incr': .45 for l in 'lr'}, **{f'eyes/{l}-eye-corner2-up': .4 for l in 'lr'}}),
    'jaguar': dict(
        macro=dict(gender=1.0, age=0.52, muscle=1.0, weight=0.50, proportions=0.9, height=0.56), piel='young_asian_male/young_asian_male', pelo=None, raza='asian', rasgos=MUSCULO),
    'merlin': dict(
        macro=dict(gender=1.0, age=0.9, muscle=0.5, weight=0.45, proportions=0.7, height=0.66), piel='old_caucasian_male/old_caucasian_male', pelo='long01', rasgos={'nose/nose-greek-incr': .4}),
    'medusa': dict(
        macro=dict(gender=0.0, age=0.55, muscle=0.7, weight=0.42, proportions=1.0, height=0.66, cupsize=0.6), piel='young_caucasian_female/young_caucasian_female', pelo=None,
        rasgos={'cheek/l-cheek-bones-incr': .6, 'cheek/r-cheek-bones-incr': .6, 'eyebrows/eyebrows-trans-down': .5}),
    'gengis': dict(
        macro=dict(gender=1.0, age=0.62, muscle=0.8, weight=0.72, proportions=0.7, height=0.56), piel='middleage_asian_male/middleage_asian_male', pelo=None, raza='asian', rasgos={'head/head-rectangular': .3}),
    'zeus': dict(
        macro=dict(gender=1.0, age=0.78, muscle=1.0, weight=0.62, proportions=0.9, height=0.72), piel='old_caucasian_male/old_caucasian_male', pelo='long01',
        rasgos={'nose/nose-greek-incr': .4, 'head/head-rectangular': .3, 'eyebrows/eyebrows-trans-down': .3, **MUSCULO}),
    'cesar': dict(
        macro=dict(gender=1.0, age=0.6, muscle=0.85, weight=0.5, proportions=0.9, height=0.62), piel='middleage_caucasian_male/middleage_caucasian_male', pelo='short02',
        rasgos={'nose/nose-greek-incr': .6, 'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4, 'chin/chin-prominent-incr': .3}),
    'arturo': dict(
        macro=dict(gender=1.0, age=0.58, muscle=0.85, weight=0.6, proportions=0.9, height=0.68), piel='young_caucasian_male/young_caucasian_male2', pelo='long01',
        rasgos={'chin/chin-width-incr': .3, 'eyebrows/eyebrows-trans-down': .2}),
    'valquiria': dict(
        macro=dict(gender=0.0, age=0.54, muscle=0.75, weight=0.42, proportions=1.0, height=0.68, cupsize=0.45), piel='young_caucasian_female/young_caucasian_female', pelo='long01',
        rasgos={'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .3}),
    'barbanegra': dict(
        macro=dict(gender=1.0, age=0.64, muscle=0.8, weight=0.85, proportions=0.7, height=0.7), piel='middleage_caucasian_male/middleage_caucasian_male', pelo='long01',
        rasgos={'head/head-rectangular': .4, 'eyebrows/eyebrows-trans-down': .6, 'neck/measure-neck-circ-incr': .5}),
    'wukong': dict(
        macro=dict(gender=1.0, age=0.52, muscle=0.85, weight=0.4, proportions=0.8, height=0.48), piel='young_asian_male/young_asian_male', pelo=None, raza='asian',
        rasgos={'nose/nose-scale-vert-decr': .8, 'nose/nose-width1-incr': .8, 'mouth/mouth-scale-horiz-incr': .6, 'eyebrows/eyebrows-trans-down': .3}),
}
F = FICHAS[PERSONAJE]
m = T.get_default_macro_info_dict()
m.update(F['macro'], race={r: float(r == F.get('raza', 'caucasian')) for r in ('asian', 'caucasian', 'african')})
b = H.create_human(macro_detail_dict=m)
b.name = 'Cuerpo'
tr = L.get_mpfb_data('targets')
for n, w in F['rasgos'].items():
    T.load_target(b, f'{tr}/{n}.target.gz', weight=w)
rig = H.add_builtin_rig(b, 'game_engine')
H.set_character_skin(D + f"skins/{F['piel']}.mhmat", b, skin_type='MAKESKIN')
for tipo, f in [('Eyes', 'eyes/high-poly/high-poly'), ('Eyebrows', 'eyebrows/eyebrow010/eyebrow010'), ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01'), *([('Hair', f"hair/{F['pelo']}/{F['pelo']}")] if F['pelo'] else [])]:
    o = H.add_mhclo_asset(D + f + '.mhclo', b, asset_type=tipo, subdiv_levels=0)
    o.name = tipo
for o in bpy.data.objects: print(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '', [x.type for x in o.modifiers], [x.name for x in o.data.materials] if o.type == 'MESH' else '')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/cuerpo.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/c1.png', (0.9, -3.6, 1.3), (0, 0, .9))
    ver.render(OBRA + '/c2.png', (0.25, -.9, 1.72), (0, 0, 1.66), 700, 800, 60)
