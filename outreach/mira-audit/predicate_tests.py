#!/usr/bin/env python3
"""Strictness / boundary unit tests against the authors' Python predicates, plus
an independent exact-Fraction oracle (walk.py) for the same inputs."""
import sys, importlib.util
sys.path.insert(0, '/tmp/mira-audit/work')
spec = importlib.util.spec_from_file_location('vc', '/tmp/mira-audit/17squares/certificates/lower_bound_4p468292/verify_certificate.py')
vc = importlib.util.module_from_spec(spec); sys.modules['vc'] = vc; spec.loader.exec_module(vc)
import walk
from fractions import Fraction as Fr
ST, SX, PD = vc.ST, vc.SX, vc.PD
B = vc.Box
res = []
def t(name, got, want):
    res.append((name, got, want)); print(f'{"ok " if got == want else "FAIL"} {name:70s} got={got} want={want}')

# --- point strictly inside: axis-aligned square (t=0), point exactly on an edge --------
p = (10**7, 10**7)                       # (1.0, 1.0)
X = lambda v: v * ST                     # centre coordinate in units of 1e-6
b = B(X(500000), X(500000), X(1000000), X(1000000), 0, 0, 0)   # centre (0.5,1.0): p on right edge
t('t=0: point exactly on square edge (dx=1/2) -> not inside', vc.point_covers(p, b), False)
b2 = B(X(500000) + 1, X(500000) + 1, X(1000000), X(1000000), 0, 0, 0)   # centre 2^-40 * 1e-6 closer
t('t=0: centre nudged 1 grid unit inward -> inside', vc.point_covers(p, b2), True)
b3 = B(X(500000) - 1, X(500000) - 1, X(1000000), X(1000000), 0, 0, 0)
t('t=0: centre nudged 1 grid unit outward -> not inside', vc.point_covers(p, b3), False)
bc = B(X(500000), X(500000), X(500000), X(500000), 0, 0, 0)       # centre (0.5,0.5): p exactly on a corner
t('t=0: point exactly on square corner -> not inside', vc.point_covers(p, bc), False)
bc2 = B(X(500000) + 1, X(500000) + 1, X(500000) + 1, X(500000) + 1, 0, 0, 0)
t('t=0: corner nudged inward both axes -> inside', vc.point_covers(p, bc2), True)
# --- rotated square t=3/4 (3-4-5), point exactly on an edge: A=(dx+t dy)/r = 1/2 ------
p2 = (2 * 10**7, 10**7)                  # (2.0, 1.0)
t34 = 3 * (1 << 38)                      # t = 0.75 exactly on the 2^-40 grid
be = B(X(1375000), X(1375000), X(1000000), X(1000000), t34, t34, 0)   # dx = 0.625, dy = 0: 4A^2 = 1.5625 = 1+t^2
t('t=3/4: point exactly on rotated edge -> not inside', vc.point_covers(p2, be), False)
be2 = B(X(1375000) + 1, X(1375000) + 1, X(1000000), X(1000000), t34, t34, 0)
t('t=3/4: centre nudged 1 unit inward -> inside', vc.point_covers(p2, be2), True)
# exact oracle agrees
for nm, bb, pp in [('edge', b, p), ('corner', bc, p), ('rot-edge', be, p2), ('rot-edge+1', be2, p2)]:
    t(f'oracle agrees on {nm}', walk.point_covers_exact((Fr(pp[0], PD), Fr(pp[1], PD)), walk.box_frac((bb.x0, bb.x1, bb.y0, bb.y1, bb.t0, bb.t1))), vc.point_covers(pp, bb))
