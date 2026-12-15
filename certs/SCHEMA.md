# Zero-Float Proof Certificate Schemas (`certs/SCHEMA.md`)

All certificates verified by `referee/verify_white.py` must be valid UTF-8 JSON containing **zero** decimal floats or scientific-notation strings (`1.5` or `1e-3` are rejected). Represent every rational number either as an integer (`45`) or an exact fraction string (`"1/15"`, `"-1/2"`, `"53129940/1000000000"`).

## 1. `pesp_farkas_dual` (Official PESPlib Pinning, Odijk Cycle Cuts & Complete MIR / Chvátal-Gomory Cut DAGs)

Proves an unconditional lower bound `sum_a w_a (x_a - ell_a) >= claimed_lower_bound` on a Periodic Event Scheduling instance `(G, T, ell, up, w)`.

- **Graph loading & anti-spoofing:** Provide inline `"arcs": [[aid, u, v, ell, up, w], ...]` or `"instance_csv_path"` (`N; O; T; L; U; W`). Setting `"pesplib_instance"` (`"R1L1"`..`"R4L4v"`) enforces official `(T=60, V, A)` dimensions against `OFFICIAL_PESPLIB_2026` and checks whether the bound beats standing 2026 records; `"canonical_arcs_sha256"` pins the exact graph topology and weights.
- **Odijk simple-cycle cuts (`"cycle_cuts"`):** Applies `(T - alpha)*y_+ + alpha*y_- >= alpha*(T - alpha)` with `alpha = (-sum_C s_a ell_a) mod T` after checking Kirchhoff vertex conservation.
- **Complete MIR / Chvátal-Gomory Cut DAG (`"cg_mir_dag"`):** Declares `"kirchhoff_cycles"` (`sum s_a y_a - T z_k = -sum s_a ell_a`) and `"steps"` combining cycle equalities (`cycle_eq_weights`), arc upper bounds (`upper_bound_weights >= 0`), non-negativity (`lower_zero_weights >= 0`), and prior DAG cuts (`prior_cut_weights >= 0`). Whenever all integer cycle coefficients satisfy `d_k in Z`, `"rounding": "mir"` applies Nemhauser–Wolsey Mixed-Integer Rounding (`(c_a^+ / f) y_a + d_k z_k >= ceil(beta)`, valid for continuous `y_a >= 0`) and `"rounding": "cg"` applies integer Chvátal-Gomory (`ceil(c_a) y_a + d_k z_k >= ceil(beta)`, valid by total unimodularity of node-arc incidence). `"final_step"` requires `d_k == 0` for all `k`.

## 2. `syracuse_wedge_rational` (Base-`3`/`q` Prefix-Tree Global `M_n`, Central Values & Carry-Wedge)

Verifies four zero-float spectral claims in 128-bit pure-integer Machin-`pi` arithmetic (`[-1, 1]` left-boundary enclosed):

1. **Exact `Q(zeta_3)` fixed-point norm:** `q3_n1_cyclotomic` and `q3_n1_M1_squared = "1/3"`.
2. **Exhaustive small-`n` Base-`3` global maxima:** `q3_exhaustive_enclosures`.
3. **Central-value & cycle-line ray enclosures (`"central_value_enclosures"`):** `{"q": 3, "m": 51, "xi": ..., "enclosure": ["lo", "hi"]}` recomputed live in `O(m^2)` steps (benchmarking Petojević & Tamura, Nov 2026).
4. **Declarative Negative-Binomial prefix-tree global `M_n(2, q)` covers (`"global_prefix_certificates"`):** Supplies `q`, `n`, `witness_xi`, `enclosure`, `pruned_prefixes: [[eta, depth], ...]`, and `surviving_leaves: [xi, ...]`. `verify_white.py` verifies exact digit-trie disjointness and Haar measure completeness `sum q^{-depth} + |leaves|*q^{-n} == (q - 1)/q`, checks `B_{n, depth}(eta) <= hi` on every pruned cylinder, and verifies every leaf and `witness_xi` from scratch.
5. **Base-`q` carry-wedge crossovers (`"certified_crossovers"`):** Live-recomputed for `n_* <= 100` or `"live_recompute": true`.

## 3. `blind_crystal_pair` (Rational Gram-Matrix, 1-WL & White Dozen Anti-Cheese Guards)

Verifies identical intensive radial distance shells and `wl_rounds` 1-WL color histograms up to `blind_cutoff_d2` paired with exact `"nb_loop_per_site"` or `"beyond_cutoff_radial"` separation. Entries setting `"qualifies_white_dozen": true` (required for Cars 9 & 12) must satisfy:
- Dimensionless horizon **`R_c / d_NN >= 11/5` (`2.2`)**,
- Physical bond length **`d_NN in [13/10, 16/5] Å` (`1.30–3.20 Å`)** and **`R_c >= 6 Å`** via `"physical_scale_angstrom"`,
- Explicit `"topology_family"` capped at **at most 3 pairs per parent topology** across the suite (`>= 4` distinct 3D crystal families).

## 4. `so3_ewald_carry_pair` (All-Atom 3D `SO(3)` Ball Congruence & Carry-Variance Ewald)

Verifies integer-grid periodic crystals `[species, formal_charge, x, y, z]` inside `box_grid = [Lx, Ly, Lz]`: global charge neutrality, zero homoatomic `T-O-T` bonds at `tt_bond_r2`, exact all-atom 3D `SO(3)` ball congruence across all `24` proper cubic rotations (`det Q = +1`) at `blind_r2`, strict non-isomorphism at `break_r2`, and exact rational carry-prefix variance split `Delta Var(Phi)` exceeding `min_screened_meV_per_dopant`.
