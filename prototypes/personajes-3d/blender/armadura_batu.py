# Viste a Batu Kan: caftán dorado de la Horda de Oro, coraza lamelar, gorro de piel, capa granate y sable.
from ropero import *
material('brocado', 'tela', (.40, .21, .04), (.74, .47, .13), escamas=26); PIEL = (.10, .065, .042)
prenda('mono', 'cuero_c', .10, ZC + .04, .012); faldon('caftan', 'brocado', ZT, ZR - .06, .120, 16, .018, .016, (0, 8)); prenda('tunica', 'brocado', ZT - .04, ZN + .004, .014, 1.9, (.070, .06), 8, None, 'oro'); solapas('granate', superficie('tunica')[0], ZT + .10); f = lamelar('coraza', 'oro', ZT - .02, ZH - .09, 6, .026, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'laca_r'), tronco)
escarcelas('oro', 'laca_r', (35, -35, 90, -90), 4, .16, .036, 22, .080); banda('faja', 'granate', ZT + .035, ZT - .045, .040, .010); lazo_cinto('cuero_c', 'oro', 0, .052, .044)
for l in 'lr': hombrera('hombrera', 'oro', l, 1.15, .20, 4, .042, 'laca_r')
brazales('cuero_c', 'oro'); botas('cuero_c', .16, 'oro'); capote('granate', ('tunica',), 1.02, .05); manto_piel(PIEL, .200, .062, 1900, superficie('tunica')); gorro_piel(PIEL, 'granate', .085); trenzas('pelo_n', .20, .014); bigotes((.018, .014, .012), .045); perilla((.018, .014, .012), .060)
espada('r', .84, .028, -.10, ('oro', .13), 'cuero_n', 'oro'); fin(1.9, True, .075, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
