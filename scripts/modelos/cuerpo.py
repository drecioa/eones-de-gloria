# Genera el cuerpo de cada personaje con MakeHuman.
from taller import TALLER, PERSONAJE, OBRA
import comun, bpy, glob, sys, os, math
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
        macro=dict(gender=0.0, age=0.47, muscle=0.62, weight=0.36, proportions=0.75, height=0.50, cupsize=0.30), piel='young_caucasian_female/young_caucasian_female', pelo=None,
        rasgos={'head/head-oval': .5, 'chin/chin-width-decr': .3, 'chin/chin-prominent-incr': .25, 'nose/nose-scale-horiz-decr': .3, 'eyes/l-eye-scale-incr': .3, 'eyes/r-eye-scale-incr': .3,
                'mouth/mouth-scale-horiz-decr': .2, 'cheek/l-cheek-bones-incr': .5, 'cheek/r-cheek-bones-incr': .5, 'eyebrows/eyebrows-angle-up': .3, 'neck/measure-neck-circ-decr': .3}),
    'thor': dict(
        macro=dict(gender=1.0, age=0.6, muscle=1.0, weight=0.75, proportions=0.85, height=0.72), piel='middleage_caucasian_male/middleage_caucasian_male', pelo='long01',
        rasgos={'chin/chin-width-incr': .5, 'head/head-rectangular': .4, 'eyebrows/eyebrows-trans-down': .4, 'neck/measure-neck-circ-incr': .6, **MUSCULO}),
    'anubis': dict(
        macro=dict(gender=1.0, age=0.52, muscle=1.0, weight=0.42, proportions=1.0, height=0.74), piel='young_african_male/young_african_male', pelo=None,
        rasgos={**MUSCULO, 'neck/measure-neck-circ-incr': .5, 'torso/torso-vshape-incr': .6, 'torso/torso-muscle-pectoral-incr': .5, 'torso/torso-muscle-dorsi-incr': .4, 'stomach/stomach-tone-incr': .7}),
    'samurai': dict(
        macro=dict(gender=1.0, age=0.6, muscle=0.8, weight=0.55, proportions=0.8, height=0.55), piel='middleage_asian_male/middleage_asian_male', pelo=None, raza='asian', rasgos={}),
    'cleopatra': dict(
        macro=dict(gender=0.0, age=0.50, muscle=0.52, weight=0.38, proportions=0.85, height=0.52, cupsize=0.42), piel='young_caucasian_female/young_caucasian_female', pelo=None,
        rasgos={'head/head-oval': .5, 'chin/chin-width-decr': .35, 'chin/chin-prominent-incr': .15, 'nose/nose-greek-incr': .3, 'nose/nose-scale-horiz-decr': .3, 'mouth/mouth-lowerlip-volume-incr': .4, 'mouth/mouth-upperlip-volume-incr': .4,
                **{p: w for l in 'lr' for p, w in ((f'eyes/{l}-eye-scale-incr', .35), (f'eyes/{l}-eye-corner2-up', .4), (f'cheek/{l}-cheek-bones-incr', .6))}, 'eyebrows/eyebrows-angle-up': .3, 'neck/measure-neck-circ-decr': .4}),
    'isis': dict(
        macro=dict(gender=0.0, age=0.53, muscle=0.52, weight=0.36, proportions=1.0, height=0.60, cupsize=0.62), piel='young_caucasian_female/young_caucasian_female', pelo=None,
        rasgos={'head/head-oval': .8, 'head/head-scale-horiz-decr': .85, 'head/head-scale-vert-decr': .7, 'head/head-scale-depth-decr': .7, 'chin/chin-width-decr': .2, 'nose/nose-scale-horiz-decr': .4, 'mouth/mouth-angles-up': .1, 'nose/nose-greek-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .5, 'mouth/mouth-upperlip-volume-incr': .5,
                **{p: w for l in 'lr' for p, w in ((f'eyes/{l}-eye-scale-incr', .35), (f'eyes/{l}-eye-corner2-up', .4), (f'cheek/{l}-cheek-volume-incr', .25))}, 'eyebrows/eyebrows-angle-up': .1, 'neck/measure-neck-circ-decr': .5}),
    'jaguar': dict(
        macro=dict(gender=1.0, age=0.52, muscle=1.0, weight=0.50, proportions=0.9, height=0.56), piel='young_asian_male/young_asian_male', pelo=None, raza='asian', rasgos=MUSCULO),
    'merlin': dict(
        macro=dict(gender=1.0, age=0.9, muscle=0.5, weight=0.45, proportions=0.7, height=0.66), piel='old_caucasian_male/old_caucasian_male', pelo='long01', rasgos={'nose/nose-greek-incr': .4}),
    'gengis': dict(
        macro=dict(gender=1.0, age=0.62, muscle=0.8, weight=0.72, proportions=0.7, height=0.56), piel='middleage_asian_male/middleage_asian_male', pelo=None, raza='asian', rasgos={'head/head-rectangular': .3}),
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
def gente(piel, pelo=None, edad=.58, musculo=.85, peso=.5, alto=.62, prop=.85, busto=.45, **rasgos):
    """Ficha corta: la piel dice la edad, la raza y el sexo; de los rasgos se dan solo los que lo distinguen."""
    e, raza, sexo = piel.split('_')[:3]; mujer = sexo == 'female'
    JUNTOS = {'pomulos': [f'cheek/{l}-cheek-bones-incr' for l in 'lr'], 'cejas': ['eyebrows/eyebrows-trans-down'], 'nariz': ['nose/nose-greek-incr'], 'menton': ['chin/chin-width-incr'], 'cuello': ['neck/measure-neck-circ-incr'], 'cuadrada': ['head/head-rectangular'], 'ovalada': ['head/head-oval', 'chin/chin-width-decr'], 'labios': ['mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-volume-incr'], 'ojos': [f'eyes/{l}-eye-scale-incr' for l in 'lr'], 'tripa': ['stomach/stomach-tone-decr'], 'ancha': ['nose/nose-width1-incr']}
    r = {t: w for k, w in rasgos.items() if k != 'fuerte' for t in JUNTOS[k]}
    return dict(macro=dict(gender=float(not mujer), age=edad, muscle=musculo, weight=peso, proportions=prop, height=alto, **({'cupsize': busto} if mujer else {})), raza=raza, pelo=pelo, rasgos={**r, **(MUSCULO if rasgos.get('fuerte') else {})}, piel=f'{e}_{raza}_{sexo}/{piel}')
