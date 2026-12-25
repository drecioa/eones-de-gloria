# Viste a Jacques de Molay: sobreveste blanca con la cruz roja, melena y barba blancas largas, capa del Temple y espada.
from ropero import *
ACABADO['pelo'] = (2.6, 2.5, 2.35); ACABADO['cejas'] = (3, 3, 2.9); CANA = (.62, .60, .56)
sup = caballero('blanco', 'blanco', 'hierro', 9, -.16, 'cuero_c', 'cuero_n'); divisa('sayo', 'rojo', patada(ZH - .15, .095)); divisa('capa', 'rojo', patada(ZH - .42, .18), 1); lazo_cinto('cuero_n', 'plata', 0, .044); collar('cuello_m', 'malla', .062, .105, .026, .0, sobre=[sup, *superficie('capa')])
barba(CANA, lambda p: .070 + 1.6 * max(0, ZO - .080 - p.z) + .14 * math.exp(-(p.x / .045) ** 2) * (p.z < ZO - .09), 5, .009); bigotes(CANA, .060, 80, -1.0); espada('r', .92, .031, 0, ('plata', .20), 'cuero_n', 'plata', de=-.10); fin(1.9, True)
