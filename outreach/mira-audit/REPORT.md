# Adversarial audit of Mira-acc/17squares (s(17) > 4.468292)

Audited: `https://github.com/Mira-acc/17squares` at commit
`0872d3ac9a95bb4f8f628c8ee255d76eb27d6c2f` ("Publish exact lower bound s(17) > 4.468292",
2026-08-11).  Sibling repo `stanislavfort/17squares` at `853f7ee61e7d37c8284a3fe130d79831140ad507`
was given a shorter pass at the end (section 7).

Auditor: Claude (Fable 5), for evanbd@gmail.com, 2026-08-25, ~1.5 h wall clock.
Working tree: `/tmp/mira-audit/` (`17squares/` = clone, `fort/` = sibling clone, `work/` = all
scripts, mutants, outputs referenced below).  Nothing under
`/home/evand/math/square-packing/s12` was touched.

Toolchain: g++ 14.3.0, Boost 1.87 (via `nix-shell -p boost`; headers are not in `/usr/include`
on this machine), Python 3.13.11, xz, 32 cores.

---

## 1. What the proof is, in my own words

### (a) The exact mathematical claim

Let s(17) be the least side of a square containing 17 pairwise interior-disjoint unit squares
(any orientation).  Claim: **s(17) > L := 4468292/1000000 = 4.468292**.

Proved via: there are 16 rational points P (denominator 10^7) in [0,L]^2 such that *every* unit
square U with U ⊆ [0,L]^2 (closed containment) has P ∩ int(U) ≠ ∅.  Then 17 interior-disjoint
squares would each own a distinct interior point (a point in two interiors contradicts
interior-disjointness), which is impossible with 16 points.  So no packing exists at side L;
a packing at side L' ≤ L would also be a packing at side L, so none exists for L' ≤ L; the
minimum defining s(17) is attained (compactness), so s(17) ≠ L, hence s(17) > L.

### (b) Open/closed convention and disjointness

*Container*: closed, [0,L]^2.  Squares must satisfy h(t) ≤ x ≤ L − h(t) (and same for y) with
h(t) = (1+|t|)/(2√(1+t²)) the axis-parallel half-extent.  A square exactly touching the
container edge is feasible (the infeasibility test is a strict `<`, so such poses are *not*
discarded — verified in tests below).

*Witness*: the point must lie in the **open** square (strict inequalities
4(Δx + tΔy)² < 1+t² and 4(−tΔx + Δy)² < 1+t²).  Pigeonhole then only needs "interior-disjoint",
i.e. int(U_i) ∩ int(U_j) = ∅, which is exactly the standard packing condition.  A point on the
boundary of a square is *not* a witness for it.  This is the correct convention for pigeonhole
(the paper explicitly notes boundary witnesses could be shared).

### (c) Pose-space box and coverage of all placements

Pose = (x, y, t) with (x,y) the centre and t = tan θ.  Root box B₀ = [1/2, L−1/2]² × [−1, 1]
(closed).  Coverage argument: a unit square is invariant under rotation by π/2, so every
orientation is represented by some θ ∈ [−π/4, π/4], i.e. t ∈ [−1, 1] (closed, so ±45° included).
Containment forces x ∈ [h(t), L−h(t)] ⊆ [1/2, L−1/2] since h(t) ≥ 1/2.  So every feasible pose
is in B₀.  The rotation convention (rotate Δ by −θ into the square frame) is consistent between
h(t) and the point test; since the whole of [−π/4, π/4] is covered, the sign convention could
not matter anyway.  I checked h is nondecreasing in |t| on [0,1] (d/dt of (1+t)²/(1+t²) is
2(1+t)(1−t)/(1+t²)² ≥ 0), which is what the infeasibility test relies on.

### (d) Leaf-kill predicates and the exact arithmetic

Scales: centres on grid 1/S_x with S_x = 10^6·2^40; t on grid 1/S_t with S_t = 2^40; points
on grid 1/D with D = 10^7.  All comparisons are on cleared-denominator integers.

* **Infeasible (op 0)**: with u = min|t| over [t0,t1] (0 if the interval straddles 0), the box is
  infeasible if x1 < h(u) or L−x0 < h(u) or y1 < h(u) or L−y0 < h(u).  Implemented as
  4A²(S_t² + U²) < S_x²(S_t + U)² with A ≥ 0.  Correct: h(t) ≥ h(u) on the box, so x ≤ x1 < h(u)
  ≤ h(t) means the square pokes out.  Strict, so touching poses are not killed.