YC, MC, OC, FC = 'young_caucasian_male', 'middleage_caucasian_male', 'old_caucasian_male', 'young_caucasian_female'
FICHAS.update(
    adriano=gente(MC, 'short02', .66, .8, .58, .62, nariz=.5, menton=.2),
    legionario=gente(YC, None, .54, .9, .55, .56, cuadrada=.3),
    cid=gente(MC, None, .64, .9, .66, .66, cuadrada=.3, cejas=.4), templario=gente(YC, None, .56, .9, .60, .68), jinete=gente('young_asian_male', None, .52, .75, .48, .46, .7, cuadrada=.2),
    odin=gente(OC, 'long01', .84, .95, .62, .74, .8, nariz=.4, cejas=.6, pomulos=.6), loki=gente(YC, 'long01', .54, .65, .32, .66, .95, pomulos=.8, ovalada=.5), ragnar=gente(MC, None, .60, 1, .62, .68, fuerte=1, cejas=.6, pomulos=.4),
    escudera=gente(FC, 'braid01', .55, .85, .50, .62, .9, .4, pomulos=.4, cejas=.3), amaterasu=gente('young_asian_female', None, .53, .5, .38, .60, 1, .4, ovalada=.5, labios=.3, ojos=.2),
    tomoe=gente('young_asian_female', 'ponytail01', .54, .75, .42, .58, .9, .35, pomulos=.3), musashi=gente('middleage_asian_male', None, .62, .9, .52, .60, .8, cejas=.6, cuadrada=.3), ninja=gente('young_asian_male', None, .53, .85, .38, .50, .85),
    viriato=gente(MC, 'short04', .60, .95, .52, .56, cejas=.5, nariz=.3, fuerte=1),
    cuauhtemoc=gente('young_asian_male', None, .52, 1, .46, .58, .9, fuerte=1, nariz=.7, pomulos=.5), moctezuma=gente('middleage_asian_male', None, .62, .8, .55, .56, nariz=.7, pomulos=.4), quetzalcoatl=gente('young_asian_male', None, .55, .95, .42, .74, 1, fuerte=1, nariz=.8, pomulos=.6),
    inmortal=gente('young_caucasian_male', None, .55, .8, .50, .62, nariz=.4, cejas=.4), guanyu=gente('middleage_asian_male', None, .64, .95, .72, .80, .85, cejas=.5, fuerte=1, cuadrada=.3), mulan=gente('young_asian_female', None, .52, .75, .42, .54, .9, .3, ovalada=.3, pomulos=.2),
    terracota=gente('middleage_asian_male', None, .60, .8, .60, .62, cuadrada=.4, pomulos=.3), gilgamesh=gente(MC, None, .60, 1, .72, .80, .95, fuerte=1, nariz=.6, cejas=.4, cuello=.6), boudica=gente(FC, None, .57, .85, .55, .70, .9, .55, cejas=.4, pomulos=.4, menton=.2),
    druida=gente('young_caucasian_female', None, .56, .45, .42, .56, .9, .4, ovalada=.4), morrigan=gente(FC, None, .56, .6, .34, .70, 1, .45, pomulos=.9, cejas=.5, ovalada=.4), bonny=gente(FC, None, .54, .7, .44, .56, .9, .5, pomulos=.3, labios=.3))
YA, MA, YAF, YAL = 'young_asian_male', 'middleage_asian_male', 'young_asian_female', 'young_african_male'
FICHAS.update(
    # Grecia, Roma, Egipto, España y la Horda
    mirmidon=gente(YC, None, .54, 1, .50, .64, fuerte=1, nariz=.4), arquero=gente(YAL, None, .52, .95, .40, .62, .95, fuerte=1, nariz=.3), trajano=gente(MC, 'short02', .64, .9, .58, .64, cuadrada=.5, nariz=.5, menton=.3), dama=gente(FC, None, .54, .5, .40, .60, 1, .45, ovalada=.4, labios=.4, pomulos=.2),
    pelayo=gente(MC, 'long01', .60, 1, .64, .68, fuerte=1, cejas=.6, cuadrada=.3), almogavar=gente(MC, None, .58, 1, .56, .62, fuerte=1, cejas=.6),
    batu=gente(MA, None, .58, .8, .66, .58, .8, cuadrada=.2), subotai=gente(MA, None, .74, .85, .56, .56, .8, pomulos=.5, cejas=.4), khutulun=gente(YAF, None, .54, .9, .56, .64, .9, .45, pomulos=.3, cejas=.3), chamana=gente(YAF, None, .60, .5, .42, .56, .9, .4, pomulos=.4),
    # aztecas, persas, chinos y Mesopotamia
    huitzilopochtli=gente(YA, None, .54, 1, .46, .74, 1, fuerte=1, nariz=.7, pomulos=.4), tezcatlipoca=gente(YA, None, .56, 1, .44, .72, 1, fuerte=1, nariz=.7, pomulos=.6), ciro=gente(MC, None, .60, .85, .54, .66, nariz=.6, cejas=.3), jerjes=gente(MC, None, .62, .85, .52, .80, .9, nariz=.7, cejas=.5, pomulos=.3),
    artemisia=gente(FC, None, .55, .75, .42, .62, 1, .45, nariz=.4, cejas=.3), rostam=gente(MC, None, .60, 1, .78, .80, .9, fuerte=1, cuello=.7, cejas=.5), anahita=gente(FC, None, .54, .55, .42, .66, 1, .55, ovalada=.4, labios=.4), suntzu=gente(MA, None, .62, .7, .48, .58, .85, pomulos=.3),
    nuwa=gente(YAF, None, .53, .5, .38, .66, 1, .45, ovalada=.6, labios=.4, ojos=.4), enkidu=gente(YC, None, .56, 1, .80, .78, .9, fuerte=1, cuello=.9, cejas=.6, cuadrada=.4, ancha=.4), hammurabi=gente(MC, None, .68, .85, .66, .64, nariz=.6, cejas=.4), enheduanna=gente(FC, None, .56, .5, .44, .58, .95, .5, nariz=.3, ojos=.3),
    marduk=gente(MC, None, .62, 1, .66, .82, .95, fuerte=1, nariz=.6, cejas=.5, cuello=.5),
    # celtas y piratas
    vercingetorix=gente(MC, 'long01', .60, 1, .66, .74, fuerte=1, cejas=.4, cuadrada=.3), cuchulainn=gente(YC, None, .53, 1, .44, .66, .95, fuerte=1, pomulos=.4), chingshih=gente(YAF, None, .57, .6, .46, .56, .9, .45, pomulos=.3, cejas=.4), drake=gente(MC, 'short04', .58, .75, .56, .60, nariz=.3),
    grace=gente(FC, None, .60, .8, .56, .64, .9, .55, cejas=.4, pomulos=.3, menton=.2), matasanos=gente(MC, None, .62, .8, .66, .58, .75, nariz=.4, tripa=.4),
    # cruzados y Alemania
    balduino=gente(YC, None, .54, .6, .38, .60), godofredo=gente(YC, None, .58, 1, .64, .76, cuadrada=.4, menton=.3), molay=gente(OC, 'long01', .88, .75, .54, .68, .8, nariz=.4, pomulos=.5, cejas=.4), ricardo=gente(YC, None, .58, 1, .66, .74, fuerte=1, cuadrada=.4, cejas=.3), hospitalario=gente(YC, 'short04', .54, .85, .54, .62),
    bismarck=gente(OC, None, .80, .85, .92, .74, .7, cuadrada=.7, cuello=.8, tripa=.6), federico=gente(MC, None, .78, .62, .24, .60, .85, nariz=.8, pomulos=.6), hildegarda=gente('middleage_caucasian_female', None, .66, .4, .55, .54, .85, .45),
    teutonico=gente(YC, None, .56, .95, .64, .72),
    # Bizancio y Rusia
    constantino=gente(MC, 'short02', .60, 1, .60, .68, fuerte=1, nariz=.7, menton=.5, cuadrada=.4), belisario=gente(MC, None, .58, .95, .56, .64, nariz=.4, cejas=.4), justiniano=gente(MC, 'short02', .64, .65, .64, .58, nariz=.4), teodora=gente(FC, None, .56, .5, .40, .54, .95, .45, ovalada=.4, ojos=.5, pomulos=.4),
    varego=gente(YC, 'long01', .58, 1, .72, .80, fuerte=1, cuadrada=.4, cejas=.4), ana=gente(FC, None, .55, .45, .42, .56, .95, .45, ovalada=.3), ivan=gente(OC, None, .74, .75, .48, .74, .85, nariz=.9, cejas=.8, pomulos=.6), nevski=gente(YC, 'long01', .56, .95, .56, .70, nariz=.3, pomulos=.3), pedro=gente(YC, 'long01', .58, .75, .50, .92, .8, ovalada=.2),
    catalina=gente('middleage_caucasian_female', None, .64, .45, .66, .56, .85, .6, ovalada=.2), rasputin=gente(MC, 'long01', .66, .7, .40, .74, .85, nariz=.6, cejas=.7, pomulos=.6, ojos=.5), ilia=gente(MC, None, .64, 1, .92, .82, .75, fuerte=1, cuello=1, cuadrada=.5, tripa=.4),
    # Estados Unidos
    lincoln=gente(MC, 'short01', .72, .65, .28, .96, .75, pomulos=1, nariz=.7, cejas=.5, ovalada=.3), grant=gente(MC, 'short01', .64, .75, .58, .56, cuadrada=.4), sherman=gente(MC, 'short04', .68, .75, .44, .66, pomulos=.6, cejas=.6, nariz=.4), tubman=gente('middleage_african_female', None, .62, .65, .56, .46, .75, .5, cejas=.3),
    brigada=gente(YC, 'short01', .56, .85, .54, .64, cejas=.3),
    # Francia e Inglaterra
    napoleon=gente(MC, 'short02', .60, .65, .66, .48, .75, nariz=.5, ovalada=.2), luis=gente(MC, None, .64, .6, .58, .60, nariz=.7), carlomagno=gente(OC, 'long01', .84, .95, .74, .84, .8, nariz=.4, cuadrada=.4, cejas=.4), richelieu=gente(OC, 'short04', .76, .5, .34, .60, .8, pomulos=.7, nariz=.7, ovalada=.4), dartagnan=gente(YC, 'long01', .55, .8, .46, .62, .9, nariz=.5, pomulos=.3),
    tudor=gente('middleage_caucasian_female', None, .64, .4, .34, .58, .9, .35, nariz=.6, pomulos=.6, ovalada=.4), enrique=gente(YC, None, .56, .95, .54, .68, nariz=.5, menton=.2), nelson=gente(MC, 'short04', .68, .6, .40, .52, .8, nariz=.5, pomulos=.3), wellington=gente(MC, 'short04', .62, .75, .46, .64, nariz=.9, pomulos=.4), nightingale=gente(FC, None, .56, .4, .38, .54, .9, .4, ovalada=.4),
    # otomanos y al-Ándalus
    soliman=gente(MC, None, .68, .7, .46, .70, nariz=.8, pomulos=.5), mehmed=gente(YC, None, .56, .85, .56, .62, nariz=.8, cejas=.4), jenizaro=gente(YC, None, .56, .95, .58, .68, cejas=.4, cuadrada=.3), barbarroja=gente(MC, None, .70, .9, .86, .60, .7, cejas=.6, cuello=.6, tripa=.4), derviche=gente(MC, None, .58, .6, .36, .62, .85, pomulos=.3),
    abderraman=gente(MC, None, .62, .75, .58, .58, nariz=.4), almanzor=gente(MC, None, .62, .95, .58, .66, nariz=.6, cejas=.6, cuadrada=.2), tariq=gente('middleage_african_male', None, .58, .95, .52, .68, .9, nariz=.6, fuerte=1), wallada=gente(FC, None, .54, .5, .42, .58, 1, .55, labios=.5, ojos=.4, ovalada=.3), averroes=gente(OC, None, .84, .5, .46, .58, .8, nariz=.6))
