# The White Dozen — Live 12-Slot Crystal Blindness Gallery (`Γx = z ∈ ℤ^3`)

**Two genuinely different 3D crystals. Identical under every local distance and message-passing measurement out to `R_c`. How far do you have to look before reality gives itself away?**

![Local Blindness vs. Global Integer Cycle Carry](blind_horizon_gamma_x_tz.svg)

## Rules of the 12-Slot Challenge (`qualifies_white_dozen: true`)

To prevent trivial lattice inflation or single-family polytype padding, `referee/verify_white.py` (`0` floating-point literals in its AST) enforces four exact rational invariants on every qualifying slot:

1. **Physical Covalent/Framework Bond Scale:** Nearest-neighbor bond length **`d_NN ∈ [1.30 Å, 3.20 Å]`** (`[13/10, 16/5] Å`).
2. **Macroscopic Blindness Radius:** Strict local indistinguishability out to **`R_c ≥ 6.00 Å`** (`R_c^2 ≥ 36 Å^2`).
3. **Dimensionless Shell Horizon:** **`R_c / d_NN ≥ 11/5 = 2.20`** (`(R_c / d_NN)^2 ≥ 121/25 = 4.84`), ruling out shallow first-shell polytypes such as `Ice Ih` vs `Ice Ic` (`R_c / d_NN = √(8/3) = 1.63 < 2.20`).
4. **Multi-Family Structural Diversity:** At most **`3` slots per `topology_family`**, requiring **at least `4` distinct 3D framework families** across the 12 slots.

## Live Gallery Status: `7 / 12` Slots Filled (`6 / 4+` Crystal Families Live · Max `R_c = 16.88 Å` · Max `R_c / d_NN = 9.24×`)

