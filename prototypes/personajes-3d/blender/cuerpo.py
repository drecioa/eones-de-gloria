from taller import TALLER
import comun, bpy, glob, sys, os
bpy.ops.wm.read_factory_settings(use_empty=True)
S = comun.iniciar()
H, T, L = S('services.humanservice','HumanService'), S('services.targetservice','TargetService'), S('services.locationservice','LocationService')
D = TALLER + '/assets/deb/usr/share/makehuman/data/'
m = T.get_default_macro_info_dict()
m.update(gender=1.0, age=0.58, muscle=1.0, weight=0.62, proportions=0.95, height=0.62, race={'asian': 0, 'caucasian': 1, 'african': 0})
b = H.create_human(macro_detail_dict=m)
b.name = 'Cuerpo'
tr = L.get_mpfb_data('targets')
for n, w in {'nose/nose-greek-incr': .5, 'chin/chin-prominent-incr': .35, 'chin/chin-width-incr': .4, 'chin/chin-bones-incr': .5,
             'cheek/l-cheek-bones-incr': .5, 'cheek/r-cheek-bones-incr': .5, 'eyebrows/eyebrows-trans-down': .35,
             'neck/measure-neck-circ-incr': .3, 'head/head-rectangular': .3,
             **{f'arms/{l}-upperarm-shoulder-muscle-incr': .6 for l in 'lr'}, **{f'arms/{l}-upperarm-muscle-incr': .7 for l in 'lr'},
             **{f'arms/{l}-lowerarm-muscle-incr': .6 for l in 'lr'}, **{f'legs/{l}-upperleg-muscle-incr': .5 for l in 'lr'},
             **{f'legs/{l}-lowerleg-muscle-incr': .5 for l in 'lr'}}.items():
    T.load_target(b, f'{tr}/{n}.target.gz', weight=w)
rig = H.add_builtin_rig(b, 'game_engine')
H.set_character_skin(D + 'skins/young_caucasian_male/young_caucasian_male2.mhmat', b, skin_type='MAKESKIN')
for tipo, f in [('Eyes', 'eyes/high-poly/high-poly'), ('Eyebrows', 'eyebrows/eyebrow010/eyebrow010'), ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01'), ('Hair', 'hair/long01/long01')]:
    o = H.add_mhclo_asset(D + f + '.mhclo', b, asset_type=tipo, subdiv_levels=0)
    o.name = tipo
for o in bpy.data.objects: print(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '', [x.type for x in o.modifiers], [x.name for x in o.data.materials] if o.type == 'MESH' else '')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=TALLER + '/w/cuerpo.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(TALLER + '/w/c1.png', (0.9, -3.6, 1.3), (0, 0, .9))
    ver.render(TALLER + '/w/c2.png', (0.25, -.9, 1.72), (0, 0, 1.66), 700, 800, 60)