# Ramsés: faraón joven y muy musculado, de nariz recta y mandíbula marcada. El nemes va en su armadura.
FICHAS['ramses'] = gente(YC, None, .56, 1, .44, .66, 1, fuerte=1, nariz=.35, cejas=.7, pomulos=.45, menton=.3, labios=.25, cuadrada=.25)
FICHAS['ramses']['cejas'] = 'eyebrow012'; FICHAS['ramses']['rasgos'].update({'head/head-oval': .2, 'chin/chin-bones-incr': .5, 'head/head-fat-decr': .4, 'stomach/stomach-tone-incr': .7})
# Arquero: joven moreno, de hombros anchos, cintura estrecha y músculo seco. La melena va en su armadura.
FICHAS['arquero'] = gente(YC, None, .53, 1, .42, .62, 1, fuerte=1, nariz=.45, cejas=.5, pomulos=.4, menton=.2, labios=.35)
FICHAS['arquero']['cejas'] = 'eyebrow012'; FICHAS['arquero']['rasgos'].update({'head/head-oval': .35, 'chin/chin-bones-incr': .4, 'head/head-fat-decr': .4, 'stomach/stomach-tone-incr': .6})
# Momia: guardián enjuto y fibroso con la boca abierta en un rugido. «boca» es cuánto la abre; la mandíbula lleva hueso propio para morder.
FICHAS['momia'] = gente(MC, None, .58, 1, .46, .64, 1, fuerte=1, pomulos=1, cejas=1, cuadrada=.3, menton=.2)
FICHAS['momia']['boca'] = 1.45; FICHAS['momia']['rasgos'].update({'head/head-fat-decr': 1., 'torso/torso-vshape-incr': .9, 'torso/torso-muscle-dorsi-incr': .5, 'stomach/stomach-tone-incr': .6, 'eyebrows/eyebrows-angle-down': .6, **{f'expression/units/caucasian/{x}': w for x, w in (('mouth-upward-retraction', .6), ('nose-compression', .8))}, **{f'cheek/{l}-cheek-volume-decr': .8 for l in 'lr'}})
# Zeus: rey maduro y hercúleo, de hombros y brazos poderosos, nariz recta y ceño fruncido. La melena y la barba van en su armadura.
FICHAS['zeus'] = gente(OC, None, .64, 1, .60, .80, 1, fuerte=1, cuello=.6, cuadrada=.5, menton=.4, pomulos=.5, cejas=1, nariz=.5)
FICHAS['zeus']['cejas'] = 'eyebrow012'; FICHAS['zeus']['rasgos'].update({'eyebrows/eyebrows-angle-down': .7, 'head/head-age-incr': .3, 'head/head-fat-decr': .4, 'chin/chin-bones-incr': .4, 'nose/nose-hump-incr': .25, 'stomach/stomach-tone-incr': .6, 'torso/torso-vshape-incr': .5, 'torso/torso-muscle-dorsi-incr': .5, 'torso/torso-muscle-pectoral-incr': .5, 'torso/measure-hips-circ-decr': .5,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .9), ('upperarm-muscle-incr', .9), ('lowerarm-muscle-incr', .9))}, 'neck/measure-neck-height-incr': .5, 'head/head-scale-horiz-incr': .25, 'arms/measure-upperarm-length-incr': .35, 'arms/measure-lowerarm-length-incr': .35, 'torso/measure-shoulder-dist-decr': .4, **{x: w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', .3), (f'eyes/{l}-eye-bag-incr', .4))}})
# Atenea: atlética, de hombros firmes y cara seria. La melena va en su armadura.
FICHAS['atenea'] = gente(FC, None, .56, .95, .46, .66, .9, .50, pomulos=.6, labios=.3)
FICHAS['atenea']['cejas'] = 'eyebrow012'; FICHAS['atenea']['rasgos'].update({'head/head-oval': .5, 'head/head-scale-horiz-decr': .6, 'head/head-fat-decr': .5, 'forehead/forehead-temple-decr': .3, 'chin/chin-width-incr': .15, 'chin/chin-bones-incr': .5, 'chin/chin-prominent-incr': .3, 'nose/nose-scale-vert-incr': .35, 'nose/nose-scale-horiz-decr': .3, 'nose/nose-hump-incr': .15,
    'eyebrows/eyebrows-trans-down': .5, 'neck/measure-neck-circ-decr': .5, 'stomach/stomach-tone-incr': .4, 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-angles-up': .25, 'eyebrows/eyebrows-angle-up': .2,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .35), ('upperarm-muscle-incr', .35), ('lowerarm-muscle-incr', .4))}, **{f'{x}': w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', .3), (f'eyes/{l}-eye-trans-out', .5), (f'eyes/{l}-eye-scale-incr', .25))}})
