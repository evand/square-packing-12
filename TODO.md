# Where this could go next

Ordered by value, with an honest note on what each is worth.

## A. Adopt from the Mira / Fort lineage

**A1. Replace the uniform angle net with exact adaptive subdivision of pose space.**
*This is the single highest-value item.*  Our verifier enumerates angles `θ_k = 2·arctan(k/N)`
and checks a square shrunk to side `σ_k = 1/(cos δ + sin δ)`.  That shrink is not just a
verification detail — it is a **handicap on the certificate**, because the LP must produce weights
valid for slightly-shrunken squares.  Mira's architecture instead subdivides the 3-D box
`[½, L−½]² × [−1, 1]` in `(x, y, t = tan θ)` recursively with exact integer arithmetic and no
shrink at all, so it can certify certificates that are critical to `3×10⁻⁷`; ours needs
`~4×10⁻³` of slack.  Adopting it would remove the handicap, make the scale-to-criticality step
unnecessary, and is plausibly worth most of the remaining `0.02` up to the method's ceiling.

**A2. Add a triangle-witness primitive.**  Their strict triangle-piercing lemma — *if A, B, C have
pairwise distances `< 1`, every unit square centred strictly inside triangle ABC contains one of
them* — is orientation-independent, so it kills whole `t`-columns at once (483,875 triangle leaves
do the work of far more point leaves).  There is a natural weighted analogue: a triangle whose
three vertices carry weights summing to `≥ 1` certifies its whole region for all orientations.
Worth adding both as a verification shortcut **and** as a constraint type in the LP, where it may
produce genuinely better certificates rather than merely cheaper checks.

**A3. Make the independent Python checker exhaustive.**  `xcheck.py` currently samples angle bins.
Mira ships three checkers that each check everything (fast C++, bigint C++, pure Python).  Ours
should too, even if slow.

**A4. Deterministic regeneration, artifact hashes, CI.**  Fort's repo runs `verify_archived.sh` in
GitHub Actions on every push; Mira publishes SHA-256 of both compressed and raw certificates.
Cheap to add, and it is what makes a claim auditable rather than assertable.

**A5. Publish `points.json` alongside the plain-text format.**  Their self-describing schema is
better than our bare integer file; add a `weights` field and a `weight_denominator`, and our data
becomes readable by anyone in either family.

## B. Push the bound

**B1. Pin down the ceiling.**  By LP duality the method dies where the fractional packing number
`ν_f(s)` reaches 12; we estimate `s ≈ 3.95–3.96` from partial runs.  Worth computing properly — it
tells everyone, including us, exactly where this technology stops.

**B2. Reach the ceiling.**  With A1 in place, LP runs at `s = 3.94–3.95` with finer cells should
close most of the remaining `0.02`.  Compute, not mathematics.

**B3. Beat the ceiling — certificate + case analysis.**  The only route to `s(12) = 4` by this
technology, and the genuinely novel research direction.  When the total weight `W` sits just above
12, the excess `W − 12` bounds the *entire* packing's slack: since each of the 12 squares captures
`≥ 1`, at most `(W − 12)/δ` of them can capture `≥ 1 + δ`.  So nearly every square must sit in a
near-binding placement.  Then ask a much smaller question: **how many interior-disjoint unit
squares can simultaneously occupy the low-coverage region?**  If that number is below 12, done.
This is Bentz's layered case analysis, mechanised, with the LP supplying the case split.

**B4. Other open `n`.**  `n = 11` probably gains nothing (`ν_f` reaches 11 well below the current
3.788854 bound), but the `k² − 4` family — `n = 21, 32, 45` — has the same "just below a perfect
square" structure that makes `n = 12` work, and nobody has run it.

## C. Verification hardening

**C1. Extend the Lean development beyond the reduction.**  Lean currently proves *unavoidable set
of weight `W` ⟹ at most `W` squares*, which is the mathematical core but not the computation.
The angle-net inclusion lemma (a unit square contains the concentric `σ`-square at a nearby angle)
is ordinary geometry and very formalisable.  The exhaustive sweep is the hard part — plausibly
`native_decide` on the 56-point certificate, almost certainly not on the 788-point one.

**C2. More rejection tests.**  Seven now.  Add: non-symmetric sets (exercise the `[0,90°)` path),
points outside the container, zero-weight and negative-weight inputs, malformed headers,
denominators that do not divide the container side.

## D. Communication

**D1. Issue on `Mira-acc/17squares` and `stanislavfort/17squares`** — offer the cross-check we ran
(independent implementation, different architecture, exact rational confirmation of their point
set on the axis-aligned slice, plus the `3×10⁻⁷` criticality measurement), and tell each family
the other exists.  Mira's paper cites neither Burns nor Massaccesi; neither blog cites Mira or
Fort.  They are working in parallel and unaware.

  While there: **ask Mira to add a LICENSE file.**  The repo has none.  That does not affect
  citing the theorem or reusing the point data (facts, not expression), but it does leave the
  status of the checker source ambiguous for anyone wanting to adapt it.  A one-line request,
  trivial for them to act on, useful to everyone downstream.

**D2. Tell Burns and Massaccesi** — we are downstream of their idea, and `n = 12` is a case they
did not try.

**D3. DS7 Table 2** is the only place lower bounds for `s(n)` are tabulated anywhere, and it has
not been updated since 2009; it still lists Green's 4.4452 for `n = 17`, so *none* of the four
2026 results are recorded.  Route: `github.com/erich-friedman/erich-friedman.github.io` (issues
open, outside PRs merged) or Friedman directly.

**D4. Ellsworth's tables** track best-known *packings* (upper bounds) and have no lower-bound
column — so our result has no home there as things stand.  Worth asking whether he wants one.

**D5. Collate best-known lower bounds somewhere, with certificates attached.**  *Lower priority,
but a real gap and a service to the field.*  Right now:

* Ellsworth's tables record best-known **packings** and mark which are **proven optimal** — so a
  proof of `s(12) = 4` would flip that entry and is submission-worthy there, but an intermediate
  bound like `3.931795` has no home in them at all;
* DS7 Table 2 is the only lower-bound table anywhere, and has not moved since 2009;
* the four 2026 results (Fort, Mira, Burns, Massaccesi) are recorded nowhere, and the two families
  producing them do not cite each other.

A plain, well-cited table of best-known lower bounds — each row carrying a machine-checkable
certificate and a verifier that reproduces it — would fix all three at once.  It is mostly
curation rather than research, which is exactly why nobody has done it.  Natural shape: a repo
with one directory per `n`, the `points.json`-style certificate, and CI that re-verifies every
entry on push, so the table cannot rot the way DS7 did.
