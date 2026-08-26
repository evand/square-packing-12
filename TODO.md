# Where this could go next

## Status (2026-08-25)

Bound now `s(12) >= 15680/3951 = 3.968616` (was 3.931795), from re-optimising weights with
the exact verifier as separation oracle plus column generation (`search/TIGHTEN.md`); the
certificate at the old bound shrank from 788 to 224 points.  Column generation at 3.9696 no
longer gets below 12, so **this method is exhausted to within ~0.001** — B2 is effectively done
and A1 (removing the σ-shrink) is now worth at most that much.  Everything past here is B3.
Also new: a uniform certificate `s(12) >= 35/9` (81 points, 7 per square,
`search/uniform/UNIFORM.md`), an exhaustive Python checker, 42 rejection tests that found and
fixed two verifier soundness bugs, reproducible LP search, `points.json` companions, and an
adversarial audit of Mira's checkers (`outreach/mira-audit/`).

## Status (2026-08-23)

Track 0 — **ship** — is done: the repo is published, CI re-verifies every certificate and
runs the rejection tests on every push, certificates are pinned by SHA-256, and the
generation path (LP → scale-to-critical) is documented and scripted, so the bound can be
*reproduced* and not merely *checked*.

Three defects were found and fixed while doing it, all in the credibility-critical docs:

* `VERIFICATION.md` claimed the main certificate verifies at `N = 2000`.  It does not — it
  is rejected up to `N ≤ 4000` (min covered weight `0.998704` at `θ ≈ 20.96°`) and first
  passes at `N = 6000`.  The `1.000002` figure quoted against `N = 2000` was the `N = 6000`
  result.  The bound is unaffected; the log was wrong.  This is the σ-shrink handicap
  biting on our own certificate, and is now recorded as evidence for A1.
* `certificates/FORMAT.md` claimed the 56-point set is critical at `λ = 400/397`
  (container `1520/397`).  It is not: there an axis-aligned square captures only `4/5`,
  stable from `N = 2000` to `N = 200000`.  True critical size is `760/199 = 3.819095`.
* `VERIFICATION.md` pointed at `runs/…` paths that are gitignored and absent from a clone.

Remaining work is the two threads below.

Two independent threads.  They share nothing but the subject, so they can be picked up in either
order, or by different sessions.

**Thread 1 — sharpen the bound by learning from the other machinery.**  Items A1–A2, B1–B3.
The core of it is one substitution: our uniform angle net costs us a `σ`-shrink that is a handicap
on the *certificate*, not just the check.  Mira's adaptive pose-space subdivision has no shrink and
certifies to `3×10⁻⁷` where we need `4×10⁻³`.  Swap that in, add a weighted analogue of the
triangle-piercing lemma, and the remaining ~0.02 up to the `ν_f ≈ 3.95` ceiling should fall out.
Past the ceiling needs B3, which is a genuine research problem.

**Thread 2 — collate, connect, and contribute.**  Items D1–D5.  Note the mechanism differs by
target and "send a PR" is often the *wrong* one:

| target | mechanism | why |
|---|---|---|
| Mira, Fort | GitHub issue | repos are live; issues enabled; cross-check + license ask |
| Burns, Massaccesi | blog comment / Twitter | no repos exist for their certificates |
| Ellsworth (kingbird) | GitHub issue on `Davidebyzero/*` | no repo behind the site, no email anywhere |
| Friedman (DS7 Table 2) | **email**, not PR | no outside PR has ever been merged; he edits by hand |
| `formal-conjectures` | PR | genuinely PR-friendly, and we have Lean to offer |
| a lower-bound registry (D5) | build it | nothing like it exists |

One caution for thread 2.  Everything in this space right now is unrefereed and computer-produced,
including ours, and both n=17 blog authors flag their own numbers "(?)".  Adding a fifth
unrecorded claim is low value; being the one that brings independent cross-checking, rejection
tests, a formal reduction, and a place for results to live is high value.  Lead with the
verification story, not the number.

---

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

**A3. ~~Make the independent Python checker exhaustive.~~  Done — `xcheck.py --all`; see `VERIFICATION.md` 4b.**  `xcheck.py` currently samples angle bins.
Mira ships three checkers that each check everything (fast C++, bigint C++, pure Python).  Ours
should too, even if slow.

**A4. Deterministic regeneration, artifact hashes, CI.**  ~~Fort's repo runs
`verify_archived.sh` in GitHub Actions on every push; Mira publishes SHA-256 of both
compressed and raw certificates.~~  **Done** — `.github/workflows/verify.yml` runs the full
`verify.sh` plus a hash check on every push and monthly; `certificates/SHA256SUMS` pins both
artifacts; `search/scale_to_critical.py` reproduces the scaling step.  Closed: `lp_search.py --iters --seed` is
bit-reproducible on one machine and `--dump-lp`/`--resolve` archive and replay the exact LP
(`search/REPRODUCIBILITY.md`); cross-machine identity is not claimed.