* **Point (ops 1..16)**: interval enclosure of A = Δx + tΔy and B = −tΔx + Δy over the box, with
  Δx ∈ [px−x1, px−x0], Δy likewise, and the bilinear terms bounded by the min/max of the four
  corner products (exact for a bilinear form on a box).  M_A = max(|A_lo|,|A_hi|).  Accept iff
  4M_A² < 1+u² and 4M_B² < 1+u², with u = min|t| (1+u² ≤ 1+t² on the box).  Integer form:
  4·M² < (S_t²+U²)·D²·S_x².  Sound and strict.
* **Triangle (ops 20..37)**: the strict triangle-piercing lemma (three points with pairwise
  distance < 1; if a unit square's centre is strictly inside the triangle, a vertex is strictly
  inside the square).  I re-proved the lemma independently (cone argument: the origin strictly
  inside forces two vertices into opposite closed cones of the diagonals; if neither is in the
  open square their x- (or y-) coordinates differ by ≥ 1, contradiction).  The checker verifies
  (i) all three squared edge lengths < D² (strict, so distance exactly 1 is rejected), (ii) the
  triangle is oriented CCW (swap if cross < 0; a collinear triple can never pass (iii)), and
  (iii) all four corners of the centre rectangle [x0,x1]×[y0,y1] are strictly left of every
  directed edge (cross > 0).  Since the edge functions are affine, positivity at the four
  corners gives positivity on the closed rectangle.  The t-interval is irrelevant.  Correct.

### (e) What each checker checks and what it trusts

All three checkers (`verify_certificate.cpp` (i128/int256), `verify_certificate_bigint.cpp`
(cpp_int), `verify_certificate.py` (Python int)) implement the **same algorithm**: a stack-based
preorder walk.  The certificate file is *only* the byte tree; **the 16 points, 18 triangles,
L, the scales and the root box are compiled into each checker** (and listed in `points.json`).
I confirmed all four copies agree (script in the transcript; also all 18 triangles have edge² ∈
[0.99999917, 0.99999944], i.e. every edge is within 4·10^-7 of the limit 1 — the triangles are
*tight*).

* **Cover, gaps, overlaps**: the format makes gaps impossible.  A leaf opcode applies to
  whatever box is on top of the stack; a split replaces a box by its two closed halves
  [x0,m] ∪ [m,x1] with m the integer midpoint (rejected if m coincides with an endpoint:
  "grid exhausted").  The walk terminates when the stack is empty, then `cursor == size`
  (trailing bytes) and #leaves = #splits + 1 (redundant given the stack traversal, but
  harmless) are checked.  No byte in the file can describe a box; so "remove a leaf" or
  "duplicate a leaf" just shifts the interpretation of later bytes onto the wrong boxes.
  This is structurally sound.  (C++ `/` truncates and Python `//` floors, which could give
  different midpoints for odd negative t-sums; but t-interval lengths are powers of two so the
  sums are always even, and either midpoint rule yields a valid cover anyway.)
* **Leaf claims**: every leaf predicate is recomputed from the box; opcodes are only
  *claims* (which point/triangle to try).  Nothing from the file is trusted.
* **Trusted**: the compiled-in constants, the lemma, the pigeonhole/compactness paragraph, the
  C++ compiler / Python.  The fast checker additionally trusts a fixed-width overflow analysis
  that is *not written down anywhere* (see finding R3); the two bigint checkers do not.
* **"Three independent checkers"** is overstated: they are transliterations of the same
  ~150 lines, share every constant and the same interval-enclosure design.  A shared
  conceptual error would pass all three.  That is why section 5 (my own re-derivation in
  exact rationals) matters.

### (f) Input-validation surface

Tiny: one command-line path (defaults to `square17_lb_4p468292.cert` in cwd), file read whole
into memory, one byte per node.  Rejected: early EOF, unknown opcode (≥ 38), grid exhaustion,
false leaf, trailing bytes.  Missing file → "cannot open", exit 2 (C++) / `FileNotFoundError`
traceback, exit 1 (Python).  There is no header, magic, point list, or n in the file, so most
"malformed point data" tests from the task list are **not applicable at the file level** and
were done as *source-level* variants instead (section 3.2).  The box geometry cannot be
influenced by the file, so the fixed-width arithmetic in the fast checker cannot be pushed out
of range by any file.

