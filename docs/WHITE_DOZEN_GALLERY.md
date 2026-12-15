# The White Dozen — Live 12-Slot Crystal Blindness Gallery (`Γx = z ∈ ℤ^3`)

**Two genuinely different 3D crystals. Identical under every local distance and message-passing measurement out to `R_c`. How far do you have to look before reality gives itself away?**

![Local Blindness vs. Global Integer Cycle Carry](blind_horizon_gamma_x_tz.svg)

## Rules of the 12-Slot Challenge (`qualifies_white_dozen: true`)

To prevent trivial lattice inflation or single-family polytype padding, `referee/verify_white.py` (`0` floating-point literals in its AST) enforces four exact rational invariants on every qualifying slot:

1. **Physical Covalent/Framework Bond Scale:** Nearest-neighbor bond length **`d_NN ∈ [1.30 Å, 3.20 Å]`** (`[13/10, 16/5] Å`).
2. **Macroscopic Blindness Radius:** Strict local indistinguishability out to **`R_c ≥ 6.00 Å`** (`R_c^2 ≥ 36 Å^2`).
3. **Dimensionless Shell Horizon:** **`R_c / d_NN ≥ 11/5 = 2.20`** (`(R_c / d_NN)^2 ≥ 121/25 = 4.84`), ruling out shallow first-shell polytypes such as `Ice Ih` vs `Ice Ic` (`R_c / d_NN = √(8/3) = 1.63 < 2.20`).
4. **Multi-Family Structural Diversity:** At most **`3` slots per `topology_family`**, requiring **at least `4` distinct 3D framework families** across the 12 slots.

## Live Gallery Status: `2 / 12` Slots Filled (`2 / 4+` Families · Max `R_c = 7.28 Å` · Max `R_c / d_NN = 2.45×`)

| Slot | Status | Crystal Isomer Pair | Topology Family (`≤ 3`) | `d_NN` (`Å`) | Blind `R_c` (`Å`) | `R_c / d_NN` | Local Models Blinded Inside `R_c` | Splitting Shell | Proof Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| *0 (Ref)* | *Warmup* | `Ice Ih (2H)` vs `Ice Ic (3C)` | `hex_tetrahedral` *(non-qualifying)* | `2.76` | `4.50` | `1.63×` *(< 2.20)* | 2-Body RDF + `∞`-round 1-WL MPNN | `4.59 Å` (`d²=25/24`) | `certs/car05_blind_crystal_seed.cert.json` |
| **Slot 01** | **VERIFIED** | `4H (ABCB)` vs `8H₂ (ABACBCAB)` | `hex_tetrahedral_polytype` (`1/3`) | `3.15` | **`7.28`** | **`2.31×`** (`√(16/3)`) | Exact 2-Body RDF / SOAP-2 radial shells | `8.54 Å` (`d²=11/4`) | `certs/car05_blind_crystal_seed.cert.json` |
| **Slot 02** | **VERIFIED** | `P4₁` Chiral Screw vs Staircase Glide | `tetragonal_screw_framework` (`1/3`) | `2.60` | **`6.36`** | **`2.45×`** (`√6`) | 2-Body RDF **+ `∞`-round 1-WL GNN** (`SchNet`/MPNN) | `6.54 Å` (`d²=19`) | `certs/community/tetragonal_m4_screw_vs_glide.cert.json` |
| **Slot 03** | *OPEN* | *Target: `5`-Grid Tetragonal Screw vs Glide (`m=5`)* | `tetragonal_screw_framework` (`2/3`) | *`~2.60`* | *`≥ 6.36`* | *`≥ 2.45×`* | *RDF + `∞`-round 1-WL GNN (`mint_blind_crystal_pair.py --grid-mod 5`)* | *`d²=19`* | *Claim via PR (`GOOD_FIRST_CERTS.md`)* |
| **Slot 04** | *OPEN* | *Target: `12H` / `15R` SiC Polytypes (`a = 3.10 Å`)* | `hex_tetrahedral_polytype` (`2/3`) | *`1.90`* | *`≥ 6.20`* | *`≥ 3.26×`* | *RDF + multi-round 1-WL (`d² ≥ 4`)* | *`> 6.20 Å`* | *Claim via PR* |
| **Slot 05** | *OPEN* | *Target: IZA `SOD` Loewenstein `Al/Si` Ordering Pair* | `zeolite_sod_cage` (`0/3`) | *`~3.10`* | *`≥ 6.20`* | *`≥ 2.20×`* | *All-atom `SO(3)` 3D balls + 1-WL (`Pozdnyakov` / Ewald split)* | *`> R_c`* | *Claim via PR* |
| **Slot 06** | *OPEN* | *Target: IZA `LTA` / `CHA` / `FAU` Zeolite Isomers* | `zeolite_lta_cha_fau` (`0/3`) | *`1.65–3.15`* | *`≥ 6.00`* | *`≥ 2.20×`* | *RDF + 1-WL / 3-body angular GNNs* | *`> R_c`* | *Claim via PR* |
| **Slot 07** | *OPEN* | *Target: Cubic Spinel / Inverse-Spinel Cation Order* | `cubic_spinel_octa` (`0/3`) | *`1.90–2.95`* | *`≥ 6.00`* | *`≥ 2.20×`* | *RDF + `k`-round 1-WL MPNN* | *`> R_c`* | *Claim via PR* |
| **Slot 08** | *OPEN* | *Target: Rocksalt / Perovskite Superlattice Orderings* | `cubic_perovskite_rocksalt` (`0/3`) | *`2.00–2.90`* | *`≥ 6.00`* | *`≥ 2.20×`* | *RDF + 1-WL / Pauling homometric shells* | *`> R_c`* | *Claim via PR* |
| **Slot 09** | *OPEN* | *Target: Chiral Quartz / Cristobalite `3₁` vs Glide Nets* | `trigonal_silica_net` (`0/3`) | *`1.61–3.06`* | *`≥ 6.00`* | *`≥ 2.20×`* | *RDF + `∞`-round 1-WL GNN* | *`> R_c`* | *Claim via PR* |
| **Slot 10** | *OPEN* | *Target: Clathrate / Prussian-Blue Vacancy Frameworks* | `cubic_vacancy_cage` (`0/3`) | *`2.10–3.10`* | *`≥ 6.00`* | *`≥ 2.20×`* | *RDF + 1-WL + `nb_loop_per_site` universal-cover loops* | *`> R_c`* | *Claim via PR* |
| **Slot 11** | *OPEN* | *Target: Highest Dimensionless `R_c / d_NN` Record* | *Any family (`≤ 3` cap)* | *`1.30–3.20`* | *`≥ 8.00`* | *Beat `2.45×`* | *RDF + 1-WL + `SO(3)` local congruence* | *`> R_c`* | *Claim via PR* |
| **Slot 12** | *OPEN / VAULT* | *Ultra-Deep All-Atom `SO(3)` + Ewald Split (`slot_15`)* | *Pre-committed SHA-256 (`HIDDEN_BONUS_VAULT.json`)* | *`1.30–3.20`* | *`>> 7.28`* | *Frontier* | *Exact 24-rotation 3D `SO(3)` ball congruence (`so3_ewald_carry_pair`)* | *Ewald `ΔVar(Φ)`* | *Open race vs Sealed Day-12 Vault* |

## Mint a New Slot Locally in Under 5 Seconds

```sh
python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 5 --scale "3/2"     --out certs/community/tetragonal_m5_screw_vs_glide.cert.json
python3 -I -B clave.py white
```