# El káiser: hombre maduro y erguido, de mandíbula cuadrada, nariz recta y ceño fruncido. El bigote de guías vueltas va en su armadura.
FICHAS['guillermo'] = gente(MC, None, .64, .66, .50, .62, 1, cuadrada=.45, menton=.35, nariz=.35, cejas=.7, pomulos=.35)
FICHAS['guillermo']['cejas'] = 'eyebrow012'; FICHAS['guillermo']['rasgos'].update({'eyebrows/eyebrows-angle-down': .45, 'chin/chin-bones-incr': .4, 'head/head-fat-decr': .15, 'nose/nose-scale-vert-incr': .2, 'mouth/mouth-angles-down': .3, 'mouth/mouth-upperlip-volume-decr': .3, 'torso/torso-vshape-incr': .3, 'stomach/stomach-tone-incr': .4})
# Marine: joven, de mandíbula cuadrada, cejas espesas, cuello fuerte y hombros anchos.
FICHAS['marine'] = gente(YC, None, .53, 1, .52, .64, 1, fuerte=1, nariz=.25, cejas=.6, cuadrada=.6, menton=.45, cuello=.5, pomulos=.25)
FICHAS['marine']['cejas'] = 'eyebrow012'; FICHAS['marine']['rasgos'].update({'chin/chin-bones-incr': .4, 'chin/chin-width-incr': .25, 'head/head-fat-decr': .25, 'stomach/stomach-tone-incr': .5, 'eyebrows/eyebrows-angle-down': .35})
# Medusa: femme fatale. Alta y esbelta, de cintura estrecha y cadera marcada; cara ovalada, pómulos altos, labios llenos, ojos rasgados y cejas que caen hacia el ceño. La cabeza va rapada bajo las serpientes.
FICHAS['medusa'] = gente(FC, None, .52, .80, .44, .70, 1, .80, pomulos=.9, labios=.25)
FICHAS['medusa']['cejas'] = 'eyebrow003'; FICHAS['medusa']['rasgos'].update({'head/head-oval': .5, 'head/head-scale-horiz-decr': .5, 'head/head-scale-vert-decr': .5, 'head/head-fat-decr': .5, 'chin/chin-triangle': .2, 'chin/chin-width-decr': .2, 'chin/chin-bones-incr': .2,
    'nose/nose-scale-horiz-decr': .5, 'nose/nose-point-up': .25, 'nose/nose-width1-decr': .4, 'mouth/mouth-scale-horiz-incr': .6, 'mouth/mouth-cupidsbow-incr': .6, 'mouth/mouth-angles-up': .15, 'mouth/mouth-lowerlip-height-incr': .2,
    'eyebrows/eyebrows-trans-down': .3, 'eyebrows/eyebrows-angle-down': .5, 'neck/measure-neck-circ-decr': .6, 'neck/neck-scale-vert-incr': .7, 'torso/measure-shoulder-dist-decr': .8, 'torso/torso-scale-vert-decr': .8, 'torso/measure-napetowaist-dist-decr': .6, 'torso/measure-waist-circ-decr': .8, 'hip/hip-scale-horiz-incr': .4, 'breast/breast-trans-up': 1, 'torso/torso-scale-horiz-decr': .4, 'stomach/stomach-tone-incr': .4,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .2), ('upperarm-muscle-incr', .15), ('lowerarm-muscle-incr', .2))}, **{x: w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', .45), (f'cheek/{l}-cheek-trans-up', .3), (f'eyes/{l}-eye-corner2-up', 1.), (f'eyes/{l}-eye-corner1-down', .3), (f'eyes/{l}-eye-scale-incr', .9), (f'eyes/{l}-eye-trans-out', .6), (f'eyes/{l}-eye-height2-decr', .2))}})
# Artemisia: reina almirante. Atlética, de hombros firmes y cintura marcada; cara de mandíbula firme, nariz recta y cejas bajas. El recogido va en su armadura.
FICHAS['artemisia'] = gente(FC, None, .56, .90, .44, .64, .95, .55, pomulos=.6, labios=.3)
FICHAS['artemisia']['cejas'] = 'eyebrow012'; FICHAS['artemisia']['rasgos'].update({'head/head-oval': .5, 'head/head-scale-horiz-decr': .45, 'head/head-fat-decr': .5, 'chin/chin-width-incr': .1, 'chin/chin-bones-incr': .4, 'chin/chin-prominent-incr': .3, 'nose/nose-scale-vert-incr': .15, 'nose/nose-scale-horiz-decr': .35, 'nose/nose-hump-incr': .2,
    'eyebrows/eyebrows-trans-down': .35, 'eyebrows/eyebrows-angle-up': .2, 'neck/measure-neck-circ-decr': .4, 'stomach/stomach-tone-incr': .4, 'torso/measure-waist-circ-decr': .4, 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-angles-up': .25, 'mouth/mouth-cupidsbow-incr': .5, 'mouth/mouth-lowerlip-height-incr': .35,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .35), ('upperarm-muscle-incr', .35), ('lowerarm-muscle-incr', .4))}, **{x: w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', .3), (f'eyes/{l}-eye-trans-out', .4), (f'eyes/{l}-eye-scale-incr', .55))}})
