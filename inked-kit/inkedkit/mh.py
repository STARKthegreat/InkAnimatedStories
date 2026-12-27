"""Posable human bodies from the MakeHuman base mesh (MPFB, assets CC0). Only the data files are used, no MPFB code.
Units: 1 = 10 cm, y up, the body faces +z. `Body.pose()` returns posed, subdivided vertices."""
import json, gzip, os, math
import numpy as np
import scipy.sparse as sp

MP = os.environ.get("MPFB_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "makehuman"))

def nrm(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

def rot(axis, deg):
    a = nrm(axis); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
X, Y, Z = np.eye(3)
def euler(rx=0, ry=0, rz=0): return rot(Y, ry) @ rot(X, rx) @ rot(Z, rz)

def frame(d, up):
    """Orthonormal frame whose first axis is d and whose second is `up` made perpendicular to d."""
    d = nrm(d); u = up - d * np.dot(up, d); u = nrm(u); return np.stack([d, u, np.cross(d, u)], 1)

def between(d0, u0, d1, u1): return frame(d1, u1) @ frame(d0, u0).T

def slerp(R, t):
    """Fraction t of rotation R."""
    c = (np.trace(R) - 1) / 2; th = math.acos(max(-1, min(1, c)))
    if th < 1e-5: return np.eye(3)
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if np.linalg.norm(ax) < 1e-6: return np.eye(3)
    return rot(ax, math.degrees(th) * t)

_raw = None
def raw():
    global _raw
    if _raw: return _raw
    V, UV, groups, g = [], [], {}, None
    for l in open(MP + "/3dobjs/base.obj"):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("vt "): UV.append([float(x) for x in l.split()[1:3]])
        elif l.startswith("g "): g = l.split()[1]
        elif l.startswith("f "):
            q = [tuple(int(k) - 1 for k in t.split("/")[:2]) for t in l.split()[1:]]
            groups.setdefault(g, []).append(q)
    _raw = (np.array(V), np.array(UV), groups); return _raw

def target(name):
    D = np.zeros((19158, 3))
    for l in gzip.open(f"{MP}/targets/{name}.target.gz", "rt"):
        if l[0] == "#" or not l.strip(): continue
        p = l.split(); D[int(p[0])] = [float(x) for x in p[1:4]]
    return D

def subdiv_matrix(quads, nv):
    """One Catmull-Clark step as a sparse matrix. Returns (S, new quads, parent face of each new quad)."""
    Q = np.asarray(quads); F = len(Q); edges = {}
    ef = []; ev = []
    fe = np.zeros((F, 4), int)
    for i, q in enumerate(Q):
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]; key = (min(a, b), max(a, b))
            if key not in edges: edges[key] = len(edges); ev.append(key); ef.append([])
            fe[i, k] = edges[key]; ef[edges[key]].append(i)
    E = len(ev); R, C, D = [], [], []
    def add(r, c, d): R.append(r); C.append(c); D.append(d)
    for i, q in enumerate(Q):
        for v in q: add(nv + E + i, v, .25)
    vfaces = [[] for _ in range(nv)]; vedges = [[] for _ in range(nv)]
    for i, q in enumerate(Q):
        for v in q: vfaces[v].append(i)
    for j, (a, b) in enumerate(ev):
        vedges[a].append(j); vedges[b].append(j)
        if len(ef[j]) == 2:
            add(nv + j, a, .25); add(nv + j, b, .25)
            for f in ef[j]:
                for v in Q[f]: add(nv + j, v, .0625)
        else: add(nv + j, a, .5); add(nv + j, b, .5)
    for v in range(nv):
        be = [j for j in vedges[v] if len(ef[j]) == 1]
        if not vedges[v]: add(v, v, 1); continue
        if be:
            add(v, v, .75)
            for j in be[:2]: a, b = ev[j]; add(v, b if a == v else a, .125)
            continue
        n = len(vedges[v]); add(v, v, (n - 3) / n)
        for f in vfaces[v]:
            for u in Q[f]: add(v, u, .25 / (n * n))
        for j in vedges[v]:
            a, b = ev[j]; add(v, a, 1 / (n * n)); add(v, b, 1 / (n * n))
    S = sp.csr_matrix((D, (R, C)), shape=(nv + E + F, nv))
    NQ = []; par = []
    for i, q in enumerate(Q):
        for k in range(4): NQ.append([q[k], nv + fe[i, k], nv + E + i, nv + fe[i, k - 1]]); par.append(i)
    return S, np.array(NQ), np.array(par)

class Body:
    def __init__(self, morphs, edit=None, group="body", bone_scale=None):
        V, UV, G = raw(); V = V.copy()
        for n, w in morphs.items():
            if w: V += w * target(n)
        if edit: V = edit(V)
        self.V0 = V
        Q = [[t[0] for t in q] for q in G[group]]
        self.quads0 = np.array(Q); self.uvq0 = np.array([[t[1] for t in q] for q in G[group]]); self.UV = UV
        self.S, self.quads, self.par = subdiv_matrix(self.quads0, len(V))
        self._rig()

    def _rig(self):
        r = json.load(open(MP + "/rigs/standard/rig.default.json")); r = r.get("bones", r)
        vg = json.load(open(MP + "/mesh_metadata/basemesh_vertex_groups.json")); V = self.V0
        def loc(p):
            if p["strategy"] == "CUBE":
                ids = np.concatenate([np.arange(a, b + 1) for a, b in vg[p["cube_name"]]]); return V[ids].mean(0)
            if p["strategy"] == "VERTEX": return V[p["vertex_index"]]
            return V[p["vertex_indices"]].mean(0)
        self.head = {k: loc(b["head"]) for k, b in r.items()}; self.tail = {k: loc(b["tail"]) for k, b in r.items()}
        self.parent = {k: b["parent"] for k, b in r.items()}
        order = []
        def visit(k):
            order.append(k)
            for c in r:
                if self.parent[c] == k: visit(c)
        for k in r:
            if not self.parent[k]: visit(k)
        self.order = order; ix = {k: i for i, k in enumerate(order)}
        w = json.load(open(MP + "/rigs/standard/weights.default.json"))["weights"]
        R, C, D = [], [], []
        for b, l in w.items():
            if b not in ix: continue
            for i, x in l: R.append(i); C.append(ix[b]); D.append(x)
        W = sp.csr_matrix((D, (R, C)), shape=(len(V), len(order))); s = np.asarray(W.sum(1)).ravel(); s[s == 0] = 1
        self.W = sp.diags(1 / s) @ W
        self.W = self.W.toarray()

    def solve(self, G, root=(0, 0, 0)):
        """G: dict bone -> global rotation (world axes), or a callable(parent_rotation) for bones that follow. Missing = follow parent."""
        P = {}; Rg = {}
        for k in self.order:
            p = self.parent[k]
            if not p: Rg[k] = G.get(k, np.eye(3)); P[k] = self.head[k] + np.asarray(root, float); continue
            P[k] = P[p] + Rg[p] @ (self.head[k] - self.head[p])
            Rg[k] = G[k] if k in G else Rg[p]
        return Rg, P

    def skin(self, Rg, P, V=None):
        V = self.V0 if V is None else V; out = np.zeros_like(V)
        for i, k in enumerate(self.order):
            w = self.W[:, i]; m = w > 0
            if not m.any(): continue
            out[m] += w[m, None] * ((V[m] - self.head[k]) @ Rg[k].T + P[k])
        z = self.W.sum(1) == 0; out[z] = V[z]
        return out

# ---------------------------------------------------------------- posing
FINGERS = [("finger%d-%d" % (f, j)) for f in range(1, 6) for j in range(1, 4)]
class Pose:
    """World-axis pose. Limbs are placed by where the hand or foot goes and which way the elbow or knee points."""
    def __init__(s, b): s.b = b; s.G = {}; s.root = np.zeros(3); s.arms = {}; s.legs = {}; s.fing = {}; s.feet = {}; s.gr = {}
    def torso(s, root=(0, 0, 0), hips=np.eye(3), chest=np.eye(3), head=np.eye(3)):
        """hips, chest, head: global rotations; the spine and neck blend between them."""
        G = s.G; s.root = np.asarray(root, float); G["root"] = hips
        rel = hips.T @ chest
        for i, k in enumerate(["spine05", "spine04", "spine03", "spine02", "spine01"]): G[k] = hips @ slerp(rel, (i + 1) / 5)
        r2 = chest.T @ head
        for i, k in enumerate(["neck01", "neck02", "neck03", "head"]): G[k] = chest @ slerp(r2, [.25, .5, .8, 1][i])
        s.hips, s.chest = hips, chest; return s
    def clav(s, side, R): s.G["clavicle." + side] = s.chest @ R; return s
    def arm(s, side, hand, pole, handR=None): s.gr.pop(side, None); s.arms[side] = (np.asarray(hand, float), np.asarray(pole, float), handR); return s
    def leg(s, side, foot, pole, footR): s.legs[side] = (np.asarray(foot, float), np.asarray(pole, float), footR); return s
    def fingers(s, side, curl, spread=0.0, thumb=(20, 10)): s.fing[side] = (curl, spread, thumb); return s
    def hand_rest(s, side):
        """Rest hand frame: finger direction and back-of-hand normal."""
        h = s.b.head; w = h["wrist." + side]; d = nrm(h["finger3-1." + side] - w); a = h["finger2-1." + side] - h["finger5-1." + side]
        n = nrm(np.cross(d, a)) * (1 if side == "R" else -1)
        if n[1] < 0: n = -n                     # in the A-pose the backs of the hands face up and out
        return d, n
    def hand_R(s, side, fingers_dir, back_dir):
        d, n = s.hand_rest(side); return between(d, n, nrm(fingers_dir), nrm(back_dir))
    def grip(s, side, point, shaft, back, pole, flip=1, curl=(62, 66, 70, 74), thumb=(38, 26)):
        """Close the hand round a shaft passing through `point`."""
        t = nrm(shaft); n = nrm(np.asarray(back, float) - t * np.dot(back, t)); d = np.cross(n, t) * flip; k = np.linalg.norm(s.b.head["finger3-1." + side] - s.b.head["wrist." + side])
        s.arm(side, np.asarray(point, float) - d * k * 1.02 + n * k * .30, pole, s.hand_R(side, d, n)); s.gr[side] = (np.asarray(point, float), t, d, n, k); return s.fingers(side, curl, 0, thumb)
    def solve(s):
        b, G = s.b, dict(s.G); h = b.head
        def two(side, A, M, E, target, pole, ups, los, rest_pole):
            Rg, P = b.solve(G, s.root); a = P[A + side]; L1 = np.linalg.norm(h[M + side] - h[A + side]); L2 = np.linalg.norm(h[E + side] - h[M + side])
            v = target - a; D = np.linalg.norm(v); Dm = (L1 + L2) * .995
            if D > Dm: target = a + v / D * Dm; D = Dm
            u = nrm(target - a); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); y = math.sqrt(max(0, L1 * L1 - x * x)); q = nrm(pole - u * np.dot(pole, u)); m = a + u * x + q * y
            R1 = between(h[M + side] - h[A + side], rest_pole, m - a, pole); R2 = between(h[E + side] - h[M + side], rest_pole, target - m, pole)
            for k in ups: G[k + side] = R1
            for k in los: G[k + side] = R2
            return R1, R2
        for side, (t, pole, hR) in s.arms.items():
            place = lambda t: two("." + side, "upperarm01", "lowerarm01", "wrist", t, pole, ["upperarm01", "upperarm02"], ["lowerarm01", "lowerarm02"], -Z)
            R1, R2 = place(t); u = nrm(h["wrist." + side] - h["lowerarm01." + side])
            if hR is not None and side in s.gr:         # a hand on a shaft turns round it until the wrist is comfortable
                pt, ax, d0, n0, kk = s.gr[side]; rd, rn = s.hand_rest(side)
                for _ in range(8):
                    a = R2 @ u; ap = a - ax * np.dot(a, ax) + .25 * d0; phi = math.atan2(np.dot(np.cross(d0, ap), ax), np.dot(d0, ap))
                    Q = rot(ax, math.degrees(phi) - 35 * math.sin(phi)); hR = _ease_wrist(s.hand_R(side, Q @ d0, Q @ n0), R2, u, 35, 27)
                    t = t + .6 * (pt - hR @ rd * kk * 1.02 + hR @ rn * kk * .30 - t); R1, R2 = place(t)
                hR = _ease_wrist(hR, R2, u, 40, 27)
            elif hR is not None: hR = _ease_wrist(hR, R2, u)
            # share the shoulder swing with the deltoid, and the wrist twist with the forearm
            if hR is None: hR = R2
            G["wrist." + side] = hR; G["lowerarm02." + side] = R2 @ slerp(_twist(R2.T @ hR, h["wrist." + side] - h["lowerarm01." + side]), .6)
        for side, (t, pole, fR) in s.legs.items():
            two("." + side, "upperleg01", "lowerleg01", "foot", t, pole, ["upperleg01", "upperleg02"], ["lowerleg01", "lowerleg02"], Z); G["foot." + side] = fR
        for side, (curl, spread, thumb) in s.fing.items():
            d, n = s.hand_rest(side); R0 = G.get("wrist." + side, np.eye(3)); ax = np.cross(d, n)   # curling closes toward the palm (-n)
            for f in range(2, 6):
                c = curl[f - 2] if hasattr(curl, "__len__") else curl; R = R0 @ rot(n, spread * (3.5 - f) * (1 if side == "L" else -1))
                for j in range(1, 4): R = R @ rot(ax, -c * [1, 1.15, .8][j - 1]); G["finger%d-%d.%s" % (f, j, side)] = R
            t0 = nrm(h["finger1-2." + side] - h["finger1-1." + side]); across = nrm(np.cross(t0, n)); R = R0 @ rot(d, thumb[0] * (1 if side == "L" else -1))
            for j in range(1, 4):
                R = R @ rot(n, thumb[1] * [.3, 1, 1][j - 1] * (1 if side == "L" else -1)); G["finger1-%d.%s" % (j, side)] = R
        s.Rg, s.P = b.solve(G, s.root); s.v0 = b.skin(s.Rg, s.P); return s
    def verts(s): return s.b.S @ s.v0
    def at(s, bone, local=(0, 0, 0)):
        """World position of a point given in rest coordinates relative to the bone's head."""
        return s.P[bone] + s.Rg[bone] @ np.asarray(local, float)

def _twist(R, axis):
    """Part of R that spins about axis."""
    a = nrm(axis); w = math.sqrt(max(0, 1 + np.trace(R))) / 2
    if w < 1e-4: return np.eye(3)
    q = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (4 * w); p = np.dot(q, a); ang = 2 * math.atan2(p, w)
    return rot(a, math.degrees(ang))

def _soft(x, knee=40., room=28.):
    """x up to the knee, then ever more slowly towards knee + room."""
    return x if x < knee else knee + room * (1 - math.exp(-(x - knee) / room))
def _ease_wrist(hR, R2, u, knee=40., room=28.):
    """Bring the hand back in line with the forearm when the wrist bends further than a wrist can."""
    a, b = R2 @ u, hR @ u; x = math.degrees(math.acos(max(-1, min(1, np.dot(a, b))))); y = _soft(x, knee, room)
    ax = np.cross(b, a); m = np.linalg.norm(ax)
    return hR if x - y < 1e-3 or m < 1e-6 else rot(ax / m, x - y) @ hR
