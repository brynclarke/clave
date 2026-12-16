# Carry eclipse: why `3001 → 1543`, predicted from 120 levels

Day 4's sealed target `3001->1543` is the **third harmonic** `c_rival = 8997 = 3(q-2)` overtaking the deferent `q-2 = 2999`. It is not seed `1`. The unchanged referee certifies it:

```sh
python3 -I -B examples/carry_eclipse.py --mint /tmp/q3001.cert.json   # predict in seconds, referee ~2 min
```

The forecast uses only levels 1–120. `--mint` asks the referee to recompute levels 1542 and 1543 from scratch. `--wav` is a separate experiment that uses the complex disks through the listening cutoff, not the prediction. The certificate proves a reversal at two adjacent levels. Firstness and the absence of a retake within a finite range require the full traces.

## 1. The transfer law

Write `u_t(s) = v_t(c·2^s)`. The referee recursion is

`u_t(s+1) = (e(x_s / q^t) · u_{t-1}(s) + u_t(s)) / 2`, with `x_s = c·2^s mod q^t`.

For fixed `c` in these blocks the measured peak sits at `s ≈ 2t`, with width of order `√t`. The upper lip moves at `log₂q > 2`. At `s = 2t + O(√t)` the phase argument is `c·(4/q)^t·2^{O(√t)}`. The floor `s < 0` (modular inverse powers of two) and the lip near `s = t·log₂q − log₂c` can still inject phase. **Our approximation**, not an identity for the referee, drops negative rays at `T = 120` and replaces subsequent phase factors by 1. Unrolling one step gives weights `2^{-j}` for shifts `j ≥ 1`, i.e. a geometric carry of mean 2 and variance 2. For `m = N − T > 0`,

`û_N(r) = Σ_{s≥0} P_m(r−s) u_T(s)`, where `P_m(y) = binom(y−1,m−1) 2^{-y}` for `y ≥ m`, zero otherwise.

Measured against the referee's exact arithmetic for `T = 120`:

| check | result |
|:--|:--|
| q=3001, largest sum of discarded magnitudes below `s = 0` at `T = 120` | `3.7e-27` |
| q=3001, seeds 2999 and 8997, levels 121–2000 | max relative error `9.6e-16`, argmax ray identical at every level |
| 70 blind traces, levels 121–1600 | max relative error `1.75e-15` |

The following statements are for this transfer model. The small measured residuals are not uniform error bounds over untested seeds or depths.

* **Conserved complex mass.** `Λ_c = Σ_s u_T(s)` is invariant under the ideal, untruncated smoother since `Σ P_m = 1`. Phase cancellation matters: this is not the sum of magnitudes. For each fixed nonzero mass, `Ŵ_N(c) ~ |Λ_c| / √(4πN)`.
* **Eclipse time.** Use complex weights `u_T(s)/Λ_c` to compute the mean `μ_c` and variance `V_c` (no conjugation). At fixed displacement `z`, Stirling expansion gives `P_m(2m+z) = [1 + (7/4 − (z+3/2)²)/(4m) + O(m^{-2})] / √(4πm)`. Thus the asymptotic crest is at `2m + Re μ_c − 3/2`, distance `δ_c` from the nearest integer. Put `Γ_c = (Im μ_c)² − (Re V_c − 2T) − δ_c²`. The common correction cancels:

  `log(Ŵ_N(a)/Ŵ_N(b)) = log|Λ_a/Λ_b| + (Γ_a − Γ_b)/(4N) + O(N^{-2})`.

  If `a` starts below `b` and has the larger mass, it must eventually lead **in this model**. When the two displayed terms oppose one another, a candidate late crossing is

  `N* ≈ (Γ_b - Γ_a) / (4 log|Λ_a/Λ_b|)`.

For q=3001: `|Λ_8997| = 17.112296` and `|Λ_2999| = 17.053765`, a 0.343% mass advantage. Also `Γ_8997 = -192.02` and `Γ_2999 = -170.21`. The first-order law gives `N* = 1591.5`, and a resummed variant gives 1501. The full convolution gives **1543**. A small positive mass advantage has to overcome a larger width penalty. This balance need not predict the first crossing or rule out transient reversals.

## 2. The octave grid: secular eclipse, advanced six levels by the lattice

At 1543 the third harmonic **still has the shorter interpolated crest**, yet wins on the grid. This does not imply an oscillating lead. Two checks explain why the proposed lip reconstructions do not define a unique continuous envelope:

* **Stroboscope.** Over 1511–1575 the fractional headrooms cover the circle with maximum gap 0.0246 octave. But the winning rays are exactly `2n+9` and `2n+10`. Their actual `τ` advances by `log₂3001−2 ≈ 9.551` octaves per level. At 1543 they are **14,717 and 14,714 octaves below** the lip. Folding headroom mod 1 mixes different parts of the profile; after recentering at `2n`, the sampling grid is stationary.
* **Fixed-depth control.** At `m=24`, `L=3`, let `x = 2999·2^53`. Both `x` and `x+3001³` freeze the same first three kicks. They differ by just `1.44e−9` octave but their magnitudes are `0.59895058` and `0.00000133605`. At the congruent point nearest `√2·x` the magnitude is `0.00000206473`; at `2x` (the next true ray) it is `0.59444352`. Changing the higher digits need not interpolate a doubling ray. The certificate contains five points for each seed: `x`, `x+q³`, the congruent points nearest `√2·x` and just below `2x`, and `2x`, with `x=c·2^53`.

**1549 is the first integer depth in this window at which the Gamma-interpolated harmonic crest is higher.** `--envelope` continues the transfer kernel locally to real `r` with `Γ(y)/(Γ(m)Γ(y−m+1))·2^{-y}`. It does not rotate the headroom phase or fit a three-point parabola. An independent degree-eight interpolation of `log|u|` on the nine disk centers around each integer maximum agrees in height within `3e−13` over 1480–1620. At 1543 the crests lie at `3095.2911` and `3096.0407`. Rounding costs the deferent `1.57e−6` and the harmonic `3.0e−8`. This changes a smooth deficit of `1.48e−6` to a grid lead of `5.79e−8`.

**1546 is not a retake.** Write `D_n = W_n(q,3(q−2)) − W_n(q,q−2)`. Direct calls to the unchanged evaluator with `n_max=1546`, subtracting opposite interval endpoints, give

`275749690781111666990420677494220 ≤ 2^128 D_1546 ≤ 275749690796813065750171063713452`.

That is **positive** (`≈ 8.103555094e−7`). The winning exponents are 3101 and 3102. Although fractional headroom rotates, the maxima advance by **two integer rays per level**, not by `log₂q`. As a separate check, for three neighboring magnitudes `a,b,c` centered at the maximum, the parabolic vertex height `b − (a−c)² / (8(a−2b+c))` gives harmonic-minus-deferent gaps `−2.35e−7` at 1548 and `+1.23e−8` at 1549. The two interpolations agree on the integer depth, not on the exact heights.

There is **no retake through 2000** in the exact traces. The harmonic's smallest positive lead is at 1543. A further 161 logarithmically spaced model samples from 1600 to 10⁶ show no retake either; they do not exclude one between samples. Only the discrete comparison is certified.

## 3. Sealed almanac

Three blocks of 18 consecutive odd moduli: the main block 2989–3023, and controls 301–335 and 30001–30035. If `3 | q`, then `3(q-2)` is not a unit, so it leaves a hole. That gives 18 holes and 36 qualifying moduli. Of these, 35 are blind; 3001 had already been traced. For every modulus, calibration used only the two seed profiles through level 120. The transfer predicted every level from 121 to 1600, alongside the two laws above. [`SEALED_ECLIPSE_ALMANAC.json`](SEALED_ECLIPSE_ALMANAC.json) has SHA-256 `0ed7b8a4476b226538a15e76762bdeddc1e22ff6963c6d0567ba51d71236580c`. This digest was recorded before the blind deep runs. The seal also records the SHA-256 of its generators ([`almanac.py`](almanac.py) and [`eclipse_lab.py`](eclipse_lab.py)) and of `verify_white.py`.

Scored against 70 exact traces using referee arithmetic. A sign counts only when the enclosures are disjoint; no level was ambiguous.

| score | result |
|:--|:--|
| crossing sets, both directions | **35 / 35 exact** |
| deep-level signs, 121–1600 | **51,800 / 51,800** |
| worst relative residual of the transfer | `1.75e-15` |
| larger model mass vs leader at 1600 | 35 / 35 |

| q | events | notes |
|:--|:--|:--|
| 3001 (not blind) | `8997` overtakes at **1543** | mass `+0.34%`; first-order law 1591.5; resummed law 1501 |
| 3019 | `9051` overtakes at **22** | mass `+1.07%`; observed below 120 |
| 3023 | `9063` overtakes at **17**; `3021` retakes it at **347** | 347 predicted blind; mass `-1.17%`; first-order law 605 |
| 33 others | `3(q-2)` never leads through 1600 | no overtakes observed |

The count is mostly negatives. The **only blind change above 120** is the retake at 347, residual zero. The three upward events are all at prime moduli, but nearby primes 2999 and 3011 have none. This is not smooth in `q`; one late upward event, already known, cannot establish quantization by convergent periods. The predictor uses the shallow complex profile, not a fitted period.

### The 3023 retake