# Ishtar: diosa del amor y de la guerra. Alta y de formas llenas, de hombros firmes, cintura estrecha y cadera marcada; cara ovalada, cejas fuertes, ojos rasgados y labios llenos. La melena va en su armadura.
FICHAS['ishtar'] = gente(FC, None, .53, .80, .45, .70, 1, .80, pomulos=.75, labios=.45)
FICHAS['ishtar']['cejas'] = 'eyebrow002'; FICHAS['ishtar']['rasgos'].update({'head/head-oval': .6, 'head/head-scale-horiz-incr': .1, 'head/head-scale-vert-incr': .15, 'head/head-fat-decr': .4, 'chin/chin-width-incr': .1, 'chin/chin-bones-incr': .3, 'chin/chin-prominent-incr': .2,
    'nose/nose-scale-horiz-decr': .45, 'nose/nose-width1-decr': .3, 'nose/nose-greek-incr': .2, 'mouth/mouth-scale-horiz-incr': .4, 'mouth/mouth-cupidsbow-incr': .6, 'mouth/mouth-angles-up': .5, 'mouth/mouth-lowerlip-height-incr': .3,
    'eyebrows/eyebrows-trans-up': .35, 'eyebrows/eyebrows-angle-up': .5, 'neck/measure-neck-circ-decr': .5, 'neck/neck-scale-vert-incr': .1, 'torso/measure-shoulder-dist-decr': .5, 'torso/torso-scale-vert-decr': .5, 'torso/measure-waist-circ-decr': .8, 'hip/hip-scale-horiz-incr': .4, 'breast/breast-trans-up': 1, 'stomach/stomach-tone-incr': .4,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .25), ('upperarm-muscle-incr', .25), ('lowerarm-muscle-incr', .3))}, **{x: w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', .35), (f'eyes/{l}-eye-corner2-up', .8), (f'eyes/{l}-eye-scale-incr', .8), (f'eyes/{l}-eye-height2-decr', .4), (f'eyes/{l}-eye-trans-out', .5))}})
# Dama de Elche: joven ibera de cara ovalada, cejas rectas y pobladas, ojos grandes y labios llenos. El pelo va en su armadura.
FICHAS['dama'] = gente(FC, None, .53, .45, .40, .62, 1, .50, labios=.6, pomulos=.35)
FICHAS['dama']['cejas'] = 'eyebrow012'; FICHAS['dama']['rasgos'].update({'head/head-oval': .8, 'head/head-scale-horiz-decr': .6, 'head/head-scale-vert-decr': .6, 'head/head-scale-depth-decr': .4, 'chin/chin-width-decr': .3, 'nose/nose-scale-horiz-decr': .6, 'nose/nose-width1-decr': .3, 'nose/nose-greek-incr': .2, 'eyebrows/eyebrows-trans-up': .5, 'eyebrows/eyebrows-angle-up': .2, 'neck/measure-neck-circ-decr': .5, 'neck/neck-scale-vert-incr': .6,
    **{x: w for l in 'lr' for x, w in ((f'eyes/{l}-eye-scale-incr', .7), (f'eyes/{l}-eye-corner2-up', .5), (f'cheek/{l}-cheek-volume-incr', .2))}})
# Leónidas: guerrero maduro, de brazos y hombros poderosos, nariz recta y mandíbula ancha. La melena y la barba van en su armadura.
FICHAS['leonidas'] = gente(MC, None, .58, 1, .56, .66, 1, fuerte=1, cuello=.7, cuadrada=.45, menton=.5, pomulos=.4, cejas=.9, nariz=.5)
FICHAS['leonidas']['cejas'] = 'eyebrow012'; FICHAS['leonidas']['rasgos'].update({'eyebrows/eyebrows-angle-down': .45, 'head/head-fat-decr': .5, 'chin/chin-bones-incr': .5, 'stomach/stomach-tone-incr': .6, 'torso/torso-vshape-incr': .5, 'torso/torso-muscle-dorsi-incr': .5, 'torso/torso-muscle-pectoral-incr': .5,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .9), ('upperarm-muscle-incr', .9), ('lowerarm-muscle-incr', .8))}, **{f'cheek/{l}-cheek-volume-decr': .3 for l in 'lr'}})
# Piquero de Tercio: soldado curtido de unos treinta años, moreno, de nariz recta y cejas pobladas. La melena, el bigote y la perilla van en su armadura.
FICHAS['tercio'] = gente(YC, None, .57, .95, .52, .63, .95, nariz=.45, cejas=.8, pomulos=.45, menton=.3, cuadrada=.2)
FICHAS['tercio']['cejas'] = 'eyebrow012'; FICHAS['tercio']['rasgos'].update({'head/head-oval': .2, 'head/head-fat-decr': .4, 'chin/chin-bones-incr': .4, 'eyebrows/eyebrows-angle-down': .35, **{f'cheek/{l}-cheek-volume-decr': .3 for l in 'lr'}})
# El arcabucero de Ceriñola: otro soldado del tercio, más enjuto y con sombra de barba.
FICHAS['arcabucero'] = {**FICHAS['tercio'], 'rasgos': {**FICHAS['tercio']['rasgos'], 'head/head-oval': .45, 'nose/nose-hump-incr': .4, 'chin/chin-width-decr': .25, 'head/head-fat-decr': .5}}
# Federico el Grande ya mayor: enjuto, de nariz grande y corva, boca fina y mejillas hundidas. Y su granadero, un veinteañero alto.
FICHAS['federico']['cejas'] = 'eyebrow012'; FICHAS['federico']['rasgos'].update({'nose/nose-curve-convex': .7, 'nose/nose-hump-incr': .6, 'nose/nose-scale-depth-incr': .5, 'nose/nose-scale-vert-incr': .5, 'nose/nose-point-down': .3, 'head/head-rectangular': .4, 'head/head-scale-vert-incr': .4, 'head/head-age-incr': .9, 'head/head-fat-decr': .8, 'chin/chin-bones-incr': .4, 'eyebrows/eyebrows-angle-down': .3, 'mouth/mouth-angles-down': .5, 'mouth/mouth-upperlip-volume-decr': .7, 'mouth/mouth-lowerlip-volume-decr': .4, **{f'cheek/{l}-cheek-volume-decr': .5 for l in 'lr'}})
FICHAS['granadero'] = gente(YC, None, .55, .80, .46, .68, .95, nariz=.4, cejas=.5, menton=.3, pomulos=.3)
FICHAS['granadero']['cejas'] = 'eyebrow012'
# El espartano de su muro: el mismo soldado, más joven y con otra cara.
# Gran Capitán: caballero maduro y fornido, de nariz recta y mirada severa. La melena va en su armadura.
FICHAS['capitan'] = gente(MC, None, .58, .95, .58, .66, .95, nariz=.35, cejas=.9, pomulos=.5, menton=.35, cuadrada=.25, cuello=.3)
FICHAS['capitan']['cejas'] = 'eyebrow012'; FICHAS['capitan']['rasgos'].update({'eyebrows/eyebrows-angle-down': .5, 'head/head-fat-decr': .45, 'chin/chin-bones-incr': .5, 'torso/torso-vshape-incr': .4, **{f'cheek/{l}-cheek-volume-decr': .35 for l in 'lr'}})
FICHAS['espartano'] = {**FICHAS['leonidas'], 'rasgos': {**FICHAS['leonidas']['rasgos'], 'nose/nose-hump-incr': .5, 'head/head-square': .2, 'chin/chin-width-decr': .3}}
# Hefesto: herrero ancho y macizo, de brazos enormes y ceño fruncido. La melena y la barba van en su armadura.
FICHAS['hefesto'] = gente(MC, None, .62, 1, .74, .62, .9, fuerte=1, cuello=1, cuadrada=.6, menton=.5, pomulos=.5, cejas=.8, ancha=.3)
FICHAS['hefesto']['cejas'] = 'eyebrow012'; FICHAS['hefesto']['rasgos'].update({'eyebrows/eyebrows-angle-down': .5, 'head/head-age-incr': .6, 'head/head-scale-horiz-decr': .3, 'head/head-fat-decr': .4, 'nose/nose-volume-incr': .4, 'nose/nose-hump-incr': .5, 'forehead/forehead-nubian-incr': .4, 'stomach/stomach-tone-incr': .5, 'torso/torso-scale-horiz-incr': .5, 'torso/torso-muscle-dorsi-incr': .7, 'torso/torso-muscle-pectoral-incr': .6,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', 1), ('upperarm-muscle-incr', 1), ('lowerarm-muscle-incr', 1), ('upperarm-fat-incr', .3))},
    **{f'{x}': w for l in 'lr' for x, w in ((f'eyes/{l}-eye-scale-incr', .35), (f'eyes/{l}-eye-bag-incr', .5), (f'cheek/{l}-cheek-volume-decr', .5), (f'cheek/{l}-cheek-inner-decr', .4))}})
# Isabel la Católica: reina madura de porte firme, mandíbula ancha, cejas pobladas y ceño serio; talle estrecho de corpiño. El pelo va en su armadura.
FICHAS['isabel'] = gente(FC, None, .60, .50, .46, .60, 1, .55, nariz=.25, labios=.15, cejas=.45)
FICHAS['isabel']['cejas'] = 'eyebrow012'; FICHAS['isabel']['rasgos'].update({'head/head-oval': .5, 'head/head-square': .25, 'head/head-scale-horiz-decr': .45, 'head/head-scale-vert-decr': .4, 'head/head-fat-decr': .2, 'chin/chin-width-incr': .1, 'chin/chin-prominent-incr': .2, 'nose/nose-scale-horiz-decr': .4, 'eyebrows/eyebrows-angle-down': .2, 'neck/measure-neck-circ-decr': .4, 'torso/measure-waist-circ-decr': .8,
    **{f'eyes/{l}-eye-scale-incr': .45 for l in 'lr'}})
