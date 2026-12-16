# `clave` — Zero-Float Proof Certificates for Global Cycle Carries (`Γx = Tz`)

**Two genuinely different 3D crystals. Identical under every local 3D `SO(3)` atom-ball measurement out to `15.54 Å`—and on inverse-spinel exchange-twin sublattices, identical under radial shells and `∞`-round 1-WL message passing at `16.88 Å` (`5.66× d_NN`) and beyond, separating only on closed `4`-loops. How far do you have to look before reality gives itself away?**

**One railway transfer loop. Continuous linear programming says minimum passenger wait is `0` minutes; integer `60`-minute periodicity jumps the unavoidable wait to `45`. Since 2012, the official [PESPlib railway & bus leaderboard](https://timpasslib.aalto.fi/pesplib.html) has carried a four-word disclaimer: *"Lower bounds are not verified."***

Both phenomena are governed by one cohomological equation—local edge differences `x` around closed cycles `Γ` must sum to an integer multiple `z` of a period or lattice `T`:

`Γx = Tz`, with `z ∈ ℤ^m`.

![Local Blindness vs. Global Integer Cycle Carry](docs/blind_horizon_gamma_x_tz.svg)

`clave` is an open, zero-dependency Python 3.9+ mathematical sprint (**December 14–25, 2026**, `MIT` license). Every scientific claim is checked deterministically in seconds as a **pure JSON proof certificate** (`certs/**/*.cert.json`) by `referee/verify_white.py` (**`0` floating-point literals in its AST**, **`0` external packages**, **`0` arbitrary code execution**).

## Mint Your First Proof Certificate in 5 Minutes

Open **[`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md)** for **15 open targets** across three difficulty rungs and eight pure-stdlib certificate generators in `examples/`:

```sh
python3 -I -B clave.py                                 # Scoreboard & SHA-256 manifest preflight
python3 -I -B clave.py white                           # Verify all 3 seed + 15 community .cert.json proofs
python3 -I -B -m unittest discover -s tests -v         # Run 48 unit, anti-forgery & PR-security tests
python3 -I -B examples/mint_spinel_exchange_twins.py --out /tmp/slot07.cert.json
```

**Hear the seam.** Tap `abbabaaabaaa` and `aaabbaababaa`, accenting the `b`s. They have identical accent-pair counts at every cyclic lag. If each click throws a railway switch, will the two timetables cost the same? Run `python3 -I -B examples/rhythm_lift.py` (add `--out-dir /tmp/rhythm` to keep the four proofs).

**Predict the eclipse.** `python3 -I -B examples/carry_eclipse.py --envelope` uses 120 levels to predict when `8997` overtakes `2999` at `q = 3001`: level **1543** on the octave grid, **1549** in a smooth interpolation. Use `--mint /tmp/e.cert.json` for the referee's discrete proof, or `--wav /tmp/eclipse` and open `/tmp/eclipse/listen.html` for a blind listening test ending at 1200. The [sealed almanac and succession law](docs/carry_eclipse/README.md) distinguish the known target from the 35 blind moduli.

<details>
<summary>How to hide the difference for arbitrarily long excerpts</summary>

On `3,001` tracks, let `w = 934`, so `w² + w + 1 = 0` modulo `3,001`. A soft click sends `x → wx`; a loud one sends `x → 1 − wx`. Order matters: one bar moves every track by `1,135` in the first rhythm and by `0` in the second. Close the bar straight and you get **one circuit versus 3,001**. Glue it back with one extra turn `x → wx`, without spending another tick, and both have one fixed track and 1,000 triples.

Each tick takes one or two time units. Each circuit must close modulo `3,001`, so its minimum extra wait here is `−ticks mod 3,001`. Insert `1,089` soft clicks after every beat, or `1,089 + 9,003k` for any integer `k ≥ 0`. The padding is a multiple of three, so the switches are unchanged. Adding `9,003k` also leaves the waits unchanged.

With beat spacing `s`, any window of `3s` ticks samples at most three original beats, whose cyclic distributions match. At `3s + 1` the spaced `bbab` first distinguishes them. The listening horizon can grow without bound while the timetable costs stay fixed.

</details>

## Live Track 1 — [The White Dozen (`7 / 12` Slots Filled · `6 / 4+` Families Unlocked)](docs/WHITE_DOZEN_GALLERY.md)

Can local cutoff descriptors and message-passing GNNs (`SchNet`, `SOAP-2`, `k`-round 1-WL MPNNs, local `SO(3)` atom-centered balls) distinguish real periodic crystals? Qualifying pairs (`d_NN ∈ [1.30, 3.20] Å`, `R_c ≥ 6.00 Å`, `R_c / d_NN ≥ 2.20`, `≤ 3` pairs per `topology_family` across `≥ 4` framework families; full 12-slot board in **[`docs/WHITE_DOZEN_GALLERY.md`](docs/WHITE_DOZEN_GALLERY.md)**):

| Slot | Crystal Isomer Pair | Framework Family (`≤ 3`) | `d_NN` | Blind `R_c` | `R_c / d_NN` | Models Blinded Inside `R_c` | Proof Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01 / 12** | `4H (ABCB)` vs `8H₂ (ABACBCAB)` | `hex_tetrahedral_polytype` (`1/3`) | `3.15 Å` | **`7.28 Å`** | **`2.31×`** | Exact 2-Body RDF / SOAP-2 | `certs/car05_blind_crystal_seed.cert.json` |
| **02 / 12** | `P4₁` Chiral Screw vs Staircase Glide | `tetragonal_screw_framework` (`1/3`) | `2.60 Å` | **`6.36 Å`** | **`2.45×`** | RDF **+ `∞`-round 1-WL GNN** | `certs/community/tetragonal_m4_screw_vs_glide.cert.json` |
| **03 / 12** | `IZA CHA (SSZ-13, R-3m)` Loewenstein `Al/Si` (`Si/Al = 8.33`) | `zeolite_cha_cage` (`1/3`) | `3.08 Å` | **`8.94 Å`** | **`2.91×`** | Partial RDFs **+ `3`-round 1-WL GNN** | `certs/community/iza_cha_rhombohedral_loewenstein.cert.json` |
| **04 / 12** | `IZA SOD (Im-3m)` Loewenstein `Al/Si` (`Si/Al = 6.80`) | `zeolite_sod_cage` (`1/3`) | `3.14 Å` | **`15.54 Å`** | **`4.95×`** | **Continuous `SO(3)` 3D balls** + `k0_slab_term` (`80 meV/site`) | `certs/community/iza_sod_so3_ewald_loewenstein.cert.json` |
| **07 / 12** | `Mg[MgTi]O₄` Inverse-Spinel Exchange Twins (`Ti` vs `Mg`) | `cubic_spinel_octa` (`1/3`) | `2.98 Å` | **`16.88 Å`** | **`5.66×`** | Radial **+ `∞`-round 1-WL at all radii** (`nb_4_loops: 0≠4`) | `certs/community/cubic_spinel_rods_vs_crankshafts.cert.json` |
| **08 / 12** | `Mg[MgTi]O₄` All-Atom Inverse-Spinel Exchange Twins (`Mg`, `Ti`, `O`) | `cubic_spinel_octa` (`2/3`) | `1.83 Å` | **`16.88 Å`** | **`9.24×`** | Species-resolved RDF **+ `∞`-round 1-WL** (closed `Ti–Ti` 4-loops: `0≠4`) | `certs/community/cubic_spinel_all_atom_exchange_twins.cert.json` |
| **09 / 12** | `β`-Quartz-Metric Layer Polytypes `(HZ)` vs `(HHHZZZ)` | `trigonal_silica_net` (`1/3`) | `3.10 Å` | **`6.98 Å`** | **`2.26×`** | 2-Body RDF **+ `∞`-round 1-WL GNN** (`120°` hex cell) | `certs/community/trigonal_quartz_layers_hz_vs_hhhzzz.cert.json` |
| **05, 06, 10, 11** | *OPEN — `LTA`/`FAU`, `6+`-Layer Quartz, `12H` SiC* | *`6/4+` families live (`≤ 3` cap)* | *`1.3–3.2 Å`* | *`≥ 6.00 Å`* | *Beat `9.24×`* | *RDF / 1-WL / `SO(3)` balls* | *Claim via PR ([`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md))* |
| **12 / Vault** | *Open Race vs Pre-Committed Day-12 `SO(3)` + Ewald Witness* | *SHA-256 locked (`slot_15`)* | *`1.3–3.2 Å`* | *`> 16.88 Å`* | *Frontier* | *Continuous `SO(3)` congruence* | `certs/HIDDEN_BONUS_VAULT.json` |

