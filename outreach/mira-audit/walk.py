#!/usr/bin/env python3
"""Independent walker for the Mira certificate, written from PROOF.md / main.tex only.

Two jobs:
  * walk the byte tree keeping exact box endpoints (integers on the fixed grids),
    count node types, and dump (offset, opcode, box) for a random sample of leaves
    and for requested offsets;
  * re-evaluate leaf kill predicates with Python `fractions.Fraction`, i.e. genuinely
    rational arithmetic rather than the authors' denominator-clearing.

Usage: walk.py CERT [--sample N] [--seed S] [--offsets o1,o2,...] [--all-triangles]
"""
import sys, random, json
from fractions import Fraction as Fr

ST = 1 << 40
SX = 10**6 * ST
PD = 10**7
L = Fr(4468292, 10**6)
LO = 500000 * ST
HI = (4468292 - 500000) * ST

pj = json.load(open('/tmp/mira-audit/17squares/certificates/lower_bound_4p468292/points.json'))
PTS = [(Fr(x, PD), Fr(y, PD)) for x, y in pj['points']]
TRI = [tuple(t) for t in pj['triangles']]

def box_frac(b):
    x0, x1, y0, y1, t0, t1 = b
    return (Fr(x0, SX), Fr(x1, SX), Fr(y0, SX), Fr(y1, SX), Fr(t0, ST), Fr(t1, ST))

# ---- exact rational predicates, written from the definitions --------------------
def h_sq_times4(u):
    # (2 h(u))^2 = (1+|u|)^2 / (1+u^2)
    u = abs(u)
    return (1 + u) ** 2 / (1 + u * u)

def min_abs_t(t0, t1):
    if t0 <= 0 <= t1:
        return Fr(0)
    return min(abs(t0), abs(t1))

def infeasible_exact(b):
    """box contains no pose with the unit square inside [0,L]^2.
    h(t) >= h(u) for all t in box where u = min|t| (h nondecreasing in |t| on [0,1]).
    square inside container iff h(t) <= x <= L - h(t) and same for y.
    So if x1 < h(u) then every x in box has x < h(t): infeasible.  Compare squares
    (both sides non-negative): (2 x1)^2 < (2h(u))^2."""
    x0, x1, y0, y1, t0, t1 = b
    u = min_abs_t(t0, t1)
    H = h_sq_times4(u)
    def lt_h(a):
        return a < 0 or 4 * a * a < H
    return lt_h(x1) or lt_h(L - x0) or lt_h(y1) or lt_h(L - y0)

def point_covers_exact(p, b):
    """p strictly inside every square with (x,y,t) in the box.
    Rotated coordinates: A = dx + t dy, B = -t dx + dy, need 4A^2 < 1+t^2 and 4B^2 < 1+t^2.
    dx = px - x ranges over [px - x1, px - x0], similarly dy; t over [t0,t1].
    Bilinear t*dy: extremes at corners.  Use 1+t^2 >= 1+u^2 with u = min|t|."""
    px, py = p
    x0, x1, y0, y1, t0, t1 = b
    dxs = (px - x1, px - x0)
    dys = (py - y1, py - y0)
    tdy = [t * d for t in (t0, t1) for d in dys]
    A_lo, A_hi = dxs[0] + min(tdy), dxs[1] + max(tdy)
    tdx = [-t * d for t in (t0, t1) for d in dxs]
    B_lo, B_hi = min(tdx) + dys[0], max(tdx) + dys[1]
    MA = max(abs(A_lo), abs(A_hi))
    MB = max(abs(B_lo), abs(B_hi))
    u = min_abs_t(t0, t1)
    return 4 * MA * MA < 1 + u * u and 4 * MB * MB < 1 + u * u

def triangle_covers_exact(k, b):
    a, c, d = [PTS[i] for i in TRI[k]]
    def dist2(p, q):
        return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    if not (dist2(a, c) < 1 and dist2(c, d) < 1 and dist2(d, a) < 1):
        return False
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    orient = cross(a, c, d)
    if orient == 0:
        return False
    if orient < 0:
        c, d = d, c
    x0, x1, y0, y1, t0, t1 = b
    for qx in (x0, x1):
        for qy in (y0, y1):
            q = (qx, qy)
            if not (cross(a, c, q) > 0 and cross(c, d, q) > 0 and cross(d, a, q) > 0):
                return False
    return True