# Druida: joven nórdica de cara ovalada, pómulos llenos, nariz recta y mirada serena. El pelo va en su armadura.
FICHAS['druida'] = gente(FC, None, .53, .45, .46, .60, 1, .45, labios=.6, pomulos=.35)
FICHAS['druida']['cejas'] = 'eyebrow012'; FICHAS['druida']['rasgos'].update({'head/head-oval': .6, 'head/head-scale-horiz-decr': .5, 'head/head-scale-vert-decr': .45, 'nose/nose-scale-horiz-decr': .5, 'nose/nose-scale-vert-decr': .35, 'chin/chin-width-decr': .35, 'chin/chin-height-decr': .3, 'eyebrows/eyebrows-angle-up': .8, 'eyebrows/eyebrows-trans-up': .5, 'neck/measure-neck-circ-decr': .5, 'torso/measure-waist-circ-decr': .6, **{x: w for l in 'lr' for x, w in ((f'eyes/{l}-eye-scale-incr', .6), (f'cheek/{l}-cheek-volume-incr', .2))}})
# Agustina de Aragón: joven recia y morena, de cejas pobladas, mandíbula firme y ceño fruncido. El pelo va en su armadura.
FICHAS['agustina'] = gente(FC, None, .56, .75, .56, .58, .9, .60, labios=.35, cejas=.7, pomulos=.35)
FICHAS['agustina']['cejas'] = 'eyebrow012'; FICHAS['agustina']['rasgos'].update({'head/head-oval': .3, 'head/head-square': .2, 'head/head-scale-horiz-decr': .3, 'eyebrows/eyebrows-angle-down': .6, 'nose/nose-scale-horiz-decr': .2, 'nose/nose-hump-incr': .15, 'chin/chin-bones-incr': .3, 'chin/chin-prominent-incr': .2, 'neck/measure-neck-circ-decr': .3, 'torso/measure-waist-circ-decr': .5, 'mouth/mouth-angles-down': .3,
    **{f'eyes/{l}-eye-scale-incr': .4 for l in 'lr'}})
# Rosie: obrera joven y recia, de mandíbula cuadrada, cejas arqueadas y labios pintados. El pelo y el pañuelo van en su armadura.
FICHAS['rosie'] = gente(FC, None, .55, .80, .56, .58, .9, .58, labios=.35, cejas=.5, pomulos=.35)
FICHAS['rosie']['cejas'] = 'eyebrow012'; FICHAS['rosie']['rasgos'].update({'head/head-oval': .2, 'head/head-square': .35, 'head/head-scale-horiz-decr': .25, 'eyebrows/eyebrows-angle-down': .45, 'nose/nose-scale-horiz-decr': .3, 'chin/chin-bones-incr': .35, 'chin/chin-width-incr': .2, 'chin/chin-prominent-incr': .2, 'torso/measure-waist-circ-decr': .5, 'torso/torso-scale-horiz-incr': .25,
    **{f'eyes/{l}-eye-scale-incr': .35 for l in 'lr'}})
# Don Quijote: hidalgo viejo, seco y alto, de cara larga y chupada, nariz aguileña y ojos desorbitados. La boca se abre para gritar. Las canas van en su armadura.
FICHAS['quijote'] = gente(OC, None, .84, .42, .08, .66, .8, pomulos=.9, nariz=.3, cejas=.5)
FICHAS['quijote'].update(cejas='eyebrow012', boca=1); FICHAS['quijote']['rasgos'].update({'head/head-oval': .5, 'head/head-scale-vert-incr': .4, 'head/head-scale-horiz-incr': .3, 'head/head-scale-depth-incr': .6, 'head/head-fat-decr': 1, 'head/head-age-incr': .8, 'nose/nose-hump-incr': 1, 'nose/nose-scale-depth-incr': .8, 'nose/nose-scale-vert-incr': .6, 'nose/nose-point-down': .3, 'nose/nose-scale-horiz-incr': .3, 'chin/chin-width-decr': .3, 'chin/chin-prominent-incr': .5, 'eyebrows/eyebrows-angle-down': .7, 'neck/measure-neck-circ-decr': .5, 'neck/neck-scale-vert-incr': .6,
    **{x: w for l in 'lr' for x, w in ((f'cheek/{l}-cheek-volume-decr', 1), (f'cheek/{l}-cheek-inner-decr', .6), (f'eyes/{l}-eye-scale-incr', .7), (f'eyes/{l}-eye-bag-incr', .8))}})