The [community certificate](../../certs/community/syracuse_q3023_n17.cert.json) proves **only** the upward crossing at 17. Multiple entries for the same `q` are legal, but each requires `D_{n−1} < 0 < D_n`. The exact trace has `D_n < 0` on 2–16, `D_n > 0` on 17–346 and `D_n < 0` on 347–1600. There is no second upward crossing to put in a Darboux pair. Even two upward crossings would only bracket a loss of the lead, not date it.

`python3 -I -B docs/carry_eclipse/audit.py retake` verifies the community file, then recomputes **both full maxima** in parallel with `_certify_wedge_int128_from_scratch(3023, 347, c)` for `c=3021,9063`. The rational intervals imply `1.2440e−6 < D_346 < 1.2441e−6` and `−3.6192e−6 < D_347 < −3.6191e−6`. This separate check runs in the unit suite. It is not an extra claim interpreted by the JSON referee.

[`carry_eclipse.cert.json`](carry_eclipse.cert.json) certifies all three upward events. Four additional central values anchor the 3023 rays at 346 and 347 (both seeds use `r=701` then `703`). [`SCORE.json`](SCORE.json) records the full-trace comparisons. To rerun a trace from the repo root use `eclipse_lab.exact_trace(q, c, 1600, windows=set())` with `docs/carry_eclipse` on the Python path. It adds a read-only capture hook to the evaluator in memory. The referee file and the two sealed generators are unchanged.

## 4. Succession beyond `4q`

For q=3001 the gate `c_rival < 4q` admits `k=3`; `k=1` is the comparator, not an eligible rival. The underlying operator has no such bound. Among all 101 odd harmonics `k ≤ 201`, `k = 3` has the largest measured model mass:

`|Λ_k|`: 3 → 17.112, 1 → 17.054, 11 → 15.620, 5 → 15.419, 9 → 14.840, 15 → 14.686, 13 → 14.393, 7 → 14.378, …

The seal covered every odd `k ≤ 25` at 3001. Deep levels for `k ≥ 5` had not been run when it was sealed. All 78 pairwise event sets match for transitions ending at 122–1600. **30** pairwise swaps occur through level 600: 27 in calibration and three blind (15 over 7 at 129, 15 over 13 at 145, 19 over 23 at 176). The certificate anchors the two peak rays on each side of every swap: 106 distinct `central_value_enclosures` after sharing common endpoints. Central values certify individual rays, not maximality. The 13 exact traces show one leader change in 2–1600: `1 → 3` at 1543.

**No infinite ceiling is established.** A post-hoc transfer scan of all odd `k ≤ 201` gives the same leader sequence through 1600. It is not a deep exact scan of those extra 88 seeds. A fixed-`k` asymptotic cannot be maximized over an unbounded family without controlling both `|Λ_k|` and the approximation error uniformly in `k`. In particular, when `log₂k` is comparable to `(log₂q−2)T`, the lip can enter the profile at the freeze depth. Neither indefinite succession nor `k_max(3001)=3` follows. Seven other moduli (2989, 2993, 3019, 3023, 301, 30001 and 30035) also had mass champions 1 or 3 among odd units `k ≤ 63`.

### Digit tiers and the square seed (post-seal)

For `3 ≤ k ≤ 201` at `q=3001`, `k(q−2) = (k−1)q + (q−2k)` has two base-`q` digits, unlike `q−2`. As `k` grows, the residual `2k` grows and the available headroom shrinks by `log₂k` octaves relative to the fundamental. That explains the geometry, not a monotone ordering: the low-level phases add as complex numbers. The largest measured model mass among odd `5 ≤ k ≤ 201` is `15.62034` at **11**, below `17.11230` at 3 but above 5, 7 and 9. In particular 9 overtakes 7 at 65, well after 11 overtakes 9 at 11.

At `k=q+2`, the seed `q²−4 = (q−1)q + (q−4)` still has two digits, but its defect relative to `q²` is only `4/q²`. It is a unit for every odd `q`. At depth 2 only `r=0` is legal for this seed; the next depth opens a new range of rays. In **all 14 odd bases from 9 to 35**, the ratio `W_n(q,q²−4)/W_n(q,q−2)` has its unique maximum at **3** over `2 ≤ n ≤ 600`. Even the closest, `q=31`, reaches only `0.905157` (rounded). There is no second leadership change.

| q | Levels where the square seed beats the third harmonic, not the fundamental |
|:--|:--|
| 9, 15, 21, 27, 33 | Third harmonic excluded: `3` divides `q` |
| 13, 17, 23, 25 | None |
| 11, 19, 29 | 3 only |
| 31, 35 | 3–4 |
| 3001 (extended through 1600) | 3–7 |

