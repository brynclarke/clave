# Zero-Float Proof Certificate Schemas (`certs/SCHEMA.md`)

All certificates verified by `referee/verify_white.py` (`0` floating-point literals in its AST) must be valid UTF-8 JSON (`<= 4 MB`) containing **zero** JSON decimal tokens, scientific-notation strings, or non-finite constants (`1.5`, `1e-3`, `NaN`, and `Infinity` are rejected at JSON parse time by `_strict_json_loads`). Represent every rational number either as an exact integer (`45`, `<= 8192` bits) or an exact reduced/unreduced fraction string (`"1/15"`, `"-1/2"`, `"53129940/1000000000"`, `<= 2048` characters).

## 1. `pesp_farkas_dual` (Official PESPlib Pinning, Nachtigall/Odijk Cycle Cuts & MIR / Chvátal-Gomory Cut DAGs)

Proves an unconditional lower bound `sum_a w_a (x_a - ell_a) >= claimed_lower_bound` on a Periodic Event Scheduling instance `(G, T, ell, up, w)`.

- **Graph loading, sandboxing & anti-spoofing:** Provide inline `"arcs": [[aid, u, v, ell, up, w], ...]` (`<= 60,000` arcs) or `"instance_csv_path"` (`N; O; T; L; U; W`). For safe `pull_request` verification, `"instance_csv_path"` must be a relative, non-symlink regular `.csv` file (`<= 5 MB`) inside `harbors/pesplib/`. Setting `"pesplib_instance"` (`"R1L1"`..`"R4L4v"`) enforces official `(T=60, V, A)` dimensions and exact SHA-256 pinning against `OFFICIAL_PESPLIB_2026` ([`timpasslib.aalto.fi/pesplib.html`](https://timpasslib.aalto.fi/pesplib.html)), including Faust's Dec 7, 2026 `BL1` primal (`6,133,852`).
- **Nachtigall (1996) change-cycle / Odijk (1996) cycle inequalities (`"cycle_cuts"`):** Applies `(T - alpha)*y_+ + alpha*y_- >= alpha*(T - alpha)` in slack coordinates `y_a = x_a - ell_a` with `alpha = (-sum_C s_a ell_a) mod T` after verifying Kirchhoff vertex conservation around cycle `C`, optionally combined with non-negative arc capacity multipliers (`"upper_multipliers"`).
- **Complete MIR / Chvátal-Gomory Cut DAG (`"cg_mir_dag"`):** Declares `"kirchhoff_cycles"` (`sum s_a y_a - T z_k = -sum s_a ell_a`) and `"steps"` combining cycle equalities (`cycle_eq_weights`), arc upper bounds (`upper_bound_weights >= 0`), non-negativity (`lower_zero_weights >= 0`), and prior DAG cuts (`prior_cut_weights >= 0`). Whenever all integer cycle coefficients satisfy `d_k in Z`, `"rounding": "mir"` applies Nemhauser–Wolsey Mixed-Integer Rounding (`(c_a^+ / f) y_a + d_k z_k >= ceil(beta)`, valid for continuous `y_a >= 0`) and `"rounding": "cg"` applies integer Chvátal-Gomory (`ceil(c_a) y_a + d_k z_k >= ceil(beta)`). `"final_step"` requires `d_k == 0` for all `k`.

## 2. `syracuse_wedge_rational` (Base-`3`/`q` Prefix-Tree Global `M_n`, Central Values & `SO(2)` Carry-Wedge)

Verifies five zero-float spectral claims in adaptive `>= 128`-bit pure-integer Machin-`pi` Euclidean disk arithmetic (`(cx, cy, rad)`):

1. **Exact `Q(zeta_3)` fixed-point norm:** `q3_n1_cyclotomic` and `q3_n1_M1_squared = "1/3"`.
2. **Exhaustive small-`n` Base-`3` global maxima:** `q3_exhaustive_enclosures` (`1 <= n <= 9`).
3. **Central-value & cycle-line ray enclosures (`"central_value_enclosures"`):** `{"q": 3, "m": 51, "xi": ..., "enclosure": ["lo", "hi"]}` (`m <= 600`) recomputed live at `max(128, 2*m + 128)` bits with exact binomial-tail burn-in `_negbin_burn_for(m, m + 128)`, enforcing strict positivity (`lo > 0`), absolute cap `hi - lo <= 10^-9`, and two-tier relative anti-vacuity collar (`hi - lo <= lo / 50,000,000` for `m <= 51`; `hi - lo <= lo / 1,000,000,000` for `m > 51`).
4. **Declarative Negative-Binomial prefix-tree global `M_n(2, q)` covers (`"global_prefix_certificates"`):** Supplies `q` (`<= 65537`), `n` (`<= 400`), `witness_xi`, `enclosure: ["c_lo", "c_hi"]`, `pruned_prefixes: [[eta, depth], ...]`, and `surviving_leaves: [xi, ...]` (`<= 100,000` nodes), plus optional `"conjugate_paired": true`, `"markov_base_ring_m0"` (`<= 14`, `q = 3`), and `"sparse_orbit_tiers"` (`<= 4`). Enforces exact digit-trie disjointness, Haar measure completeness, `c_lo > 0`, `c_hi - c_lo <= 10^-9`, and the same two-tier relative collar (`c_lo / 50,000,000` for `n <= 51`; `c_lo / 1,000,000,000` for `n > 51`).
5. **Base-`q` carry-wedge crossovers (`"certified_crossovers"`):** Recomputes `(q, n_star)` (`q <= 65537`, `n_* <= 1600`) live from scratch in `SO(2)`-invariant disk arithmetic, supporting both fundamental `c_rival = 1` and general odd-unit harmonic rivals `gcd(c_rival, q) == 1`.

## 3. `blind_crystal_pair` (Rational Gram-Matrix, Multi-Species 1-WL, `bond_species` Loops & White Dozen Guards)

Verifies identical intensive radial distance shells and `wl_rounds` (`<= 8`) 1-WL color histograms up to `blind_cutoff_d2` (`<= 500`, `<= 512` sites/cell) using provably complete Cauchy–Schwarz metric-adaptive periodic image spans (`[0, 1)^3` mod-1 duplicate sites rejected).

- **Multi-species sites & Loewenstein guards:** `crystal_a` and `crystal_b` may supply `"species": ["Si", "Al", ...]` (equal length to `"sites"`, matching intensive stoichiometry). Optional `"forbid_homoatomic_species": ["Al"]` with `"tt_bond_d2"` or `"tt_bond_d2_range": ["lo", "hi"]` certifies zero homoatomic `Al-O-Al` T-site pairs across the bond window.
- **Separators (`"separator"`):**
  - `"beyond_cutoff_radial"` (`"sep_cutoff_d2" > blind_cutoff_d2`): outer distance-shell split.
  - `"beyond_cutoff_wl"` (`"sep_cutoff_d2"`, optional `"wl_rounds"`): outer message-passing split.
  - `"nb_loop_per_site"` (`"bond_d2"`, `"loop_len"`): universal-cover non-backtracking closed loops per site. Optional `"bond_species"` restricts the loop bond graph: `["Ti"]` or `["Ti", "Ti"]` selects homoatomic `Ti-Ti` bonds; `["A", "B"]` (`A != B`) selects heteroatomic `A-B` bonds; `>= 3` labels restrict vertices to that species subset.
- **White Dozen guards (`"qualifies_white_dozen": true`):** Requires **`R_c / d_NN >= 11/5` (`2.20`)**, **`d_NN in [13/10, 16/5] Å` (`1.30–3.20 Å`)**, **`R_c >= 6.00 Å`** via `"physical_scale_angstrom"`, and explicit `"topology_family"` (`<= 3` slots per family across `>= 4` distinct 3D crystal families).

## 4. `so3_ewald_carry_pair` (Continuous 3D `SO(3)` Ball Congruence & 3-Axis Unit-Plane `k0` Ewald Split)

Verifies integer-grid periodic crystals `[species, formal_charge, x, y, z]` (`<= 2000` atoms, no duplicate coordinates) inside `box_grid = [Lx, Ly, Lz]` (`1 <= L_u <= 256`, `Lx * Ly * Lz <= 262,144`):

- **All-atom continuous `SO(3)` congruence & split:** Verifies global charge neutrality, stoichiometry/charge-multiset parity, optional `"forbid_homoatomic_tt_species"` at `"tt_bond_r2"`, exact 3D Euclidean ball congruence at `"blind_r2"` under **both** the 24 cubic rotations and the continuous `SO(3)` right-handed orthogonal integer-frame canonicalizer (`det Q = +1`), and strict continuous-`SO(3)` non-congruence at `"break_r2"` (`<= 4096`).
- **Axis-invariant Ewald floor:** Evaluates the sorted 3-axis unit-plane reciprocal-line `G_perp = 0` slab energy spectrum `(E_x, E_y, E_z)` (`_k0_unit_plane_sorted_spectrum_eV`), enforcing referee-pinned floors `"dielectric_screening_eps_r" >= 4`, `"min_screened_meV_per_dopant" >= 25`, and `"reference_dopant_count"` matching an actual nonzero-charge species count (or total charged count) representing `>= 5%` of cell atoms. Supports `"qualifies_white_dozen": true`.
