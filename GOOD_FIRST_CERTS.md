# `GOOD_FIRST_CERTS.md` — Mint Your First Zero-Float Proof Certificate in 5 Minutes

You do not need domain expertise in railway scheduling, analytic number theory, or crystallography to make a real contribution to `clave`. Every milestone is a pure JSON file (`certs/community/<slug>.cert.json`) checked deterministically in seconds by `referee/verify_white.py` (`0` floating-point literals in its AST, `0` external packages).

## Quickstart: Run the Three Pure-Stdlib Starter Generators (`< 10s`)

Pick any of the three lanes below, run its pure-stdlib generator in `examples/` on an unclaimed parameter, verify with `python3 -I -B clave.py white`, and open a Pull Request:

```sh
# Option A (Carry-Wedge Crossover): certify an unclaimed Fermat or composite base q
python3 -I -B examples/mint_carry_crossover.py --q 2049 --out certs/community/wedge_q2049_n225.cert.json

# Option B (Periodic Scheduling Dual): pack exact modulo-60 cycle cuts on a PESPlib CSV
python3 -I -B examples/mint_pesp_cycle_dual.py --csv harbors/pesplib/regional_metro_t60.csv --out certs/community/metro_t60_dual.cert.json

# Option C (Blind Periodic Crystal): mint a 4-round 1-WL-blind 3D screw vs glide crystal pair
python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 4 --scale "3/2" --out certs/community/tetragonal_m4_pair.cert.json

# Verify all seed + community certificates locally:
python3 -I -B clave.py white
```

## Three-Rung Open Bounty Board (`15` Unclaimed Targets)

### Rung 1 — 5-to-15 Minute Starter PRs (Good First Issues)

1. **`[Mirror]` Fermat `q = 2049` (`2^11 + 1`) Crossover (`n_* = 225`):** Run `examples/mint_carry_crossover.py --q 2049` and submit `certs/community/fermat_q2049_n225.cert.json` (`q = 1025@259` is already merged in `certs/community/example_fermat_q1025_n259.cert.json` as a reference template).
2. **`[Mirror]` Fermat `q = 4097` (`2^12 + 1`) Crossover (`n_* = 218`):** Certify `q = 4097` (`n_* = 218`) in exact 128-bit rational intervals.
3. **`[Mirror]` Composite Non-Fermat Crossovers (`q in [300, 1200]`):** Search odd non-Fermat moduli `q` (where `gcd(2, q) == 1`) with `mint_carry_crossover.py` to map non-Fermat carry-wedge crossovers below `n_* <= 1600`.
4. **`[Field]` Beat the Greedy `5857/7` Dual Bound on `harbors/pesplib/regional_metro_t60.csv`:** `examples/mint_pesp_cycle_dual.py` packs a greedy spanning-tree cycle basis (`5857/7 ≈ 836.71`); replace greedy selection with LP dual projection (`scipy.optimize.linprog` offline -> exact `Fraction` multipliers) or add Chvátal-Gomory / MIR cuts (`cg_mir_dag`) to certify a strictly higher integer bound.
5. **`[Mirror]` Base-`3` Syracuse Global Prefix-Tree Certificates for `n = 10, 11, 12`:** Extend the `n = 9` (`13,122` modes) Negative-Binomial prefix cover in `certs/car03_syracuse_wedge_seed.cert.json` (`global_prefix_certificates`) to `n = 10` (`39,366` modes), `n = 11` (`118,098` modes), and `n = 12` (`354,294` modes).

### Rung 2 — 1-to-3 Hour Algorithm & Domain Challenges

6. **`[Field]` Push Official PESPlib Bus Duals (`BL1 > 1,665,297`, plus `BL2–BL4`):** `harbors/pesplib/BL1.txt` is shipped in-repo with a live zero-float MIR/Odijk certificate at **`1,665,297`** (`certs/community/pesplib_bl1_mir_dual.cert.json`); sharpen separation/CG-MIR cuts toward `3,668,148+` or add `BL2–BL4` from [`timpasslib.aalto.fi/pesplib.html`](https://timpasslib.aalto.fi/pesplib.html).
7. **`[Field]` Push Official PESPlib Railway Duals (`R1L1 > 6,087,821`, plus `R1L2–R4L4`):** `harbors/pesplib/R1L1.txt` (`3,664` events, `6,385` arcs) is shipped in-repo at **`6,087,821`** (`certs/community/pesplib_r1l1_mir_dual.cert.json`); push `R1L1` toward `20,230,655+` or certify `R1L2–R1L4`.
8. **`[Dial]` Zeolite Framework (`SOD`, `LTA`, `CHA`, `FAU`) Loewenstein Al/Si Isomer Pairs:** Construct distinct Periodic `Al/Si` orderings on IZA zeolite topologies ([`iza-structure.org/databases/`](https://www.iza-structure.org/databases/)) satisfying `d_NN` in `[1.30, 3.20] Å`, `R_c >= 6.0 Å`, and `R_c / d_NN >= 2.2`.
9. **`[Dial]` Cubic Spinel / Rocksalt / Perovskite Cation-Ordering Blind Pairs:** Add cubic or orthorhombic 3D crystal families toward the `>= 4` topology-family diversity requirement of The White Dozen (`examples/mint_blind_crystal_pair.py` covers `tetragonal_screw_framework`).
10. **`[Mirror]` Zero-Float Central-Value & Cycle-Line Enclosures (`m = 100..500`):** Benchmark Petojević & Tamura's ([`DOI:10.13140/RG.2.2.19424.03841`](https://doi.org/10.13140/RG.2.2.19424.03841)) central-value table `phi_m(1)` up to `m = 500` via `central_value_enclosures`.

### Rung 3 — Frontier & Overdrive Targets (`Cars 7–15`)

11. **`[Mirror · Car 7]` Cross 1 Full Mole on Base-`3` Syracuse (`n >= 51`, `1.43e24 > N_A` states)** with a self-verifying zero-float `.cert.json`.
12. **`[Field · Car 10]` Complete `16/16` Verified Dual Lower Bounds Across All PESPlib Railway Instances (`R1L1–R4L4`).**
13. **`[Mirror · Car 10]` Surpass `n = 150` (`n >= 160`, `> 10^75` states)** and certify multi-base `M_n(2, q)` across `q = 9, 17, 257`.
14. **`[Dial · Car 12]` Fill Slots 3–12 of [The White Dozen Live Gallery](docs/WHITE_DOZEN_GALLERY.md) (`<= 3` per topology family across `>= 4` crystal families).**
15. **`[Field · Overdrive]` Beat a Standing 2026 PESPlib Bound** (`BL1 > 3,668,148` or `R1L1 > 20,230,655` certified dual, or beat Ramos's August 2026 primal slack).
