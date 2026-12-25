# Viste a Hefesto: mandil de cuero, vendas, muñequeras de hierro, gorro de artesano, barba y martillo de forja al rojo.
from ropero import *
material('ascua', 'laca', (1, .16, .02), (1, .46, .08)); ACABADO['pelo'] = (.42, .22, .13); ACABADO['piel'] = dict(valor=.74, sat=1.25)
prenda('calzon', 'pardo', ZR - .05, ZC + .08, .010); faldon('falda', 'pardo', ZT, ZR + .10, .075, 14, .014, .014)
o = prenda('mandil', 'cuero_c', ZT - .04, ZH - .05, .020, -.04, (.13, .10), 10, None, 'cobre'); sup = superficie('mandil')[0]
colgante('mandil_b', 'cuero_c', 0, 44, ZT - .01, ZR - .06, 1, .030, 'cobre', .10); lazo_cinto('cuero_n', 'hierro', 0, .044, .044); correa('cuero_n', sup, .13, ZH - .01, -.13, ZT + .04, .040)
for g in (38, -38): colgante('bolsa', 'cuero_n', g, 9, ZT - .05, ZT - .17, 1, .062, 'cobre', .02)
for x in (-.10, .10): pesar(tubo('tenaza', [cen(math.radians(70 + x * 60), talle(1.2, ZC) + .075, z) for z in (ZT, ZC - .05, ZC - .18)], .008, 'hierro', False, 6), en('pelvis'))
brazales('hierro', 'cobre', .16, .96, .014, .004); pulseras('cuero_n', 'cobre', .36, .58); botas('cuero_n', .30)
casco('cuero_c', .060, .010, -.040, 75, .024, 'cobre', nombre='pileo'); barba_larga((.20, .085, .04), .09)
q = agarre('r'); m = en('hand_r'); tallo(q, 'mango', [(0, -.18), (.018, -.175), (.016, 0), (.017, .44), (0, .44)], 'madera', 'r')
bloque('martillo', 'hierro', q @ Matrix.Translation((0, 0, .46)), (.30, .13, .13), m, .016); bloque('ascua_m', 'ascua', q @ Matrix.Translation((.148, 0, .46)), (.030, .118, .118), m, .010)
for x in (-.10, .06): bloque('fleje', 'cobre', q @ Matrix.Translation((x, 0, .46)), (.020, .138, .138), m, .005)
fin(-1, torso=False, tapa=lambda p: ZR < p.z < ZC - .05 and abs(p.x) < .3)
