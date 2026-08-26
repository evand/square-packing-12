# Draft: issue for Mira-acc/17squares (and, adapted, stanislavfort/17squares)

**Title:** Independent cross-check of the 16-point set, and a pointer to a parallel line of work

Hi — I've been working on the same problem for `n = 12` and ended up cross-checking your
certificate against my own tooling. Three things that might be useful to you.

**1. An independent confirmation, from a different architecture.**
I reimplemented the covering check completely differently from yours: weighted atoms rather than
unweighted points, and instead of a dyadic subdivision of pose space I enumerate rational
rotations `θ_k = 2·arctan(k/N)` and compute, for each, the exact minimum over the *continuum* of
centres by an arrangement sweep in `i128`. Feeding your 16 points into it as unit-weight atoms,
an exact rational computation over axis-aligned unit squares gives a minimum of **1 point per
closed unit square** — consistent with your claim, from an implementation that shares no code,
no language and no algorithm with yours.

**2. A measurement you may find useful: your certificate is critical to `3×10⁻⁷`.**
The largest empty axis-aligned square your point set admits has half-side `0.499999700`, against
`0.5` for a unit square — a slack of `3.0×10⁻⁷`, which matches points placed at coordinates like
`0.9999997`. That is why a uniform angle net cannot verify your certificate: my verifier shrinks
each square by `σ ≈ 1 − 1/N` to cover the gaps between net directions, so it would need
`N > ~1.7·10⁶` bins before it even had a chance, and indeed it still rejects at `N = 2·10⁶`.
Your adaptive subdivision is doing real work here — worth stating explicitly in the paper, since
it is a concrete reason the architecture is necessary rather than merely convenient.

**3. There is a parallel line of work that your paper does not cite, and which does not cite you.**
Two weighted-certificate results on the same problem, from the same weeks:

* Sam Burns, 6 Aug 2026 — `s(17) ≥ 4.4811` —
  https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/
* Gustavo Massaccesi, 21 Aug 2026 — `s(17) ≥ 4.5058` —
  http://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html

They use fractional weights and **closed** squares with a concentric-shrink disjointness argument,
where you use unweighted points and **strict interiors** with pigeonhole. If their claims hold
they are ahead of `4.468292` numerically, though your artifact is by a distance the more
thoroughly verified one. Neither side seems aware of the other.

**Separately, a small request:** would you consider adding a LICENSE file? It doesn't affect
citing the theorem or the point data, but it leaves the status of the checker source ambiguous for
anyone wanting to adapt it — and the architecture deserves to be adapted.

For reference, my `n = 12` work is at https://github.com/evand/square-packing-12 (write-up: https://evand.github.io/square-packing-12/): `s(12) ≥ 15680/3951 = 3.968616…` (and, with equal weights, 81 points every unit square hits 7 of, giving `s(12) ≥ 35/9`), improving
Stromquist's 2003 bound of `2 + 4/√5 ≈ 3.788854` which DS7 still lists. Certificate, exact
verifier, rejection tests, and a Lean proof of the reduction step are all there. Practices I took
from your repo: rejection tests, a self-describing certificate file, and publishing checkers
rather than only claims.