# --- t interval straddling 0 and touching the box edge -----------------------------------
bs = B(X(1000000), X(1000000), X(1000000), X(1000000), -ST, ST, 0)   # centre = p, full t range
t('centre == point, t in [-1,1] -> inside', vc.point_covers(p, bs), True)
bs2 = B(X(1000000), X(1000000) + X(400000), X(1000000), X(1000000), -ST, ST, 0)  # dx in [-0.4,0]; at t=1 (dx+t dy)/r = 0.4/1.414 < .5 ok
t('dx in [0,0.4], t in [-1,1] -> inside (u=0 used, 4*0.16<1)', vc.point_covers(p, bs2), True)
bs3 = B(X(1000000), X(1000000) + X(500000), X(1000000), X(1000000), -ST, ST, 0)  # dx reaches exactly 0.5
t('dx reaches exactly 0.5 with t in [-1,1] -> not inside (u=0)', vc.point_covers(p, bs3), False)
bs4 = B(X(1000000), X(1000000) + X(500000), X(1000000), X(1000000), ST // 2, ST, 0)  # t in [1/2,1]: 1+u^2 = 1.25 > 4*0.25 = 1
t('dx reaches 0.5 but t in [1/2,1] -> inside via 1+u^2', vc.point_covers(p, bs4), True)
# --- infeasibility: square exactly touching the container edge is feasible ---------------
bi = B(X(500000), X(500000), X(1000000), X(1000000), 0, 0, 0)          # t=0, x=1/2 exactly: touching x=0
t('t=0, x=1/2 exactly (square touches container edge) -> NOT infeasible', vc.infeasible(bi), False)
bi2 = B(X(500000) - 1, X(500000) - 1, X(1000000), X(1000000), 0, 0, 0)
t('t=0, x=1/2 - 1 unit -> infeasible', vc.infeasible(bi2), True)
bi3 = B(X(500000), X(500000), X(1000000), X(1000000), t34, t34, 0)     # t=3/4: h = 1.75/2.5 = 0.7 > 0.5
t('t=3/4, x=1/2 -> infeasible (h=0.7)', vc.infeasible(bi3), True)
bi4 = B(X(700000), X(700000), X(1000000), X(1000000), t34, t34, 0)     # x = 0.7 = h exactly
t('t=3/4, x=0.7=h exactly -> NOT infeasible', vc.infeasible(bi4), False)
bi5 = B(X(700000) - 1, X(700000) - 1, X(1000000), X(1000000), t34, t34, 0)
t('t=3/4, x=0.7 - 1 unit -> infeasible', vc.infeasible(bi5), True)
bi6 = B(X(500000), X(700000), X(1000000), X(1000000), -t34, t34, 0)    # t straddles 0 -> u=0 -> h=1/2 -> x1=0.7 not < 1/2
t('t in [-3/4,3/4] straddling 0, x1=0.7 -> NOT infeasible (u=0)', vc.infeasible(bi6), False)
bi7 = B(X(500000), X(699999), X(1000000), X(1000000), t34, ST, 0)      # u=3/4, x1 < 0.7 -> infeasible
t('t in [3/4,1], x1=0.699999 -> infeasible', vc.infeasible(bi7), True)
# --- triangle: side exactly 1 must be rejected -------------------------------------------
orig = vc.POINTS
def with_points(pts):
    vc.POINTS = tuple(pts) + orig[len(pts):]
tri = vc.TRIANGLES[0]        # (0,1,4)
small = B(X(400000), X(600000), X(100000), X(300000), -ST, ST, 0)   # centre box [0.4,0.6]x[0.1,0.3]
with_points([(0, 0), (10**7, 0), None, None, (5 * 10**6, 5 * 10**6)]); vc.POINTS = tuple(x if x is not None else orig[i] for i, x in enumerate(vc.POINTS))
t('triangle side exactly 1 (other sides 0.707) -> rejected', vc.triangle_covers(0, small), False)
vc.POINTS = ((0, 0), (10**7 - 1, 0)) + orig[2:4] + ((5 * 10**6, 5 * 10**6),) + orig[5:]
t('triangle side 1 - 1e-7 -> accepted (box inside)', vc.triangle_covers(0, small), True)
walk.PTS = [(Fr(x, PD), Fr(y, PD)) for x, y in vc.POINTS]
t('oracle agrees (side 1-1e-7)', walk.triangle_covers_exact(0, walk.box_frac((small.x0, small.x1, small.y0, small.y1, small.t0, small.t1))), True)
walk.PTS = [(Fr(x, PD), Fr(y, PD)) for x, y in ((0, 0), (10**7, 0)) + orig[2:4] + ((5 * 10**6, 5 * 10**6),) + orig[5:]]
t('oracle: side exactly 1 rejected', walk.triangle_covers_exact(0, walk.box_frac((small.x0, small.x1, small.y0, small.y1, small.t0, small.t1))), False)
# reversed orientation triangle handled
vc.POINTS = ((0, 0), (5 * 10**6, 5 * 10**6)) + orig[2:4] + ((10**7 - 1, 0),) + orig[5:]
t('same triangle listed clockwise -> accepted', vc.triangle_covers(0, small), True)
# centre box touching triangle edge exactly: edge from (0,0) to (1-1e-7,0) is y=0; box y0=0
touch = B(X(400000), X(600000), 0, X(300000), -ST, ST, 0)
t('centre box corner exactly on triangle edge -> rejected', vc.triangle_covers(0, touch), False)
touch2 = B(X(400000), X(600000), 1, X(300000), -ST, ST, 0)
t('centre box 1 unit strictly inside -> accepted', vc.triangle_covers(0, touch2), True)
# degenerate (collinear) triangle
vc.POINTS = ((0, 0), (5 * 10**6, 0)) + orig[2:4] + ((9 * 10**6, 0),) + orig[5:]
t('collinear triangle -> rejected for any box', vc.triangle_covers(0, small), False)
vc.POINTS = orig
print('FAILED:', sum(1 for n, g, w in res if g != w), 'of', len(res))