---

## 2. Build and run on the shipped certificate

| step | result | time |
|---|---|---|
| `sha256sum -c archive.sha256` (xz) | OK, `a349b81e…` | — |
| `xz -dc` → 122,626,747 bytes, SHA-256 `2838f315…` | matches VERIFY.md / paper | 0.2 s |
| `verify_certificate.cpp` (fast) | `CERTIFICATE_VALID_4P468292`, exit 0, stats exactly as claimed (nodes 122626747, split 61313373, point 33762069, tri 483875, inf 27067430, depth 74) | **8.2 s**, 134 MB |
| `verify_certificate_bigint.cpp` | `BIGINT_CERTIFICATE_VALID_4P468292`, same stats | **42 s** |
| `verify_certificate.py` | `PYTHON_INTEGER_CERTIFICATE_VALID_4P468292`, same stats | **6 min 23 s** |
| `generate_certificate.cpp` regeneration | byte-identical to the archive (`cmp` clean, same SHA) | 3 min 6 s |
| shipped `tests/rejection_tests.sh` | `REJECTION_TESTS_PASSED_4P468292` | <1 s |

All claims in VERIFY.md / AUDIT.md about hashes and statistics are reproduced.

---

## 3. Adversarial tests

Legend: **REJECT** = clean rejection with the expected message (exit 1); **VALID** = accepted
(exit 0); **ERROR** = refused to open (exit 2); **CRASH** = abnormal termination.
"Right reason" was checked by reading each message (column "message").

### 3.1 File-level mutations of the certificate (all 46 in `/tmp/mira-audit/work/mut/`)

Run through the fast and bigint checkers; the Python checker was run on the 32 that reject in
the first ~700k nodes and skipped ("—") for the late-rejecting ones (it needs ~6 min per
full walk; the C++ checkers execute identical logic on those).

| mutation | fast | bigint | python | message (fast) |
|---|---|---|---|---|
| empty file | REJECT | REJECT | REJECT | node 0: early EOF |
| missing file | ERROR(2) | ERROR(2) | exit 1, `FileNotFoundError` | cannot open certificate |
| **a directory as the path** | **CRASH(134)** | **CRASH(134)** | exit 1, `IsADirectoryError` | `terminate called … std::__ios_failure … Is a directory` |
| `/dev/null` | REJECT | REJECT | REJECT | early EOF |
| no argument, no file in cwd | ERROR(2) | ERROR(2) | exit 1, traceback | — |
| single byte 0 (root infeasible) | REJECT | REJECT | REJECT | false infeasible leaf |
| single byte 1 (root covered by p1) | REJECT | REJECT | REJECT | false point leaf |
| single byte 20 (root covered by tri 0) | REJECT | REJECT | REJECT | false triangle leaf |
| byte 38 (first non-existent triangle) | REJECT | REJECT | REJECT | unknown opcode |
| byte 255 | REJECT | REJECT | REJECT | unknown opcode |
| split then EOF | REJECT | REJECT | REJECT | early EOF |
| split with one child | REJECT | REJECT | REJECT | node 2: false infeasible leaf |
| 200 × x-split | REJECT | REJECT | REJECT | node 62: x grid exhausted |
| 200 × t-split | REJECT | REJECT | REJECT | node 42: t grid exhausted |
| 100 × (x,y,t) splits | REJECT | REJECT | REJECT | node 126: t grid exhausted |
| 500 MB of x-splits (resource test) | REJECT | REJECT | — | node 62: x grid exhausted (no hang, no OOM) |
| truncated to half | REJECT | REJECT | REJECT | node 61313373: early EOF |
| last byte removed | REJECT | REJECT | — | node 122626746: early EOF |
| one 0 byte appended | REJECT | REJECT | — | trailing bytes |
| one split byte appended | REJECT | REJECT | — | trailing bytes |
| file concatenated with itself | REJECT | REJECT | — | trailing bytes |
| corrupt mid byte (61313374: op 0→1) | REJECT | REJECT | — | false point leaf |
| mid byte 0→17 (leaf→split) | REJECT | REJECT | — | node 61313391: false point leaf |
| mid byte 0→20 | REJECT | REJECT | — | false triangle leaf |
| mid byte 0→38 / →255 | REJECT | REJECT | — | unknown opcode |
| mid split 19→0 (split→leaf) | REJECT | REJECT | — | false infeasible leaf |
| remove first point leaf (gap) | REJECT | REJECT | REJECT | node 38: false point leaf |
| duplicate first point leaf (overlap) | REJECT | REJECT | REJECT | node 22: false point leaf |
| remove / duplicate a mid-file leaf | REJECT | REJECT | — | false infeasible leaf |
| remove / duplicate the root split | REJECT | REJECT | REJECT | false point leaf |
| point leaf 1→2, 1→16 | REJECT | REJECT | REJECT | false point leaf |
| point leaf 1→0, 1→20 | REJECT | REJECT | REJECT | false infeasible / triangle leaf |
| point leaf 3→4 (offset 678565) | REJECT | REJECT | — | node 678566: false point leaf |
| triangle leaf 0→1, 0→17 (unused tri) | REJECT | REJECT | REJECT | false triangle leaf |
| triangle leaf →p1, →inf | REJECT | REJECT | REJECT | false point / infeasible leaf |
| infeasible leaf →p1, →tri0 | REJECT | REJECT | REJECT | false point / triangle leaf |
| root split t→x; second split x→y | REJECT | REJECT | REJECT | false point / infeasible leaf |
| point leaf → split; split → leaf | REJECT | REJECT | REJECT | false infeasible / point leaf |
| every point index k → k mod 16 + 1 | REJECT | REJECT | REJECT | node 21: false point leaf |
| every triangle leaf → infeasible | REJECT | REJECT | REJECT | node 256: false infeasible leaf |

