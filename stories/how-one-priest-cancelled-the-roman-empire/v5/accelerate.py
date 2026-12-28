"""Keep the inked-kit geometry and depth test, fuse its nine visibility probes."""

import numpy as np
from numba import njit
from inkedkit.ink3d import Scene, Anchors, _cast_uv


@njit(cache=True)
def test(z, p, k, d, eps):
    h, w = z.shape
    out = np.zeros(len(p), np.bool_)
    for j in range(len(p)):
        x = int(round(p[j, 0] * k))
        y = int(round(p[j, 1] * k))
        if 0 <= x < w and 0 <= y < h and p[j, 2] > 0.5:
            for dy in (-d, 0, d):
                for dx in (-d, 0, d):
                    if p[j, 2] <= z[min(h - 1, max(0, y + dy)), min(w - 1, max(0, x + dx))] + eps:
                        out[j] = True
    return out


def visible(self, p, eps, r=1):
    return test(self.zb, p, self.k, int(r * self.k), eps)


def cast(self, uv, axis="z", sign=1, sel=None):
    # The bind-pose vertices stay fixed. Cache each axis permutation.
    cache = self.__dict__.setdefault("_views", {})
    if axis not in cache:
        cols = {"z": (0, 1, 2), "x": (2, 1, 0), "y": (0, 2, 1)}[axis]
        cache[axis] = self.V[:, cols]
    ids = np.arange(len(self.T)) if sel is None else np.flatnonzero(sel)
    return _cast_uv(cache[axis], self.T, ids, np.asarray(uv, float), float(sign))


def install():
    Scene.visible = visible
    Anchors.cast = cast