At `q=3001` the seed `9,005,997` reaches `0.988326` of the fundamental at 3, its best ratio. At 1543 its maximum is `0.07978178` versus `0.11952336` for the fundamental. Its level-120 mass is `11.38031`. The cancellation produces an early advantage over **one** competitor, not a successor to the leader.

[`square_tier.cert.json`](square_tier.cert.json) checks 85 individual frequencies at the closest approaches and on both sides of the transient swaps. The `squares` audit independently enumerates the full wedges, checks that the ratios have unique maxima below one, and reproduces the anchors. The central-value depth cap applies to `m`, not the size of the seed; the fast certificate uses only `m=2…8`.

## 5. Hearing it before certifying it

```sh
python3 -I -B examples/carry_eclipse.py --wav /tmp/eclipse
```

Open `/tmp/eclipse/listen.html` locally, or give just that self-contained file to a listener. Start at low volume. In each pair pick the voice that moves independently, even if unsure. The page accepts a choice only after both clips finish, then reveals the total after twelve trials. Use a **fresh directory per listener**. Do not inspect the key or page source first.

The 12-second mono WAVs cover levels **1–1200**, not the overtake. `--listen-to 1600` renders the full sweep instead. Each level folds both stacks by the same number of octaves: `r = max(0, r_peak,law − 3) + j`, `j=0…5`. Place the complex disk centers at `55·2^j` and `165·2^j` Hz under identical `sin²` windows. Missing rays are silent (the third harmonic has no ray at 1). Interpolate the complex weights between levels. The control copies the lower stack into the upper one at the fixed level-2 peak ratio, masking missing rays. A common gain on its two voices matches the experimental stack's total power at each level. The full tracks and each one-second pair have independent X/Y randomizations.

**Blinded waveform result, not a human result.** Before rendering, we fixed two decision rules in [`listen.py`](listen.py) (SHA-256 `c412af391b9f707a7a79f3792ad37d54e0dda967700b85eaf7d6367f32c821c0`). The program read only the shuffled PCM clips. It projected the middle 800 ms onto the twelve carriers, excluding the 5 ms fades at each cut. It picked the larger RMS mismatch in adjacent-octave phase increments, or separately the larger absolute difference of power centroids after dividing the upper frequencies by three. Both picked `YYYYXYXXYXXY` and scored **12/12**. These are the same twelve comparisons, not 24 independent observations. The cues distinguish this synthetic control; this is not evidence of human audibility or a prediction that the voice will cross.

Machine run commitment: `db54902cf90afa57a3b91bf060e19df855166d62c06eb075d0bc86b34f4559d4`. Reveal (UTF-8, one trailing LF):

```json
{"full": "X", "trials": "YYYYXYXXYXXY", "salt": "e4a088f8f22ad601b99f0670bb58c931"}
```

The proposed linear drift is not apparent. On the disk centers, `arg(v(r+1)·conj(v(r)))` at each voice's own peak and the folded centroid difference behave as follows:

| n | deferent (rad) | harmonic (rad) | upper/3 minus lower centroid (Hz) |
|--:|--:|--:|--:|
| 120 | −0.000382 | +0.000883 | +0.284 |
| 300 | +0.000197 | −0.000019 | +0.263 |
| 600 | +0.000265 | −0.000049 | +0.172 |
| 1200 | +0.000200 | −0.000030 | +0.102 |
| 1543 (outside test) | +0.000170 | −0.000023 | +0.082 |

To score a participant's recorded string against the original printed commitment, or replicate the machine test with a fresh shuffle:

```sh
python3 -I -B docs/carry_eclipse/listen.py /tmp/eclipse/eclipse_trials --measure
python3 -I -B docs/carry_eclipse/listen.py /tmp/eclipse --score "$CHOICES" "$KEY_SHA256"
```

## Reproduce

```sh
python3 -I -B examples/carry_eclipse.py --envelope                   # q=3001, k=3
python3 -I -B examples/carry_eclipse.py --q 3019                     # a shallow eclipse at n=22
python3 -I -B docs/carry_eclipse/audit.py retake                     # community proof + exact 346/347 comparison
python3 -I -B docs/carry_eclipse/audit.py head-start                 # exact 1545/1546 comparison
python3 -I -B referee/verify_white.py docs/carry_eclipse/square_tier.cert.json
python3 -I -B docs/carry_eclipse/audit.py squares                    # full scan; several minutes
python3 -I -B referee/verify_white.py docs/carry_eclipse/carry_eclipse.cert.json
sha256sum docs/carry_eclipse/SEALED_ECLIPSE_ALMANAC.json docs/carry_eclipse/almanac.py docs/carry_eclipse/eclipse_lab.py
python3 -I -B docs/carry_eclipse/almanac.py seal /tmp/reseal.json    # byte-identical, ~2 min
```
