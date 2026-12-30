# Esculpe formas orgánicas sumando y restando volúmenes blandos: cada uno es una función que da la distancia a su superficie. Las usan el chacal de Anubis y los caballos del carro de Ramsés.
from formas import *
import numpy as np
def bola(P, c, r):
    r = np.array(r); q = P - np.array(c); k = np.linalg.norm(q / r, axis=-1); return k * (k - 1) / np.maximum(1e-6, np.linalg.norm(q / r ** 2, axis=-1))
def huso(P, a, b, ra, rb, sz=1.):
    """Tramo redondo de a a b con un radio en cada punta. sz lo aplana."""
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = P - a - t[..., None] * d; q = q * np.array((1, 1, 1 / sz)); return np.linalg.norm(q, axis=-1) - (ra + (rb - ra) * t)
def une(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def resta(a, b, k): return -une(-a, b, k)
def esculpir(nombre, f, lo, hi, h, mat):
    """Malla de la superficie donde f vale 0: un vértice por celda que la cruza, y después se posa en ella."""
    lo = np.array(lo); n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * h + lo
    D = np.concatenate([f(g) for g in np.array_split(G, 12)]); S = D < 0
    esq = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; c = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i, j, k in esq); cel = (c > 0) & (c < 8)
    idx = -np.ones(cel.shape, int); idx[cel] = np.arange(cel.sum()); P = lo + (np.argwhere(cel) + .5) * h
    for _ in range(5):
        g = np.stack([(f(P + s) - f(P - s)) / 2e-3 for s in np.eye(3) * 1e-3], -1); P = P - np.clip(f(P)[:, None] * g / np.maximum(.2, (g * g).sum(-1, keepdims=True)), -h / 2, h / 2)
    caras = []
    for e in range(3):
        a, b = [k for k in range(3) if k != e]; s0 = [slice(1, -1)] * 3; s0[e] = slice(0, -1); s1 = list(s0); s1[e] = slice(1, None); A, B = S[tuple(s0)], S[tuple(s1)]
        q = np.argwhere(A != B); dentro = A[tuple(q.T)]; q = q + 1; q[:, e] -= 1; v = []
        for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)): r = q.copy(); r[:, a] -= da; r[:, b] -= db; v.append(idx[tuple(r.T)])
        v = np.stack(v, 1); alrev = dentro ^ (e == 1); v[~alrev] = v[~alrev][:, ::-1]; caras.append(v)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in P.tolist()]
    for q in np.concatenate(caras).tolist():
        if min(q) >= 0 and len(set(q)) == 4: bm.faces.new([vs[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True); o = objeto(nombre, bm, mat)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .35; activar(o); bpy.ops.object.modifier_apply(modifier='d'); return o
