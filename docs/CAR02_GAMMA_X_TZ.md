# Car 2 (`Dec 15, 2026`) — Exact Cross-Lane Equivalence Under `Γx = Tz`

Run the executable verification for this note in under 1 second:

```sh
python3 -I -B lanes/seams.py --selftest
```

## 1. One Cohomological Obstruction Across Four Domains

In each of `clave`'s four modules, local differences `x` along directed edges must sum around every closed cycle `C` of the cycle-incidence matrix `Γ` to an integer multiple of a period or modulus `T`:

`Γx = Tz`, with `z ∈ ℤ^m`.

If `z` is relaxed from `ℤ^m` to `ℝ^m`, the global obstruction vanishes (`Γx = Tz` becomes trivially satisfiable for any vector `x` by setting `z = (1/T) Γx`). Restricting `z` to integers creates four concrete physical and algorithmic phenomena verified in `lanes/seams.py`:

1. **Modulo-`60` Periodic Scheduling Duality Tear (`Field`, `T = 60`):**
   On a symmetric 3-event directed triangle with lower bounds `ℓ = (25, 25, 25)` and upper bounds `u = (45, 45, 45)`, the fractional LP relaxation sets `x = (25, 25, 25)` and `z = 75/60 = 5/4`, giving apparent slack `0`. Integrality `z ∈ ℤ` forces `x_1 + x_2 + x_3 ∈ 60ℤ ∩ [75, 135] = {120}` (`z = 2`), jumping the true minimum slack from `0` to **`45`**—certified without floats by Odijk's cycle cut (`multiplier = 1/15`) and Nemhauser–Wolsey Mixed-Integer Rounding in `certs/car01_pesp_farkas_seed.cert.json`.
2. **Fixed-Winding Tropical Cycle Mean (`Field <-> Wheel`):**
   Fixing a single unit carry `z_C = 1` around a token-bearing directed cycle maps periodic event tensions directly to Karp's max-plus critical cycle mean `c* = max_C (weight(C) / tokens(C))`, verified with zero Bellman residual (`c* = 12.0` on the 3-stage ring in `lanes/seams.py`).
3. **Contracted Farey Plateaus & Exact Rational Cubic Softness (`Wheel`):**
   In the contracted circle map `x_{t+1} = λ x_t + δ - z_t` (`z_t = floor(λ x_t + δ) ∈ {0, 1}`), the integer carry sequence `z_t` locks the asymptotic winding rate `(1/N) sum z_t = 1/q` across exact closed-form rational intervals `[δ_lo(λ, q), δ_hi(λ, q)]` (`[4/7, 9/14]` for `λ = 1/2, q = 3`). Across the smooth coupling seam `ψ(s) = 1 - 1 / (2 (1 + s)^3)` (`s >= 0`), exact `Fraction` differentiation certifies `ψ(0) = 1/2`, `ψ'(0) = 3/2`, and cubic scaling exponent `ν = (p - 1)/p = 2/3` at `p = 3`.
4. **Quotient-Lattice `ℤ^3` Cycle Voltages & Finite-Cutoff Blindness (`Dial`):**
   A periodic crystal is a finite quotient graph `(V, E)` equipped with integer lattice-translation carries `z_e ∈ ℤ^3` on its edges. Any `k`-step 1-WL or finite-cutoff message-passing operator sees only local trees up to radius `R_c` (`> 300x` horizon jump between `R = 5` and `R = 6` on the dimensionless `EDI` framework check in `lanes/seams.py`), whereas closed non-backtracking universal-cover loops (`Γx = 0` in `ℤ^3`) and electrostatic carry-prefix variance (`ΔVar(Φ)`) detect global cohomology beyond `R_c`.