No mutated file was accepted.  No hang.  One crash (directory), robustness only.

### 3.2 Source-level variants

(points / triangles / L / box edited in `lower_bound_common.hpp`, fast checker rebuilt, run
on the shipped certificate; `/tmp/mira-audit/work/var/`)

| variant | verdict | first failure |
|---|---|---|
| drop point 4 (index 3, 10.2 M leaves) — moved to (−1,−1) | REJECT | node 40347749: false point leaf |
| drop point 1 (index 0, only 839 leaves) | REJECT | node 21 |
| point 2 := point 1 (duplicate) | REJECT | node 177 |
| point 4 moved +1 unit = +1e-7 in x | REJECT | node 40350181 |
| point 4 moved −1e-7 | REJECT | node 40948509 |
| point 4 moved +1e-4 / +1e-2 / +0.05 | REJECT | node 40347749 |
| point 4 to x = 0 (container edge) | REJECT | node 40347749 |
| point 4 to x = L | REJECT | node 40347749 |
| L inflated by 1e-6 (4.468293) | REJECT | node 9275 |
| L inflated to 4.5 | REJECT | node 242 |
| L deflated by 1e-6 (4.468291) | REJECT | node 9658 (the tree geometry is tied to L; a weaker claim is *not* automatically accepted) |
| L deflated to 4.46 / 4.40 | REJECT | node 182 / 177 |
| root t-range [0,1] instead of [−1,1] | REJECT | node 15: false infeasible leaf |
| root t-range [−1/2,1/2] | REJECT | node 31 |
| root centre box widened to [0.4, L−0.5] | REJECT | node 21 |
| triangle 0 := (0,1,2) (an edge > 1) | REJECT | node 256: false triangle leaf |
| edge check `>=` weakened to `>` | VALID | (expected: shipped edges are all < 1; see 3.4) |

Notes: the certificate has **zero slack for point 4 at the 10^-7 grid** — moving it one unit in
either direction breaks a leaf.  "n = 18" / "n = 16" are **not testable**: n is not a checker
input; the checker proves the 16-point unavoidability statement and the pigeonhole is in the
paper (the printed "consequence: s(17) > …" line is a hard-coded string).  Points outside the
container / negative coordinates are not *validated* by the checker, but they cannot make the
proof unsound: an outside point simply never witnesses anything and its leaves fail (as the
(−1,−1) test shows); pigeonhole does not care where the 16 points are, only that there are 16.

### 3.3 Mathematical edge cases at the predicate level

Unit tests calling the checkers' predicates directly (`predicate_tests.py` for the Python
checker, `harness.cpp`/`harness2.cpp` for the fast checker's i128/int256 code path), each
cross-checked against my own exact-`Fraction` implementation.  30 Python cases + 19 C++ cases,
**all pass**, in particular:

| case | expected | Python | fast C++ |
|---|---|---|---|
| t=0, point exactly on a square edge (Δx = 1/2) | not inside | ✓ | ✓ |
| … centre moved 1 grid unit (2^-40·10^-6) inward / outward | inside / not | ✓ | ✓ |
| t=0, point exactly on a corner | not inside | ✓ | ✓ |
| t=3/4 (exact on the 2^-40 grid), point exactly on the rotated edge (4A² = 1+t² exactly) | not inside | ✓ | ✓ |
| … 1 unit inward | inside | ✓ | ✓ |
| Δx reaching exactly 1/2 with t ∈ [−1,1] (u = 0) | not inside | ✓ | ✓ |
| same Δx with t ∈ [1/2,1] (accepted via 1+u² = 5/4) | inside | ✓ | ✓ |
| t=0, x = 1/2 exactly (square touching the container) | **not** infeasible | ✓ | ✓ |
| t=0, x = 1/2 − 1 unit | infeasible | ✓ | ✓ |
| t=3/4, x = h(3/4) = 0.7 exactly / −1 unit | not / infeasible | ✓ | ✓ |
| t ∈ [−3/4, 3/4] straddling 0, x1 = 0.7 | not infeasible (u = 0) | ✓ | ✓ |
| t ∈ [0, 3/4], x ∈ [0.5, 0.6] | not infeasible (feasible at t = 0) | — | ✓ |
| triangle with one side **exactly 1** (others 0.707) | rejected | ✓ | ✓ |
| same with side 1 − 10^-7 | accepted | ✓ | ✓ |
| triangle listed clockwise | accepted (reoriented) | ✓ | — |
| centre-box corner exactly on a triangle edge | rejected | ✓ | ✓ |
| centre box 1 unit inside | accepted | ✓ | ✓ |
| box with two corners inside, one outside | rejected | — | ✓ |
| collinear triangle | rejected | ✓ | — |

Strictness is enforced exactly in all three places (point-in-open-square, edge < 1,
centre strictly inside the triangle), and non-strictness where it must be (container
containment).

The t-range questions: the root box is [−1,1] closed; the shipped tree splits t first at 0, so
no leaf strictly straddles t = 0 (1,601,317 leaves have an endpoint at 0; 827 leaves touch
t = −1 and 827 touch t = +1, a symmetric count).  All of these were re-verified exactly
(section 5).  [−1,1] is the right range by the π/2 symmetry (section 1c); the closed endpoints
mean the 45° orientation is covered twice, which is harmless.

### 3.4 Mutation testing of the *checker* (how strong are the shipped rejection tests?)

I injected ten bugs into the fast checker and ran (i) the shipped certificate, (ii) the repo's
own `tests/rejection_tests.sh`, (iii) my 45 file mutations, (iv) my predicate boundary tests.

| seeded bug | shipped cert | repo's rejection tests | my file mutations | my boundary tests |
|---|---|---|---|---|
| point test `<` → `<=` (accepts boundary points) | VALID | **PASS (bug not detected)** | 45/45 rejected (not detected) | **detected** (5 cases) |
| point test uses max\|t\| instead of min\|t\| (unsound) | VALID | **PASS** | not detected | **detected** |
| infeasible `<` → `<=` (kills touching poses) | VALID | **PASS** | not detected | **detected** (2) |
| infeasible uses max\|t\| (unsound) | VALID | **PASS** | not detected | **detected** |
| triangle edge `>=` → `>` (allows edge = 1) | VALID | **PASS** | not detected | **detected** |
| triangle corner `<= 0` → `< 0` (allows centre on edge) | VALID | **PASS** | not detected | **detected** |
| triangle tests only the x0 corners (unsound) | VALID | **PASS** | not detected | **detected** |
| trailing-bytes check removed | VALID | **PASS** | detected (3/45 accepted) | n/a |
| full-tree identity removed | VALID | PASS (redundant check; harmless) | not detected | n/a |
| bilinear term dropped from the point enclosure | REJECT | PASS | — | — |

So the repository's four rejection tests (empty, opcode 255, "1", "17") would not notice
*any* of seven soundness bugs in the leaf predicates.  Neither would generic file corruption
tests (mine included) — corrupted trees fail for gross reasons long before a boundary case
matters.  Only exact-boundary predicate tests catch them.  **This is a gap in the test suite,
not a bug in the shipped code** (the shipped predicates pass all boundary tests), but it is
the same lesson the s12 work learned: the suite must contain inputs that a *slightly wrong*
checker would accept.

