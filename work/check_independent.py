"""Independent check: count (total) dominating sets in the graph formed by
a regular n-gon with all diagonals drawn (vertices = corners + interior
crossing points, edges = pieces of sides/diagonals between consecutive points).
"""
import sys, math, itertools
from fractions import Fraction


def build(n):
    P = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    segs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pts = []  # unique points

    def pid(x, y):
        for idx, (a, b) in enumerate(pts):
            if abs(a - x) < 1e-7 and abs(b - y) < 1e-7:
                return idx
        pts.append((x, y))
        return len(pts) - 1

    for p in P:
        pid(*p)
    on = {s: {s[0], s[1]} for s in segs}
    for s, t in itertools.combinations(segs, 2):
        a, b = s
        c, d = t
        if len({a, b, c, d}) < 4:
            continue
        # chords cross iff endpoints interleave
        if not (a < c < b < d or c < a < d < b):
            continue
        x1, y1 = P[a]; x2, y2 = P[b]; x3, y3 = P[c]; x4, y4 = P[d]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        tnum = (x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)
        tt = tnum / den
        x, y = x1 + tt * (x2 - x1), y1 + tt * (y2 - y1)
        i = pid(x, y)
        on[s].add(i)
        on[t].add(i)
    adj = [set() for _ in pts]
    for (a, b), ids in on.items():
        x1, y1 = P[a]; x2, y2 = P[b]
        order = sorted(ids, key=lambda i: (pts[i][0] - x1) * (x2 - x1) + (pts[i][1] - y1) * (y2 - y1))
        for u, v in zip(order, order[1:]):
            adj[u].add(v)
            adj[v].add(u)
    return pts, adj


def brute(adj, total):
    N = len(adj)
    masks = []
    for v in range(N):
        m = sum(1 << u for u in adj[v])
        if not total:
            m |= 1 << v
        masks.append(m)
    return sum(1 for S in range(1 << N) if all(S & m for m in masks))


def dp(pts, adj, total):
    N = len(adj)
    # sweep left to right (tilted slightly to break ties)
    order = sorted(range(N), key=lambda i: (pts[i][0] + 0.0137 * pts[i][1]))
    pos = {v: k for k, v in enumerate(order)}
    last = {v: max(pos[u] for u in adj[v] | {v}) for v in range(N)}
    # state: tuple of (vertex, sel, dom) for frontier vertices, kept sorted by vertex
    states = {(): 1}
    maxf = 0
    for k, v in enumerate(order):
        new = {}
        prev_nb = [u for u in adj[v] if pos[u] < k]
        for st, cnt in states.items():
            d = dict((a, (s, m)) for a, s, m in st)
            for sel in (0, 1):
                dd = dict(d)
                dom = any(dd[u][0] for u in prev_nb)
                if sel and not total:
                    dom = True
                if sel:
                    for u in prev_nb:
                        dd[u] = (dd[u][0], 1)
                dd[v] = (sel, 1 if dom else 0)
                ok = True
                for u in list(dd):
                    if last[u] <= k:
                        if not dd[u][1]:
                            ok = False
                            break
                        del dd[u]
                if not ok:
                    continue
                key = tuple(sorted((a, s, m) for a, (s, m) in dd.items()))
                new[key] = new.get(key, 0) + cnt
        states = new
        maxf = max(maxf, max((len(s) for s in states), default=0))
    assert list(states.keys()) == [()] or not states
    return states.get((), 0), maxf


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        pts, adj = build(n)
        E = sum(len(a) for a in adj) // 2
        line = f"n={n} V={len(pts)} E={E}"
        for total in (True, False):
            val, f = dp(pts, adj, total)
            line += f" | {'total' if total else 'dom'}={val} (frontier {f})"
            if len(pts) <= 20:
                assert brute(adj, total) == val, "brute mismatch"
                line += " [brute ok]"
        print(line, flush=True)
