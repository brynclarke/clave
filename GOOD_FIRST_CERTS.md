# `GOOD_FIRST_CERTS.md` — Mint Your First Zero-Float Proof Certificate in 5 Minutes

You do not need domain expertise in railway scheduling, analytic number theory, or crystallography to make a real contribution to `clave`. Every milestone is a pure JSON file (`certs/community/<slug>.cert.json`) checked deterministically in seconds by `referee/verify_white.py` (`0` floating-point literals in its AST, `0` external packages).

## Quickstart: Run the Pure-Stdlib Starter Generators (`< 10s`)

Pick any of the lanes below, run its pure-stdlib generator in `examples/` on an unclaimed parameter, verify with `python3 -I -B clave.py white`, and open a Pull Request:

```sh
# Option A (Carry-Wedge Crossover): certify an unclaimed Fermat or composite base q
python3 -I -B examples/mint_carry_crossover.py --q 2049 --out certs/community/fermat_q2049_n225.cert.json

# Option B (Periodic Scheduling Dual): pack exact modulo-60 Nachtigall/Odijk cycle cuts on a PESPlib CSV
python3 -I -B examples/mint_pesp_cycle_dual.py --csv harbors/pesplib/regional_metro_t60.csv --out certs/community/metro_t60_dual.cert.json

# Option B2 (Global Base-3 Syracuse Prefix Cover): certify M_n(2, 3) over all 2 * 3^(n-1) units
python3 -I -B examples/mint_syracuse_prefix_cover.py --levels 13 14 --out certs/community/syracuse_q3_n13_to_n14.cert.json

# Option C (Blind Periodic Crystal): mint screw/glide, quartz-layer, or inverse-spinel exchange-twin pairs
python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 5 --scale "3/2" --out certs/community/tetragonal_m5_pair.cert.json
python3 -I -B examples/mint_quartz_polytype_pair.py --word-a HZ --word-b HHHZZZ --out /tmp/quartz_pair.cert.json
python3 -I -B examples/mint_spinel_exchange_twins.py --out /tmp/spinel_pair.cert.json

# Verify all seed + community certificates locally:
python3 -I -B clave.py white
```

## Three-Rung Open Bounty Board (`15` Targets)

### Rung 1 — 5-to-15 Minute Starter PRs (Good First Issues)

1. **`[Mirror]` Fermat `q = 2049` (`2^11 + 1`) Crossover (`n_* = 225`):** Run `examples/mint_carry_crossover.py --q 2049` and submit `certs/community/fermat_q2049_n225.cert.json` (`q = 1025@259` is merged in `certs/community/example_fermat_q1025_n259.cert.json` as a reference template).
2. **`[Mirror]` Fermat `q = 4097` (`2^12 + 1`) Crossover (`n_* = 218`):** Certify `q = 4097` (`n_* = 218`) in exact 128-bit rational intervals.
3. **`[Mirror]` Composite Non-Fermat & Higher-Harmonic Crossovers (`q in [300, 3500]`):** Search odd composite moduli `q` (`gcd(2, q) == 1`, including higher-harmonic unit seeds `c_rival != 1`) to map carry-wedge crossovers below `n_* <= 1600`.
4. **`[Field]` Beat the Greedy `5857/7` Dual Bound on `harbors/pesplib/regional_metro_t60.csv`:** `examples/mint_pesp_cycle_dual.py` packs a greedy spanning-tree cycle basis (`5857/7 ≈ 836.71`); replace greedy selection with LP dual projection (`cycle_cuts` + `upper_multipliers`) or add Chvátal-Gomory / MIR cuts (`cg_mir_dag`) to certify a strictly higher rational or integer bound.
5. **`[Mirror]` Base-`3` Syracuse Global Prefix-Tree Certificates Beyond `n = 12` (`n = 13..25` & `n = 27..29`):** `n = 10..12` and `n = 26` are now live in `certs/community/`; extend `mint_syracuse_prefix_cover.py` across intermediate or deeper levels (`markov_base_ring_m0` is supported for `q = 3`).

### Rung 2 — 1-to-3 Hour Algorithm & Domain Challenges

6. **`[Field]` Official PESPlib Bus Duals (`BL2`, `BL3`, `BL4` Open; `BL1` at `90.04%`):** `BL1` now stands at **`3,302,781`** (`90.04%` of `3,668,148`); mint the first zero-float duals on `BL2`, `BL3`, and `BL4` from Aalto's `set-02.tar.gz` or push `BL1` past `95%`.
7. **`[Field]` Official PESPlib Railway Duals (`R1L2–R4L4` Open; `R1L1` at `66.82%`):** `R1L1` now stands at **`13,518,300`** (`66.82%` of `20,230,655`); mint zero-float Nachtigall + MIR DAG duals on `R1L2–R1L4` and `R2L1–R4L4` from Aalto's `set-01.tar.gz`.
8. **`[Dial]` Multi-Species Zeolite (`LTA`, `FAU`, `MFI`, `MOR`) Loewenstein `Al/Si` Isomer Pairs (`CHA` & `SOD` Live in Slots #3–#4!):** Extend `iza_cha_rhombohedral_loewenstein.cert.json` (`8.94 Å`) and `iza_sod_so3_ewald_loewenstein.cert.json` (`15.54 Å`) using per-site `"species"` and `"forbid_homoatomic_species"`.
9. **`[Dial]` All-Atom Labelled Spinel / Deeper Quartz-Layer Polytype Pairs (`bond_species` Loop Separator Ready!):** Slot #7 (`cubic_spinel_octa`, `16.88 Å`) and Slot #9 (`trigonal_silica_net`, `6.98 Å`) are live; mint an all-atom `Mg/Ti/O` spinel twin pair using `"species"` + `"separator": {"kind": "nb_loop_per_site", "bond_d2": "24", "loop_len": 4, "bond_species": ["Ti", "Ti"]}` or push `6+`-layer `{H, Z}` quartz polytypes past `12 Å`.
10. **`[Mirror]` Zero-Float Central-Value & Cycle-Line Enclosures (`m = 100..500`):** Benchmark Petojević & Tamura's ([`DOI:10.13140/RG.2.2.19424.03841`](https://doi.org/10.13140/RG.2.2.19424.03841)) central-value table `phi_m(1)` up to `m = 500` via `central_value_enclosures` (exact binomial-tail `2m + 128`-bit precision is now active up to `m = 600`).

### Rung 3 — Frontier & Overdrive Targets (`Cars 7–15`)

11. **`[Mirror · Car 7]` Cross 1 Full Mole on Base-`3` Syracuse (`n >= 51`, `1.43e24 > N_A` states)** with a self-verifying zero-float `.cert.json`.
12. **`[Field · Car 10]` Complete `16/16` Verified Dual Lower Bounds Across All PESPlib Railway Instances (`R1L1–R4L4`).**
13. **`[Mirror · Car 10]` Surpass `n = 150` (`n >= 160`, `> 10^75` states)** and certify multi-base `M_n(2, q)` across `q = 9, 17, 257`.
14. **`[Dial · Car 12]` Fill Remaining Open Slots (`05, 06, 08, 10, 11, 12`) of [The White Dozen Live Gallery](docs/WHITE_DOZEN_GALLERY.md) (`6/12` slots live across `6` crystal families; `<= 3` per family).**
15. **`[Field · Overdrive]` Beat a Standing 2026 PESPlib Bound** (`BL1 > 3,668,148` or `R1L1 > 20,230,655` certified dual, or beat Faust's Dec 2026 `BL1 = 6,133,852` / Ramos's Aug 2026 primal records).
