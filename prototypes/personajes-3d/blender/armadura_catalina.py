# Viste a Catalina la Grande: vestido azul y oro, manto de armiño, banda, peinado alto empolvado con corona y cetro.
from ropero import *
material('brocado', 'tela', (.018, .050, .17), (.050, .13, .36), escamas=15); faldon('saya', 'brocado', ZT + .01, .045, .270, 22, .022, .018); colgante('delantera', 'dorado', 0, 20, ZT - .02, .075, 1, .054, 'oro', .265); prenda('corpino', 'brocado', ZC, ZH + .010, .013, 1.15, (.115, .15), 12, None, 'oro'); sup = superficie('corpino')[0]; mangas('blanco', -.05, .070, None, .020, .35); correa('celeste', sup, .13, ZH - .015, -.14, ZT + .03, .070, .010); medalla(ante(sup, .080, ZH - .14, .012), (0, -1, 0), .036, 'plata', rigido, 'laca_r'); banda('cinto', 'oro', ZT + .020, ZT - .012, .024, .004)
capote('dorado', ('corpino',), 1.12, .05); armiño(sup, .115, .205); dobladillo('blanco', .10); collar('collar', 'plata', .062, .088, .012, .0, None, anillos=['plata', 'laca_a'] * 4)
gris = tinte_pelo((.60, .57, .52)); concha('pelo', gris, lambda g: ZO + (.070 if abs(g) < 46 else mezcla(.070, -.060, paso(46, 70, abs(g)))), .016); esfera('tupe', V((0, CR.y + .015, ZO + .135)), .095, gris, cabeza, (.98, 1.05, .95))
for s in (1, -1):
    for i in range(4): z = ZO + .030 - .034 * i; pesar(tubo('bucle_p', [V((s * (CX + .022), CR.y - .035 + .080 * t, z)) for t in (0, .5, 1)], .018, gris, False, 12), cabeza)
    pesar(tubo('tirabuzon', [V((s * (.070 + .012 * math.cos(t * 30)), CR.y + .070 + .012 * math.sin(t * 30), ZO - .06 - .20 * t)) for t in [i / 24 for i in range(25)]], .016, gris, False, 6), cuello_)
def coronita(u, v): a = 2 * math.pi * u; k = abs(math.cos(4 * a)) ** 4; return V((.050 * math.sin(a), CR.y - .010 - .050 * math.cos(a), ZO + .205 + v * (.022 + .034 * k)))
o = rejilla('corona', coronita, 64, 4, 'oro', True); grosor(o, .004); pesar(o, cabeza); esfera('forro', V((0, CR.y - .010, ZO + .215)), .046, 'rojo', cabeza); cruz_en(V((0, CR.y - .010, ZO + .280)), .018, 'oro', cabeza, .004)
for i in range(9): a = -1.2 + .3 * i; esfera('perla', V((.094 * math.sin(a), CR.y + .015 - .098 * math.cos(a), ZO + .130)), .007, 'marfil', cabeza)
baculo('r', .34, .34, 'oro', 'oro', 'laca_a'); fin(.1, tapa=lambda p: .10 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
