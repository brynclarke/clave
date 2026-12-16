# Community & Frontier Zero-Float Proof Certificates (`certs/community/`)

Every `.cert.json` file in this directory is verified automatically by `python3 -I -B referee/verify_white.py` (`0` floating-point literals in its AST, `0` external dependencies) on every CI run.

| Certificate File | Kind | Certified Mathematical Milestone |
| :--- | :--- | :--- |
| `example_fermat_q1025_n259.cert.json` | `syracuse_wedge_rational` | Fermat `q = 1025 = 2^10 + 1` carry-wedge crossover at `n_* = 259` |
| `syracuse_q3_n10_to_n12.cert.json` | `syracuse_wedge_rational` | Exact global Base-3 Syracuse `M_n(2, 3)` prefix-tree covers for `n = 10, 11, 12` (`354,294` modes, `<= 10^-12` width) |
| `syracuse_q3_n26.cert.json` | `syracuse_wedge_rational` | Deep global Base-3 Syracuse `M_26(2, 3)` prefix-tree cover over `1,694,577,218,886` units (`28,918` nodes, `< 3s` cold verify) |
| `pesplib_bl1_mir_dual.cert.json` | `pesp_farkas_dual` | Official PESPlib `BL1` Nachtigall + corridor/Rank-2 `p/60` MIR DAG lower bound **`3,302,781`** (`90.04%` of `3,668,148` 2026 ref LB) |
| `pesplib_r1l1_mir_dual.cert.json` | `pesp_farkas_dual` | Official PESPlib `R1L1` Nachtigall + corridor/Rank-2 `p/60` MIR DAG lower bound **`13,518,300`** (`66.82%` of `20,230,655` 2026 ref LB, `11` `p > 1` cuts) |
| `tetragonal_m4_screw_vs_glide.cert.json` | `blind_crystal_pair` | White Dozen Slot #2 (`tetragonal_screw_framework`): `4_1` screw vs `c`-glide pair (**`R_c = 6.36 Å`**, **`R_c/d_NN = 2.45×`**, RDF + `∞`-round 1-WL blind) |
| `iza_cha_rhombohedral_loewenstein.cert.json` | `blind_crystal_pair` | White Dozen Slot #3 (`zeolite_cha_cage`): Rhombohedral IZA Chabazite (`CHA` / `SSZ-13`, `Si/Al = 8.33`, `168` T-sites) Loewenstein `Al/Si` pair (**`R_c = 8.94 Å`**, **`R_c/d_NN = 2.91×`**, partial RDF + `3`-WL blind) |
| `iza_sod_so3_ewald_loewenstein.cert.json` | `so3_ewald_carry_pair` | White Dozen Slot #4 (`zeolite_sod_cage`): Cubic IZA Sodalite (`SOD`, `Im-3m`, `Si/Al = 6.80`, `156` T-sites) Loewenstein `Al/Si` pair (**`R_c = 15.54 Å`**, **`R_c/d_NN = 4.95×`**, continuous `SO(3)` 3D balls + `80 meV/site` `k0_slab_term`) |
| `cubic_spinel_rods_vs_crankshafts.cert.json` | `blind_crystal_pair` | White Dozen Slot #7 (`cubic_spinel_octa`): Anderson-ordered inverse spinel `Mg[MgTi]O4` octahedral `Ti` vs `Mg` exchange-twin sublattices (**`R_c = 16.88 Å`**, **`R_c/d_NN = 5.66×`**, RDF + `∞`-WL blind at all radii, separated by `nb_4_loops_per_site: 0 != 4`) |
| `trigonal_quartz_layers_hz_vs_hhhzzz.cert.json` | `blind_crystal_pair` | White Dozen Slot #9 (`trigonal_silica_net`): `β`-quartz-metric hexagonal layer polytypes `(HZ)` (`8` sites) vs `(HHHZZZ)` (`24` sites) (**`R_c = 6.98 Å`**, **`R_c/d_NN = 2.26×`**, RDF + `∞`-round 1-WL blind) |
| `cubic_spinel_all_atom_exchange_twins.cert.json` | `blind_crystal_pair` | White Dozen Slot #8 (`cubic_spinel_octa`): all-atom `Mg2TiO4` (tetrahedral Mg, octahedral Mg/Ti, O; `28` atoms) against its octahedral `Mg <-> Ti` exchange twin (**`R_c = 16.88 Å`**, **`R_c/d_NN = 9.24×`** on the `1.83 Å` Mg-O bond, species-resolved RDF + 1-WL at a fixed point, separated by closed `Ti-Ti` 4-loops via `bond_species`: `0 != 4` per `Ti`) |
| `cubic_spinel_all_atom_stacking_k2_vs_k4.cert.json` | `blind_crystal_pair` | Companion radial-split benchmark to Slot #8, not a gallery slot (`"qualifies_white_dozen": false`): two all-atom Anderson orderings of `Mg2TiO4` with stacking periods `k = 2` (`56` atoms) and `k = 4` (`112` atoms) along `[110]` (**`R_c = 9.67 Å`**, **`R_c/d_NN = 5.29×`**, species-resolved RDF only; shells split at `9.90 Å`, 1-WL separates at round 2) |