def leaf_ok_exact(op, b):
    bf = box_frac(b)
    if op == 0:
        return infeasible_exact(bf)
    if 1 <= op <= 16:
        return point_covers_exact(PTS[op - 1], bf)
    if 20 <= op <= 37:
        return triangle_covers_exact(op - 20, bf)
    raise ValueError(op)

# ---- walker -------------------------------------------------------------------
def walk(cert, want_offsets=(), sample=0, seed=1, all_triangles=False, tpm1=False):
    rng = random.Random(seed)
    want = set(want_offsets)
    stack = [(LO, HI, LO, HI, -ST, ST, 0)]
    cur = 0
    counts = {'split': 0, 'point': 0, 'tri': 0, 'inf': 0}
    per_point = [0] * 16; per_tri = [0] * 18
    maxd = 0
    out = []            # (offset, op, box)
    n = len(cert)
    # sampling probability per leaf so that ~sample leaves are picked
    p = sample / 61313374 if sample else 0.0
    while stack:
        if cur >= n:
            raise ValueError(f'early EOF at offset {cur}')
        op = cert[cur]; off = cur; cur += 1
        x0, x1, y0, y1, t0, t1, d = stack.pop()
        maxd = max(maxd, d)
        if 17 <= op <= 19:
            counts['split'] += 1
            if op == 17:
                m = (x0 + x1) // 2
                assert x0 < m < x1
                stack.append((m, x1, y0, y1, t0, t1, d + 1)); stack.append((x0, m, y0, y1, t0, t1, d + 1))
            elif op == 18:
                m = (y0 + y1) // 2
                assert y0 < m < y1
                stack.append((x0, x1, m, y1, t0, t1, d + 1)); stack.append((x0, x1, y0, m, t0, t1, d + 1))
            else:
                m = (t0 + t1) // 2
                assert t0 < m < t1
                stack.append((x0, x1, y0, y1, m, t1, d + 1)); stack.append((x0, x1, y0, y1, t0, m, d + 1))
            continue
        b = (x0, x1, y0, y1, t0, t1)
        if op == 0:
            counts['inf'] += 1
        elif op <= 16:
            counts['point'] += 1; per_point[op - 1] += 1
        elif 20 <= op <= 37:
            counts['tri'] += 1; per_tri[op - 20] += 1
        else:
            raise ValueError(f'unknown opcode {op} at {off}')
        if off in want or (p and rng.random() < p) or (all_triangles and 20 <= op <= 37) or (tpm1 and (t0 == -ST or t1 == ST or t0 == 0 or t1 == 0) and (t0 == -ST or t1 == ST or rng.random() < 0.01)):
            out.append((off, op, b, d))
    if cur != n:
        raise ValueError(f'{n - cur} trailing bytes')
    return counts, per_point, per_tri, maxd, out

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('cert'); ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=1); ap.add_argument('--offsets', default='')
    ap.add_argument('--all-triangles', action='store_true'); ap.add_argument('--dump', default='')
    ap.add_argument('--no-check', action='store_true'); ap.add_argument('--tpm1', action='store_true')
    a = ap.parse_args()
    cert = open(a.cert, 'rb').read()
    offs = [int(x) for x in a.offsets.split(',') if x]
    counts, pp, pt, maxd, out = walk(cert, offs, a.sample, a.seed, a.all_triangles, a.tpm1)
    print('counts', counts, 'leaves', counts['point'] + counts['tri'] + counts['inf'], 'max_depth', maxd)
    print('per_point', pp); print('per_tri', pt)
    if a.dump:
        with open(a.dump, 'w') as f:
            for off, op, b, d in out:
                f.write(json.dumps([off, op, list(b), d]) + '\n')
    if not a.no_check:
        bad = 0; kinds = {0: 0, 'p': 0, 't': 0}
        for off, op, b, d in out:
            ok = leaf_ok_exact(op, b)
            kinds[0 if op == 0 else ('p' if op <= 16 else 't')] += 1
            if not ok:
                bad += 1; print('EXACT-RECHECK FAILS', off, op, b)
        print(f'rechecked {len(out)} leaves (inf={kinds[0]} point={kinds["p"]} tri={kinds["t"]}), failures={bad}')