| Slot | Status | Crystal Isomer Pair | Topology Family (`≤ 3`) | `d_NN` (`Å`) | Blind `R_c` (`Å`) | `R_c / d_NN` | Local Models Blinded Inside `R_c` | Separator | Proof Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| *0 (Ref)* | *Warmup* | `Ice Ih (2H)` vs `Ice Ic (3C)` | `hex_tetrahedral` *(non-qualifying)* | `2.76` | `4.50` | `1.63×` *(< 2.20)* | 2-Body RDF + `∞`-round 1-WL MPNN | `4.59 Å` (`d²=25/24`) | `certs/car05_blind_crystal_seed.cert.json` |
| **Slot 01** | **VERIFIED** | `4H (ABCB)` vs `8H₂ (ABACBCAB)` | `hex_tetrahedral_polytype` (`1/3`) | `3.15` | **`7.28`** | **`2.31×`** (`√(16/3)`) | Exact 2-Body RDF / SOAP-2 radial shells | `8.54 Å` (`d²=11/4`) | `certs/car05_blind_crystal_seed.cert.json` |
| **Slot 02** | **VERIFIED** | `P4₁` Chiral Screw vs Staircase Glide | `tetragonal_screw_framework` (`1/3`) | `2.60` | **`6.36`** | **`2.45×`** (`√6`) | 2-Body RDF **+ `∞`-round 1-WL GNN** (`SchNet`/MPNN) | `6.54 Å` (`d²=20`) | `certs/community/tetragonal_m4_screw_vs_glide.cert.json` |
| **Slot 03** | **VERIFIED** | `IZA CHA (SSZ-13, R-3m)` Loewenstein `Al/Si` (`Si/Al = 8.33`) | `zeolite_cha_cage` (`1/3`) | `3.08` | **`8.94`** | **`2.91×`** | Partial RDFs (`Al/Si`) **+ `3`-round 1-WL GNN** | `9.38 Å` (`3`-WL `d²=88`) | `certs/community/iza_cha_rhombohedral_loewenstein.cert.json` |
| **Slot 04** | **VERIFIED** | `IZA SOD (Im-3m)` Loewenstein `Al/Si` (`Si/Al = 6.80`) | `zeolite_sod_cage` (`1/3`) | `3.14` | **`15.54`** | **`4.95×`** (`√(49/2)`) | **Continuous `SO(3)` 3D balls** + `k0_slab_term` (`80 meV/site`) | `15.70 Å` (`r²=50`, `ΔVar=64/13`) | `certs/community/iza_sod_so3_ewald_loewenstein.cert.json` |
| **Slot 05** | *OPEN* | *Target: `12H` / `15R` SiC Polytypes (`a = 3.10 Å`)* | `hex_tetrahedral_polytype` (`2/3`) | *`1.90`* | *`≥ 6.20`* | *`≥ 3.26×`* | *RDF + multi-round 1-WL (`d² ≥ 4`)* | *`> 6.20 Å`* | *Claim via PR* |
| **Slot 06** | *OPEN* | *Target: IZA `LTA` / `FAU` / `MFI` Zeolite Isomers* | `zeolite_lta_fau_mfi` (`0/3`) | *`1.65–3.15`* | *`≥ 6.00`* | *`≥ 2.20×`* | *Partial RDFs + 1-WL / 3-body angular GNNs* | *`> R_c`* | *Claim via PR* |
| **Slot 07** | **VERIFIED** | `Mg[MgTi]O₄` Inverse-Spinel Exchange-Twin Sublattices | `cubic_spinel_octa` (`1/3`) | `2.98` | **`16.88`** | **`5.66×`** (`√32`) | Per-Site Radial **+ `∞`-round 1-WL at all radii** | `nb_4_loops: 0 ≠ 4` (`d²=24`) | `certs/community/cubic_spinel_rods_vs_crankshafts.cert.json` |
| **Slot 08** | **VERIFIED** | `Mg[MgTi]O₄` All-Atom Inverse-Spinel Exchange Twins (`Mg`, `Ti`, `O`; `28` atoms) | `cubic_spinel_octa` (`2/3`) | `1.83` | **`16.88`** | **`9.24×`** (`√(256/3)`) | Species-Resolved Per-Site RDF **+ `∞`-round 1-WL** (fixed point at `R_c`) | Closed `Ti–Ti` `4`-loops: `0 ≠ 4` per `Ti` (`d²=24`) | `certs/community/cubic_spinel_all_atom_exchange_twins.cert.json` |
| **Slot 09** | **VERIFIED** | `β`-Quartz-Metric Layer Polytypes `(HZ)` vs `(HHHZZZ)` | `trigonal_silica_net` (`1/3`) | `3.10` | **`6.98`** | **`2.26×`** (`√(117/23)`) | 2-Body RDF **+ `∞`-round 1-WL GNN** (`120°` hex cell) | `7.30 Å` (`d²=128/15`) | `certs/community/trigonal_quartz_layers_hz_vs_hhhzzz.cert.json` |
| **Slot 10** | *OPEN* | *Target: Deeper `6+`-Layer Quartz / Tridymite Silica Nets* | `trigonal_silica_net` (`2/3`) | *`3.10`* | *`≥ 9.00`* | *`≥ 2.90×`* | *Per-Site Radial + 1-WL / universal-cover loops* | *`> R_c` or `nb_loop`* | *Claim via PR* |
| **Slot 11** | *OPEN* | *Target: Highest Dimensionless `R_c / d_NN` Record* | *Any family (`≤ 3` cap)* | *`1.30–3.20`* | *`≥ 10.00`* | *Beat `9.24×`* | *RDF + 1-WL + `SO(3)` local congruence* | *`> R_c` or `nb_loop`* | *Claim via PR* |
| **Slot 12** | *OPEN / VAULT* | *Ultra-Deep All-Atom `SO(3)` + Ewald Split (`slot_15`)* | *Pre-committed SHA-256 (`HIDDEN_BONUS_VAULT.json`)* | *`1.30–3.20`* | *`> 16.88`* | *Frontier* | *Continuous 3D `SO(3)` ball congruence (`so3_ewald_carry_pair`)* | *Ewald `k0_slab_term`* | *Open race vs Sealed Day-12 Vault* |

## Mint a New Slot Locally in Under 5 Seconds

```sh
python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 5 --scale "3/2" --out certs/community/tetragonal_m5_screw_vs_glide.cert.json
python3 -I -B examples/mint_quartz_polytype_pair.py --word-a HZ --word-b HHHZZZ --out /tmp/slot09.cert.json
python3 -I -B examples/mint_spinel_exchange_twins.py --out /tmp/slot07.cert.json
python3 -I -B examples/mint_spinel_all_atom_pairs.py --pair twins --out /tmp/slot08.cert.json
python3 -I -B clave.py white
```
