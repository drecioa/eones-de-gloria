# MakeHuman 1.1 guarda las mallas en .npz; MPFB espera .obj.
from taller import TALLER
import numpy as np, glob, os
for f in glob.glob(TALLER + '/assets/deb/usr/share/makehuman/data/*/*/*.npz'):
    z = np.load(f)
    if 'fvert' not in z.files: continue
    with open(f[:-4] + '.obj', 'w') as o:
        for c in z['coord']: o.write('v %.5f %.5f %.5f\n' % tuple(c))
        for c in z['texco']: o.write('vt %.6f %.6f\n' % tuple(c))
        for v, t in zip(z['fvert'], z['fuvs']):
            n = 3 if v[3] == v[0] else 4
            o.write('f ' + ' '.join(f'{a+1}/{b+1}' for a, b in zip(v[:n], t[:n])) + '\n')