# Patton: militar maduro de cara cuadrada y ceño fruncido, ancho de hombros y de pecho. Las canas van en su armadura.
FICHAS['patton'] = gente(OC, None, .78, .85, .64, .68, .9, cuello=.7, cuadrada=.15, menton=.7, cejas=.9, nariz=.2, pomulos=.3)
FICHAS['patton']['cejas'] = 'eyebrow012'; FICHAS['patton']['rasgos'].update({'eyebrows/eyebrows-angle-down': .5, 'head/head-square': .4, 'head/head-scale-horiz-incr': .45, 'head/head-scale-vert-decr': .3, 'head/head-age-incr': 1, 'chin/chin-bones-incr': .5, 'torso/torso-vshape-incr': .5, 'torso/torso-scale-horiz-incr': .3, 'mouth/mouth-angles-down': .5, 'mouth/mouth-lowerlip-volume-decr': .5, 'mouth/mouth-upperlip-volume-decr': .6,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .6), ('upperarm-muscle-incr', .4))}, **{f'eyes/{l}-eye-bag-incr': .9 for l in 'lr'}})
# Hércules: el más fuerte de los griegos, de cuello, brazos y muslos enormes y cintura firme; joven, de cara cuadrada y cejas rectas. Los rizos y la barba van en su armadura.
FICHAS['hercules'] = gente(YC, None, .56, 1, .70, .80, 1, fuerte=1, cuello=1, cuadrada=.5, menton=.6, pomulos=.4, cejas=1, nariz=.5)
FICHAS['hercules']['cejas'] = 'eyebrow012'; FICHAS['hercules']['rasgos'].update({'eyebrows/eyebrows-angle-down': .4, 'head/head-fat-decr': .4, 'chin/chin-bones-incr': .5, 'nose/nose-hump-incr': .3, 'head/head-scale-horiz-incr': .55, 'head/head-scale-vert-incr': .25, 'head/head-scale-depth-incr': .5, 'neck/measure-neck-height-incr': .8, 'stomach/stomach-tone-incr': .8, 'torso/measure-waist-circ-incr': .5, 'torso/measure-frontchest-dist-incr': .4, 'torso/torso-muscle-dorsi-incr': .5, 'torso/torso-muscle-pectoral-incr': .2, 'torso/measure-shoulder-dist-decr': .9, 'arms/measure-upperarm-length-incr': .35, 'arms/measure-lowerarm-length-incr': .35,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', 1), ('upperarm-muscle-incr', 1), ('lowerarm-muscle-incr', 1))}, **{f'legs/{l}-{x}': w for l in 'lr' for x, w in (('upperleg-muscle-incr', 1), ('lowerleg-muscle-incr', 1))}, **{f'cheek/{l}-cheek-volume-decr': .3 for l in 'lr'}})
# Eisenhower: general maduro y enjuto, de frente despejada, orejas grandes y media sonrisa. Las canas van en su armadura.
FICHAS['eisenhower'] = gente(OC, None, .72, .62, .50, .64, .9, pomulos=.35, menton=.3, nariz=.1)
FICHAS['eisenhower']['cejas'] = 'eyebrow012'; FICHAS['eisenhower']['rasgos'].update({'head/head-round': .3, 'head/head-scale-horiz-incr': .5, 'head/head-age-incr': .5, 'head/head-fat-decr': .2, 'chin/chin-bones-incr': .3, 'mouth/mouth-angles-up': 1, 'mouth/mouth-scale-horiz-incr': .7, 'mouth/mouth-upperlip-volume-decr': .6, 'mouth/mouth-lowerlip-volume-decr': .3, 'nose/nose-volume-incr': .25, 'eyebrows/eyebrows-trans-up': .25, 'torso/torso-vshape-incr': .3,
    **{x: w for l in 'lr' for x, w in ((f'ears/{l}-ear-scale-incr', .35), (f'ears/{l}-ear-wing-incr', .5), (f'cheek/{l}-cheek-volume-decr', .2), (f'eyes/{l}-eye-bag-incr', .5))}})
# MacArthur: general maduro, alto y seco, de cara larga, nariz fuerte, mejillas hundidas y boca seria. Las canas van en su armadura.
FICHAS['macarthur'] = gente(OC, None, .76, .66, .46, .68, .9, cuadrada=.2, menton=.35, nariz=.45, pomulos=.45)
FICHAS['macarthur']['cejas'] = 'eyebrow012'; FICHAS['macarthur']['rasgos'].update({'head/head-age-incr': .8, 'head/head-fat-decr': .6, 'head/head-scale-vert-incr': .3, 'chin/chin-bones-incr': .5, 'mouth/mouth-angles-down': .7, 'mouth/mouth-scale-horiz-incr': .4, 'mouth/mouth-upperlip-volume-decr': .7, 'mouth/mouth-lowerlip-volume-decr': .5, 'torso/torso-vshape-incr': .3,
    **{x: w for l in 'lr' for x, w in ((f'ears/{l}-ear-scale-incr', .3), (f'cheek/{l}-cheek-volume-decr', .6), (f'cheek/{l}-cheek-inner-decr', .4), (f'eyes/{l}-eye-bag-incr', .6), (f'arms/{l}-lowerarm-muscle-incr', .4))}})
# Blas de Lezo: marino curtido, de cara angulosa, mandíbula ancha y ceño. El brazo izquierdo, que lleva desnudo, es fuerte. La peluca va en su armadura.
FICHAS['lezo'] = gente(MC, None, .68, .90, .52, .62, .9, cuadrada=.35, menton=.45, cejas=.8, nariz=.4, pomulos=.6)
FICHAS['lezo']['cejas'] = 'eyebrow012'; FICHAS['lezo']['rasgos'].update({'eyebrows/eyebrows-angle-down': .5, 'head/head-fat-decr': .6, 'head/head-age-incr': .5, 'chin/chin-bones-incr': .5, 'torso/torso-vshape-incr': .5, 'mouth/mouth-angles-down': .5, 'mouth/mouth-upperlip-volume-decr': .4,
    **{f'arms/{l}-{x}': w for l in 'lr' for x, w in (('upperarm-shoulder-muscle-incr', .4), ('upperarm-muscle-incr', .4), ('lowerarm-muscle-incr', .6))}, **{f'cheek/{l}-cheek-volume-decr': .5 for l in 'lr'}})
# Barón Rojo: aviador joven y atlético, de mandíbula cuadrada, pómulos altos y cejas rectas. El flequillo rubio va en su armadura.
FICHAS['baronrojo'] = gente(YC, None, .53, .85, .50, .64, .95, cuadrada=.4, menton=.45, cejas=.6, pomulos=.4, nariz=.35)
FICHAS['baronrojo']['cejas'] = 'eyebrow012'; FICHAS['baronrojo']['rasgos'].update({'eyebrows/eyebrows-angle-down': .35, 'head/head-fat-decr': .3, 'chin/chin-bones-incr': .4, 'torso/torso-vshape-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .15, 'arms/l-upperarm-shoulder-muscle-incr': .5, 'arms/r-upperarm-shoulder-muscle-incr': .5})
# Bismarck: canciller viejo y corpulento, de cara cuadrada, papada y ceño muy fruncido. El bigote y las canas van en su armadura.
FICHAS['bismarck'] = gente(OC, None, .76, .78, .80, .70, .85, cuadrada=.45, cuello=.9, menton=.4, cejas=1, nariz=.1)
FICHAS['bismarck']['cejas'] = 'eyebrow012'; FICHAS['bismarck']['rasgos'].update({'eyebrows/eyebrows-angle-down': .8, 'head/head-square': .4, 'head/head-scale-horiz-incr': .5, 'head/head-age-incr': .7, 'head/head-fat-incr': .3, 'chin/chin-bones-incr': .3, 'mouth/mouth-angles-down': .8, 'nose/nose-volume-incr': .35, 'nose/nose-scale-horiz-incr': .3, 'torso/torso-scale-horiz-incr': .3, 'torso/torso-vshape-incr': .3,
    **{x: w for l in 'lr' for x, w in ((f'eyes/{l}-eye-bag-incr', .8), (f'cheek/{l}-cheek-volume-incr', .3), (f'arms/{l}-upperarm-shoulder-muscle-incr', .4), (f'arms/{l}-upperarm-muscle-incr', .3))}})
ESCULPIDOS = {'hercules': 2.2, 'zeus': 1.4, 'anubis': 1.4, 'arquero': 1.3, 'ramses': 1.4, 'hefesto': 1.5, 'momia': 1.3, 'leonidas': 1.4, 'espartano': 1.4}  # los que enseñan el torso desnudo, que MakeHuman deja liso, y cuánto se marca
def esculpir(b, rig):
    """Marca los músculos del torso y los hombros, y reparte los pesos de la axila para que al levantar el brazo el costado no se abra como un ala."""
    import numpy as np
    n = len(b.data.vertices); h = lambda x: np.array(rig.matrix_world @ rig.data.bones[x].head_local)
    mezcla = b.shape_key_add(name='mezcla', from_mix=True); P = np.empty(n * 3); mezcla.data.foreach_get('co', P); P = P.reshape(-1, 3); b.shape_key_remove(mezcla)
    me = b.data.copy(); b2 = bpy.data.objects.new('t', me); b2.shape_key_clear(); me.vertices.foreach_set('co', P.ravel()); me.update(); N = np.empty(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    W = {g.name: np.zeros(n) for g in b.vertex_groups}; nom = [g.name for g in b.vertex_groups]
    for v in b.data.vertices:
        for g in v.groups: W[nom[g.group]][v.index] = g.weight
    pez = [P[list({i for c in b.data.polygons if 'nipple' in b.data.materials[c.material_index].name for i in c.vertices if P[i, 0] * s > 0})].mean(0) for s in (1, -1)]
    X, Y, Z = abs(P[:, 0]), P[:, 1], P[:, 2]; px, pz = abs(pez[0][0]), pez[0][2]; hom, codo = h('upperarm_l'), h('lowerarm_l'); zo = h('spine_01')[2] - .02; cu = h('neck_01')[2]
    paso = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); g = lambda x, c, a: np.exp(-((x - c) / a) ** 2)
    brazo = W['upperarm_l'] + W['upperarm_r'] + W['lowerarm_l'] + W['lowerarm_r'] + W['hand_l'] + W['hand_r']; tronco = np.clip(1 - brazo * 1.6, 0, 1); fr, es = paso(.05, .5, -N[:, 1]), paso(.05, .5, N[:, 1])
    # delante: pectorales de borde bajo marcado, costillas, abdominales en tres filas y oblicuos
    bajo = pz - .040 + .10 * np.maximum(0, X - px)
    d = (.016 + .008 * paso(bajo + .02, bajo + .10, Z)) * paso(bajo - .012, bajo + .022, Z) * (1 - paso(pz + .09, hom[2] + .02, Z)) * paso(.002, .032, X) * (1 - paso(hom[0] * .86, hom[0] * 1.05, X)) * fr * np.clip(1.25 - brazo, 0, 1)
    d -= .004 * g(Z, bajo - .022, .016) * paso(.0, .03, X) * (1 - paso(px, px + .06, X)) * fr * tronco
    alto_ab = (bajo - .045 - zo) / 3
    for i in range(3): d += .019 * g(X, .042, .026) * g(Z, zo + alto_ab * (i + .5), alto_ab * .29) * fr * tronco
    recto = paso(zo - .06, zo, Z) * (1 - paso(pz - .06, pz - .02, Z))
    d -= .008 * g(X, 0, .014) * recto * fr * tronco; d -= .010 * g(X, .090, .016) * recto * fr * tronco
    for i in range(3): d += .006 * g(Z - .5 * (X - .12), pz - .085 - .042 * i, .013) * g(X, .135, .035) * tronco * paso(-.4, .3, -N[:, 1])
    # detrás: surco de la columna, dorsales, omóplatos y riñones
    d -= .010 * g(X, 0, .016) * paso(zo - .04, zo + .04, Z) * (1 - paso(cu - .10, cu - .03, Z)) * es * tronco; d += .009 * g(X, .042, .022) * paso(zo - .05, zo + .03, Z) * (1 - paso(pz - .02, pz + .10, Z)) * es * tronco
    d += .012 * g(X, .125, .050) * g(Z, pz - .02, .075) * es * tronco; d += .009 * g(X, .110, .040) * g(Z, pz + .12, .045) * es * tronco; d -= .006 * g(Z - .35 * (X - .1), pz + .055, .014) * g(X, .11, .05) * es * tronco
    # hombro y brazo: deltoides con su surco, bíceps y tríceps
    e = codo - hom; L = np.linalg.norm(e); e /= L; Q = P.copy(); Q[:, 0] = X; r = Q - hom; t = r @ e / L; M = N.copy(); M[:, 0] *= np.sign(P[:, 0]); fuera = np.array([.72, 0, .69]); fuera -= e * (fuera @ e); fuera /= np.linalg.norm(fuera)
    sup = np.clip(W['upperarm_l'] + W['upperarm_r'], 0, 1); d += .015 * g(t, .30, .17) * paso(-.35, .5, M @ fuera) * sup; d -= .007 * g(t, .50, .055) * paso(-.2, .5, M @ fuera) * sup
    d += .012 * g(t, .62, .17) * paso(.1, .8, -M[:, 1]) * sup; d += .010 * g(t, .55, .20) * paso(.1, .8, M[:, 1]) * sup
    D = N * d[:, None] * ESCULPIDOS[PERSONAJE]
    # contorno: el trapecio baja en cuesta del cuello al hombro y el costado cae en uve hasta la cintura
    xs = np.linspace(.085, hom[0] * 1.05, 10); arriba = (W['body'] > 0) & (W['head'] < .05) & (Z > hom[2] - .02) & (Z < cu + .03) & (abs(N[:, 2]) > .2); alto = np.array([Z[arriba & (abs(X - x) < .014)].max() for x in xs])
    sube = np.maximum(0, alto[0] + (alto[-1] - alto[0]) * (xs - xs[0]) / (xs[-1] - xs[0]) - .006 - alto); D[:, 2] += np.interp(X, xs, sube, 0, 0) * paso(hom[2] - .03, hom[2] + .03, Z) * paso(-.1, .6, N[:, 2])
    lado = paso(.3, .9, abs(N[:, 0])) * tronco; D[:, 0] += np.sign(P[:, 0]) * lado * (.022 * g(Z, pz - .10, .075) - .010 * g(Z, zo + .02, .055))
    k = b.shape_key_add(name='musculos', from_mix=False); c = np.empty(n * 3); k.data.foreach_get('co', c); k.data.foreach_set('co', c + D.ravel()); k.value = 1
    # axila: el costado sigue a la columna, no al brazo, y el paso de uno a otro es gradual
    v = np.array([x.vertices[:] for x in b.data.edges]); gr = np.maximum(np.bincount(v.ravel(), minlength=n), 1); zona = paso(.42, .30, t) * (Z > pz - .15) * (Z < hom[2] + .10) * (X < codo[0]) * (Z < cu + .02)
    for l, s in (('l', 1), ('r', -1)):
        lado = P[:, 0] * s > 0; costado = (1 - paso(hom[0] * .80, hom[0] * 1.02, X)) * (1 - paso(hom[2] - .10, hom[2] - .02, Z)) * lado
        for q, f in (('upperarm_' + l, .85), ('clavicle_' + l, .5)): m = W[q] * costado * f; W[q] = W[q] - m; W['spine_03'] = W['spine_03'] + m
    TOCA = ['spine_02', 'spine_03', 'neck_01', *[f'{q}_{l}' for q in ('clavicle', 'upperarm') for l in 'lr']]
    for _ in range(6):
        for q in TOCA: w = W[q]; m = (np.bincount(v[:, 0], w[v[:, 1]], n) + np.bincount(v[:, 1], w[v[:, 0]], n)) / gr; W[q] = w + (m - w) * .5 * zona
    for q in TOCA:
        gq = b.vertex_groups[q]
        for i in np.nonzero((zona > 0) | (W['spine_03'] > 0))[0]: gq.add([int(i)], float(W[q][i]), 'REPLACE')
    bpy.data.objects.remove(b2); bpy.data.meshes.remove(me)
def articular(b, rig, abre):
    """Abre la boca y le pone hueso a la mandíbula: cada punto la sigue tanto como lo mueve el gesto de abrirla."""
    import numpy as np
    from mathutils import Matrix
    mix = b.shape_key_add(name='mezcla', from_mix=True); C = np.empty(len(b.data.vertices) * 3); mix.data.foreach_get('co', C); C = C.reshape(-1, 3); b.shape_key_remove(mix)  # la cara ya con sus rasgos: la bisagra va en ella. La momia sigue con la del maniquí, que es con la que se ajustó su gesto
    T.load_target(b, f'{tr}/expression/units/caucasian/mouth-open.target.gz', weight=0, name='boca'); k = b.data.shape_keys.key_blocks; k['boca'].slider_max = 2; k['boca'].value = abre; n = len(b.data.vertices)
    A, B = np.empty(n * 3), np.empty(n * 3); k['boca'].data.foreach_get('co', A); k['boca'].relative_key.data.foreach_get('co', B); D = (A - B).reshape(-1, 3); P = B.reshape(-1, 3) if PERSONAJE == 'momia' else C; d = np.linalg.norm(D, axis=1)
    ojo = P[[v.index for v in b.data.vertices if any(b.vertex_groups[g.group].name == 'helper-l-eye' for g in v.groups)]].mean(0); eje = np.array((0, ojo[1] + .075, ojo[2] - .035))  # la bisagra, delante de la oreja
    r = np.linalg.norm((P - eje)[:, 1:], axis=1); ang = d / np.maximum(r, .02); w = np.clip(ang / np.percentile(ang[d > d.max() * .8], 50), 0, 1); w[d < 1e-5] = 0
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); inv = rig.matrix_world.inverted(); e = rig.data.edit_bones.new('mandibula')
    e.head = inv @ (b.matrix_world @ Matrix.Translation(eje.tolist()).translation); e.tail = inv @ (b.matrix_world @ Matrix.Translation((eje + (0, -.09, -.06)).tolist()).translation); e.parent = rig.data.edit_bones['head']; bpy.ops.object.mode_set(mode='OBJECT')
    g = b.vertex_groups.new(name='mandibula'); cab = b.vertex_groups['head']
    for i in np.nonzero(w > .02)[0].tolist():
        resto = [(x, x.weight) for x in b.data.vertices[i].groups if b.vertex_groups[x.group].name in rig.data.bones]
        for x, q in resto: x.weight = q * (1 - w[i])
        g.add([i], float(w[i]), 'REPLACE')
    print('mandibula', int((w > .02).sum()), 'grados', math.degrees(float(np.percentile(ang[d > d.max() * .8], 50))))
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
if 'boca' in F: articular(b, rig, F['boca'])
for tipo, f in [('Eyes', 'eyes/high-poly/high-poly'), ('Eyebrows', 'eyebrows/{0}/{0}'.format(F.get('cejas', 'eyebrow010'))), ('Eyelashes', 'eyelashes/eyelashes01/eyelashes01'), *([('Hair', f"hair/{F['pelo']}/{F['pelo']}")] if F['pelo'] else [])]:
    o = H.add_mhclo_asset(D + f + '.mhclo', b, asset_type=tipo, subdiv_levels=0)
    o.name = tipo
if PERSONAJE in ESCULPIDOS: esculpir(b, rig)
for o in bpy.data.objects: print(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '', [x.type for x in o.modifiers], [x.name for x in o.data.materials] if o.type == 'MESH' else '')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/cuerpo.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/c1.png', (0.9, -3.6, 1.3), (0, 0, .9))
    ver.render(OBRA + '/c2.png', (0.25, -.9, 1.72), (0, 0, 1.66), 700, 800, 60)
