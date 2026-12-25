# Viste a Ulysses S. Grant: guerrera azul de doble botonadura, hombreras de general, sombrero de campaña y sable.
from ropero import *
ACABADO['pelo'] = (.62, .42, .28)
sup = guerrera('marino', None, 'oro', (-.055, .055), ZR + .10, .075, None, 'cuero_n', 'marino', None, .06, None, 6, n=8); banda('fajin', 'dorado', ZT + .016, ZT - .050, .034, .006)
for s in (1, -1): bloque('galon_h', 'oro', mira(V((s * .135, -.005, caer(s * .135, -.005, .010, [sup]))), (s * .35, 0, 1)), (.060, .100, .008), rigido, .003)
estrellas_h('plata', 3); capote('marino', ('guerrera',), .80, .05); dobladillo('dorado', .10); sombrero('negro', ala_=.095, alza=lambda a: .030 * abs(math.sin(a)) ** 2 - .006, toquilla='oro', alto=.020)
barba((.10, .055, .032), lambda p: .030 + .35 * max(0, ZO - .085 - p.z), 5, .006); bigotes((.10, .055, .032), .030, 50); espada('r', .84, .024, -.06, None, 'cuero_n', None, cazoleta='laton'); fin(1.9, True, .085)