---

## 4. Findings, ranked

### Soundness: none found.

I could not make any checker accept a false certificate, and I did not find a mathematical
gap in the lemma, the enclosures, the box, or the pigeonhole step.  Every rejection was for
the right reason.  The strict/non-strict inequalities are exactly where they need to be.

### Robustness

**R1. Both C++ checkers abort (SIGABRT, exit 134) when the path is a directory.**
Reproduced twice each.
Reproducer: `./verify_fast /tmp` → `terminate called after throwing an instance of
'std::__ios_failure' … basic_filebuf::underflow error reading the file: Is a directory`.
Root cause: `verify_certificate.cpp:14` / `verify_certificate_bigint.cpp:61` construct
`std::vector<unsigned char> cert((std::istreambuf_iterator<char>(in)), {})` *outside* the
`try` block; `ifstream` opens a directory successfully on Linux and the read throws.
Not a verdict, so not unsound, but a crash is not a rejection.  Fix: read inside the `try`,
or `stat()` the path.  (Same defect class as s12's finding 3.)

**R2. The rejection test suite is too weak to detect predicate bugs** (section 3.4, table).
Four tests, all gross-structure.  It also treats *any* non-zero exit as a pass (`if
"$CHECKER" "$file"; then fail`), so a segfaulting checker would pass it.  Suggest: add the
exact-boundary cases of section 3.3 (they are cheap: tiny hand-built boxes), assert on the
message text, and distinguish exit 1 from crashes.  My scripts can be lifted directly:
`/tmp/mira-audit/work/predicate_tests.py`, `harness.cpp`, `harness2.cpp`.

**R3. The fast checker's fixed-width overflow analysis is unwritten and the margins are
moderate.**  With the shipped constants I computed: int64 `b.x0 + b.x1` in `split_box` ≤
8.73e18 vs 9.22e18 (5.7 % margin; overflows if the header were reused with L > 4.694303);
i128 `|A0|,|A1|` ≤ 7.4e37 vs 1.70e38 (2.3×); int256 `4·MA²` ≤ 2.2e76 vs 5.8e76 (2.7×;
would overflow for adversarial points at L ≳ 4.9).  None is reachable from the certificate
file, so this is a reuse hazard (Fort's repo already reuses this header), not a defect in this
proof; the two bigint checkers are immune.  Suggest a comment or `static_assert`-style bound
check in the header.

### Cosmetic

* C1. The Python checker reports errors as uncaught tracebacks (exit 1) rather than a
  `REJECTED` line; harmless, but scripts grepping for a marker should know.
* C2. "Three independent checkers" / "separately implemented": they are transliterations of
  one algorithm with shared constants; independent *re-derivation* is what my section 5 adds.
* C3. Triangle 17 = (11,14,15) is never used in the certificate (0 leaves); point 1 is used by
  only 839 leaves.  Not wrong, just dead weight in the trusted core.
* C4. The shipped tree splits t at 0 first, so the interesting u = 0 case (t straddling 0) is
  only exercised at the root; the predicate is still correct for it (tested directly).

---

## 5. Independent re-verification of leaf kills (exact rationals)

`/tmp/mira-audit/work/walk.py` is my own walker + predicates written from PROOF.md/main.tex
(not from their code), using `fractions.Fraction` (true rationals, no denominator clearing;
√ avoided by comparing squares of non-negative quantities).

* Full walk of the tree: node counts and per-type counts identical to all three checkers
  (split 61,313,373; point 33,762,069; triangle 483,875; infeasible 27,067,430; depth 74).
* Leaves re-evaluated exactly, **0 failures** in:
  * **all 483,875 triangle leaves**;
  * **all 1,654 leaves touching t = ±1**;
  * 16,244 (1 %) of the leaves with a t-endpoint at 0;
  * ~20,000 uniformly random leaves (two seeds: 1,935 and 17,898; includes 764 leaves touching
    the root box edge, ~9,800 infeasible, ~12,000 point leaves).
* Boundary predicate cases of 3.3 all agree between my oracle and both their Python and C++
  implementations.

This is ~0.85 % of all leaves; the rest were checked by their three checkers only.  A full
exact-Fraction pass would take a few hours of CPU and was outside the time box, but given the
agreement on every triangle leaf, every extreme-t leaf and ~20k random leaves, plus the
structural argument that the enclosure is a correct over-approximation, I consider the
sampled check adequate.

---

## 6. Things I could not test, and why

* **n as a parameter / "claimed for n = 18 or 16"**: the checker has no n; the pigeonhole
  lives in the paper.  The step "16 points ⇒ no 17 squares" is one line and I checked it by
  hand.
* **Coordinates non-numeric / outside the box / count mismatch / overflow via the file**: no
  point data is in the file.  Tested at source level instead (3.2); overflow characterised
  analytically (R3).
* **A certificate whose leaf lies *exactly* on a predicate boundary** (to distinguish `<`
  from `<=` at tree level): with the fixed dyadic grid and fixed points, no leaf of the
  shipped tree reaches equality (a `<=` mutant still verifies the shipped file), and building
  a *valid-elsewhere* tree that isolates such a box would need every sibling box to be a valid
  leaf as well.  Strictness was therefore established at the predicate level (3.3), which is
  where the `<` actually lives.
* **Full exact-rational re-verification of all 61 M leaves** (time box; see section 5).
* **Compactness / attainment of the minimum**: standard; not mechanised by anyone in this
  line of work, accepted on the paper's argument.
* **Independent proof-checking of the lemma in a proof assistant**: not attempted; I
  re-derived it by hand only.

---

## 7. Sibling: stanislavfort/17squares (commit 853f7ee, `s(17) > 4.456575`)

Same architecture (Mira's earlier header with D = 10^6, no triangles), 21,696,657-node raw
certificate committed directly.  Fast / bigint / Python checkers all accept (1.0 s / 4.5 s /
16 s).  13 file mutations (empty, root leaves, wrong witness, remove/duplicate leaf, mid
corruption, trailing, truncation, opcode 20, all indices shifted) are all rejected for the
right reason by all three.  The same boundary harness (adapted to D = 10^6) passes 13/13 on
his header.  Two robustness notes: (i) **grid exhaustion is an uncaught `std::runtime_error`**
in both of his C++ checkers → `terminate`, exit 134 (e.g. a file of 200 x-split bytes); Mira's
version catches it.  (ii) `MANIFEST.sha256` lists 13 files that are not in the repository
(`.gitignore`, `CHANGELOG_FROM_4p452625.md`, `MESSAGE_TO_MAINTAINER.md`, …) and `README.md`'s
hash does not match, so `sha256sum -c MANIFEST.sha256` fails; the certificate and checker
hashes that matter do match.  His rejection suite (3 tests) has the same weakness as R2.
No soundness issue found there either, but this was a 15-minute pass, not a full audit.

---

## 8. Bottom line (quotable)

I spent about 90 minutes trying to break the three checkers in `Mira-acc/17squares` (commit
0872d3a) and could not.  All three accept the shipped certificate with the published
statistics, the generator reproduces it byte-for-byte, and my own exact-rational
re-implementation written from the proof description agrees on the node counts and on every
one of ~522,000 re-evaluated leaves (all triangle leaves, all leaves touching t = ±1, and a
random sample).  Forty-six file-level mutations (gaps, overlaps, wrong witnesses, truncation,
corruption, garbage) and seventeen source-level variants (points dropped, duplicated, moved by
as little as 10^-7, pushed to the container edge; L inflated or deflated; root box changed)
were all rejected, each for the right reason; exact-boundary unit tests confirm the strict
inequalities (open square, edge < 1, centre strictly inside the triangle) and the non-strict
container test are implemented exactly in both the Python and the i128/int256 code paths.  I
re-proved the triangle-piercing lemma and checked the pose-box coverage argument by hand.
The only defects found are robustness/process ones: both C++ checkers abort instead of
rejecting when handed a directory (the file read sits outside the `try`); the shipped
rejection suite is too weak to detect seeded predicate bugs (seven unsound mutants of the
checker pass it, and it treats any non-zero exit, including a crash, as a pass); and the fast
checker's fixed-width overflow margins (as small as 5.7 % on one int64 sum) are undocumented,
which matters only if the header is reused at larger L, since the file cannot influence them
and the two big-integer checkers are immune.  I found no soundness issue and no reason to
doubt s(17) > 4.468292 beyond the usual caveat that the three checkers are one algorithm
written three times, which is why I re-derived and re-checked it independently.
