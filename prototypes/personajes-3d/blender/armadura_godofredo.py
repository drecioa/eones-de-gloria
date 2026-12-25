# Viste a Godofredo de Bouillón: yelmo cónico con nasal, sobreveste azul con cruz de oro, capa azul y mandoble.
from ropero import *
sup = caballero('azul', 'azul', 'oro', 12, -.06, 'cuero_c', 'cuero_c'); divisa('sayo', 'oro', latina(ZH - .15, .017, .080, .085, .115)); divisa('capa', 'oro', patada(ZH - .44, .17), 1); almofar(); conico('placa', 'oro'); lazo_cinto('cuero_c', 'oro', 0, .044)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.2, .14, 3, .040, 'oro'); cupula('rodillera_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.058, .068, .052), 1.4, 'placa', rodilla(l))
barba((.30, .18, .08), lambda p: .028 + .4 * max(0, ZO - .080 - p.z), 5, .006); bigotes((.30, .18, .08), .032, 45); espada('r', 1.12, .036, 0, ('oro', .24), 'cuero_n', 'oro', de=-.20); fin(1.9, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