**A5. ~~Publish `points.json` alongside the plain-text format.~~  Done — `certificates/*.json`, `search/export_points.py --roundtrip`.**  Their self-describing schema is
better than our bare integer file; add a `weights` field and a `weight_denominator`, and our data
becomes readable by anyone in either family.

## B. Push the bound

**B1. Pin down the ceiling.**  *Partly done* (`search/CEILING.md`, `search/nu_f.py`): rigorous upper bounds `U(s)` on `ν_f` from scaled exact certificates (12.016 at 3.94, 12.26 at 3.955); rigorous lower bounds from explicit packings are too loose (~10–10.8) to show `ν_f ≥ 12` anywhere below 4, so the proved bracket is still the trivial `[3920/997, 4]`.  Heuristic crossing ≈ 3.94–3.97.  Closing the lower side needs direct packing column generation at finer pitch.  Also found: `ν_f(4) = 16` is an open-convention statement; in the closed convention used here `ν_f(4)` is the left limit.  By LP duality the method dies where the fractional packing number
`ν_f(s)` reaches 12; we estimate `s ≈ 3.95–3.96` from partial runs.  Worth computing properly — it
tells everyone, including us, exactly where this technology stops.

**B2. ~~Reach the ceiling.~~  Done to within ~0.001 (`search/TIGHTEN.md`).**  With A1 in place, LP runs at `s = 3.94–3.95` with finer cells should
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

**C1. Extend the Lean development beyond the reduction.**  The 81-point uniform certificate (`s(12) >= 35/9`, every unit square contains 7 of 81 points) is now the natural `native_decide` target: no weights, one sentence.  Lean currently proves *unavoidable set
of weight `W` ⟹ at most `W` squares*, which is the mathematical core but not the computation.
The angle-net inclusion lemma (a unit square contains the concentric `σ`-square at a nearby angle)
is ordinary geometry and very formalisable.  The exhaustive sweep is the hard part — plausibly
`native_decide` on the 56-point certificate, almost certainly not on the 788-point one.

**C2. ~~More rejection tests.~~  Done — 42 checks; they found two soundness bugs (negative weights unchecked; centre box too small above 45°) and several panics, all fixed and logged in `VERIFICATION.md`.**  Was: seven.  Add: non-symmetric sets (exercise the `[0,90°)` path),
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

**D4. Ellsworth / kingbird — corrected.**  The main squares-in-squares table is upper-bounds-only,
but he *also* hosts an edited copy of the DS7 survey at
https://kingbird.myphotos.cc/packing/squares.html , and **that copy does carry Table 2, the
lower-bound table** — currently still showing Green's `(40√2+19)/17 ≈ 4.4452` for `n = 17` and
Stromquist's `3.7888` for `n = 11`, newest reference 2023.  So there *is* a home for a lower bound
on that domain; it is simply stale.  Practical detail: the page has no email and no submission
policy, and there is no repo behind it — the site is static files under a photo-gallery host, and
the per-packing SVGs (`square-<n>.svg`) *are* the dataset, each carrying its exact constants as
XML entities plus a full attribution chain in XML comments.  The only contact route is a GitHub
issue on one of https://github.com/Davidebyzero 's repos (his `erich-friedman.github.io` fork is
the natural one).  The page also has an Edit Mode ([E] to edit, [S] to download an SVG in the
site's own format) — de facto the submission format for *packings*.

**D4b. Friedman's repo is the wrong mechanism; email is the right one.**  On
`erich-friedman.github.io`: issues are open but unanswered, and **no outside PR has ever been
merged** — Ellsworth's PR #5 was closed unmerged yet its content appeared on the site anyway, so
Erich edits by hand from email.  Route: `erichfriedman68@gmail.com`, mentioning the file path
`papers/squares/squares.html` (Table 2).  His written submission guidelines cover packings, not
lower-bound certificates, so this would be a slightly novel request.

**D4c. Venues that are *not* available.**  OEIS has no sequence for `s(n)` (it is irrational and
mostly unknown), so there is nothing to submit against.  Wikipedia cites DS7 and links kingbird,
and gives no `n = 17` lower bound at all — but a self-published certificate is WP:SPS and would be
reverted; that needs arXiv or the EJC survey first.  MathWorld carries no lower bounds.

**D4d. One venue that *is* contribution-friendly and fits what we already have:**
`google-deepmind/formal-conjectures` — a Lean formalisation repo that accepts PRs, and which
already has issue #646 "Seventeen square packing problem".  We have a Lean development; a
formal statement of the `s(12)` problem plus our proved reduction lemma would be in scope.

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