## Live Track 2 — Official PESPlib Zero-Float Duals (`Γx = 60z`)

`referee/verify_white.py` pins the exact canonical graph SHA-256 of all **22 official [PESPlib](https://timpasslib.aalto.fi/pesplib.html) benchmarks** and verifies complete Nachtigall (1996) change-cycle / Odijk (1996) + Nemhauser–Wolsey Mixed-Integer Rounding / Chvátal-Gomory cut DAGs without floats:

| Benchmark | Network Type | Events & True Arcs | Zero-Float Certified Dual LB (`clave`) | 2026 Unverified MIP LB | 2026 Best Primal Timetable | Status / Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`BL1`** | Bus (`Set-02`) | `2,688` / `7,985` | **`3,302,781`** (`90.04%` of ref LB, up from `45.4%`) | `3,668,148` *(unverified)* | `6,133,852` (Faust, Dec 2026) | **VERIFIED** (`certs/community/pesplib_bl1_mir_dual.cert.json`) |
| **`R1L1`** | Rail (`Set-01`) | `3,664` / `6,385` | **`13,518,300`** (`66.82%` of ref LB, up from `30.1%`) | `20,230,655` *(unverified)* | `29,824,049` (Ramos, Aug 2026) | **VERIFIED** (`certs/community/pesplib_r1l1_mir_dual.cert.json`) |
| **`BL2–BL4`** | Bus (`Set-02`) | `2,606–3,816` / `7,485–13,499` | *Unclaimed (`3` bus open)* | `3,131,491–3,943,811` | `5,775,151–6,337,431` | *OPEN (`Car 8` Winter Solstice targets)* |
| **`R1L2–R4L4`** | Rail (`Set-01`) | `3,668–8,384` / `6,543–17,754` | *Unclaimed (`15` rail open)* | `16,479,500–27,243,900` | `25,877,852–46,345,944` | *OPEN (`Car 8` & `Car 10` targets)* |

## Live Track 3 — Base-`3` Syracuse Global `M_n(2, 3)` & Base-`q` Carry-Wedge (`Car 3` Live!)

- **Base-`3` Syracuse Prefix-Tree Covers (`certs/community/syracuse_q3_n26.cert.json`):** Certified zero-float global `M_n(2, 3)` covers now extend from the `n = 9` seed (`13,122` modes) through `n = 10, 11, 12` (`354,294` modes) and **`n = 26`** (`1,694,577,218,886` unit frequencies, `M_26 ∈ [4779553138/10^12, 4779553139/10^12]`, cold-verified in `< 3s`), surpassing Toguchi's May 2026 `n <= 21` exhaustive frontier on route to `Car 6` (`n = 22..39`) and `Car 7` (`n >= 51`, `1` mole).
- **Hardened Zero-Float Referee (`referee/verify_white.py`):** Strict JSON float/NaN token ban at parse time, provably complete metric-adaptive Gram image enumeration + `[0, 1)^3` mod-1 duplicate-site guard, per-site `species` + `bond_species` loop subgraphs, continuous `SO(3)` 3D frame canonicalizer (defeating `3-4-5` Pythagorean self-rotations), unit-plane 3-axis `k0_slab_term_meV` floor, and exact binomial-tail `2m + 128`-bit two-tier relative collars (`<= 500` depth) on both `central_value_enclosures` and `global_prefix_certificates`.

## Live 12-Day Schedule (`Dec 14` → `Dec 25, 2026`)

`[✓ Car 1] [✓ Car 2] [✓ Car 3] [▪ Car 4] [▪ Car 5] [▪ Car 6]` **`||`** `[▫ Car 7] [▫ Car 8] [▫ Car 9] [▫ Car 10] [▫ Car 11] [◇ Car 12 · WHITE]`

- **Days 1–6 (`Cars 1–6`, Dec 14–19):** Pre-registered daily releases SHA-256-locked on Day 1 in `SEALED_6DAY_RAMP.json`.
- **Days 7–12 (`Cars 7–12`, Dec 20–25):** Open declarative proof sprint toward **`keystone.white`** (`16/16` PESPlib rail duals, Base-`3` Syracuse `n ≥ 51` mole crossing & `n ≥ 160`, `12/12` White Dozen crystals, and a Dec 24 public randomness-beacon solver test).
