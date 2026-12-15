# `clave` — Zero-Float Proof Certificates for Global Cycle Carries (`Γx = Tz`)

**Two genuinely different 3D crystals. Identical under every local distance and message-passing measurement out to `7.28 Å`. How far do you have to look before reality gives itself away?**

**One railway transfer loop. Continuous linear programming says minimum passenger wait is `0` minutes; integer `60`-minute periodicity jumps the unavoidable wait to `45`. Since 2012, the official [PESPlib railway & bus leaderboard](https://timpasslib.aalto.fi/pesplib.html) has carried a four-word disclaimer: *"Lower bounds are not verified."***

Both phenomena are governed by one cohomological equation—local edge differences `x` around closed cycles `Γ` must sum to an integer multiple `z` of a period or lattice `T`:

`Γx = Tz`, with `z ∈ ℤ^m`.

![Local Blindness vs. Global Integer Cycle Carry](docs/blind_horizon_gamma_x_tz.svg)

`clave` is an open, zero-dependency Python 3.9+ mathematical sprint (**December 14–25, 2026**, `MIT` license). Every scientific claim is checked deterministically in seconds as a **pure JSON proof certificate** (`certs/**/*.cert.json`) by `referee/verify_white.py` (**`0` floating-point literals in its AST**, **`0` external packages**, **`0` arbitrary code execution**).

## Mint Your First Proof Certificate in 5 Minutes

Open **[`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md)** for **15 unclaimed targets** across three difficulty rungs and three pure-stdlib certificate generators in `examples/`:

```sh
python3 -I -B clave.py                                 # Scoreboard & 58-file SHA-256 preflight
python3 -I -B clave.py white                           # Verify all 3 seed + 4 community .cert.json proofs
python3 -I -B -m unittest discover -s tests -v         # Run 22 unit & PR-security tests on verify_white.py
python3 -I -B examples/mint_blind_crystal_pair.py --grid-mod 5 --scale "3/2" --out certs/community/m5_pair.cert.json
```

## Live Track 1 — [The White Dozen (`2 / 12` Slots Filled)](docs/WHITE_DOZEN_GALLERY.md)

Can local cutoff descriptors and message-passing GNNs (`SchNet`, `SOAP-2`, `k`-round 1-WL MPNNs) distinguish real periodic crystals? Qualifying pairs (`d_NN ∈ [1.30, 3.20] Å`, `R_c ≥ 6.00 Å`, `R_c / d_NN ≥ 2.20`, `≤ 3` pairs per `topology_family` across `≥ 4` framework families; full 12-slot board in **[`docs/WHITE_DOZEN_GALLERY.md`](docs/WHITE_DOZEN_GALLERY.md)**):

| Slot | Crystal Isomer Pair | Framework Family (`≤ 3`) | `d_NN` | Blind `R_c` | `R_c / d_NN` | Models Blinded Inside `R_c` | Proof Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01 / 12** | `4H (ABCB)` vs `8H₂ (ABACBCAB)` | `hex_tetrahedral_polytype` (`1/3`) | `3.15 Å` | **`7.28 Å`** | **`2.31×`** | Exact 2-Body RDF / SOAP-2 | `certs/car05_blind_crystal_seed.cert.json` |
| **02 / 12** | `P4₁` Chiral Screw vs Staircase Glide | `tetragonal_screw_framework` (`1/3`) | `2.60 Å` | **`6.36 Å`** | **`2.45×`** | RDF **+ `∞`-round 1-WL GNN** | `certs/community/tetragonal_m4_screw_vs_glide.cert.json` |
| **03–11** | *OPEN — Zeolites (`SOD`/`LTA`), Spinels, `12H` SiC, Quartz nets* | *Requires `≥ 2` new families* | *`1.3–3.2 Å`* | *`≥ 6.00 Å`* | *Beat `2.45×`* | *RDF / 1-WL / `SO(3)` balls* | *Claim via PR ([`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md))* |
| **12 / Vault** | *Open Race vs Pre-Committed Day-12 `SO(3)` + Ewald Witness* | *SHA-256 locked (`slot_15`)* | *`1.3–3.2 Å`* | *`>> 7.28 Å`* | *Frontier* | *24-rot `SO(3)` congruence* | `certs/HIDDEN_BONUS_VAULT.json` |

## Live Track 2 — Official PESPlib Zero-Float Duals (`Γx = 60z`)

`referee/verify_white.py` pins the exact canonical graph SHA-256 of all **22 official [PESPlib](https://timpasslib.aalto.fi/pesplib.html) benchmarks** (after auditing Aalto's `set-01/02/03.tar.gz` archives and correcting 20 `#`-comment line-count offsets on `pesplib.html`) and verifies complete Odijk + Nemhauser–Wolsey Mixed-Integer Rounding / Chvátal-Gomory cut DAGs without floats:

| Benchmark | Network Type | Events & True Arcs | Zero-Float Certified Dual LB (`clave`) | 2026 Unverified MIP LB | 2026 Best Primal Timetable | Status / Certificate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`BL1`** | Bus (`Set-02`) | `2,688` / `7,985` | **`1,665,297`** (`233141661/140`) | `3,668,148` *(unverified)* | `6,134,104` (Ramos, Aug 2026) | **VERIFIED** (`certs/community/pesplib_bl1_mir_dual.cert.json`) |
| **`R1L1`** | Rail (`Set-01`) | `3,664` / `6,385` | **`6,087,821`** (`15341311001/2520`) | `20,230,655` *(unverified)* | `29,824,049` (Ramos, Aug 2026) | **VERIFIED** (`certs/community/pesplib_r1l1_mir_dual.cert.json`) |
| **`BL2–BL4`** | Bus (`Set-02`) | `2,606–3,816` / `7,485–13,499` | *Unclaimed (`0` verified)* | `3,131,491–3,943,811` | `5,775,151–6,337,431` | *OPEN ([`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md))* |
| **`R1L2–R4L4`** | Rail (`Set-01`) | `3,668–8,384` / `6,543–17,754` | *Unclaimed (`15` rail open)* | `16,479,500–27,243,900` | `25,877,852–46,345,944` | *OPEN (`Car 10` & `Car 14` targets)* |

## Four Manifestations of `Γx = Tz` Across the Repository

| Lane | Reference Module | Cycle Equation `Γx = Tz` | External Literature Baseline (`harbors/`) |
| :--- | :--- | :--- | :--- |
| **Dial** | `lanes/dial.py` | Periodic crystal quotient graph `(V, E, ℤ^3)` cycle voltages | [IZA Zeolite Atlas (`SOD`, `CRS`)](https://www.iza-structure.org/databases/) & [Pozdnyakov et al. (`arXiv:2001.11696`)](https://arxiv.org/abs/2001.11696) |
| **Field** | `lanes/field.py` | Periodic Event Scheduling (`PESP`) arc tensions `mod 60` | [PESPlib (`timpasslib.aalto.fi`)](https://timpasslib.aalto.fi/pesplib.html) (`BL1.txt` & `R1L1.txt` shipped in `harbors/pesplib/`) |
| **Mirror** | `lanes/mirror.py` | `2`-adic / `q`-adic skew carry walk (`2 x_{t+1} = q x_t + b`) | [Tao (2022)](https://arxiv.org/abs/1909.03562), [Toguchi (May 2026, `n <= 21`)](https://github.com/toguchitaku/syrac-extremal-fourier), [Petojević & Tamura (Nov 2026, `n <= 150`)](https://doi.org/10.13140/RG.2.2.19424.03841) |
| **Wheel** | `lanes/wheel.py` | Contracted circle rotation & Farey winding cocycle `z ∈ ℤ` | Closed-form `1/q` locking plateaus (`1/3 → [4/7, 9/14]`) & [`docs/CAR02_GAMMA_X_TZ.md`](docs/CAR02_GAMMA_X_TZ.md) |

## Live 12-Day Schedule (`Dec 14` → `Dec 25, 2026`)

`[✓ Car 1] [⬜ Car 2] [▪ Car 3] [▪ Car 4] [▪ Car 5] [▪ Car 6]` **`||`** `[▫ Car 7] [▫ Car 8] [▫ Car 9] [▫ Car 10] [▫ Car 11] [◇ Car 12 · WHITE]`

- **Days 1–6 (`Cars 1–6`, Dec 14–19):** Pre-registered daily releases SHA-256-locked on Day 1 in `SEALED_6DAY_RAMP.json` (`Car 2` cross-lane equivalence proof live today in [`docs/CAR02_GAMMA_X_TZ.md`](docs/CAR02_GAMMA_X_TZ.md)).
- **Days 7–12 (`Cars 7–12`, Dec 20–25):** Open declarative proof sprint toward **`keystone.white`** (`16/16` PESPlib rail duals, Base-`3` Syracuse `n ≥ 51` mole crossing & `n ≥ 160`, `12/12` White Dozen crystals, and a Dec 24 public randomness-beacon solver test).
- **Automated Zero-Code-Execution CI:** Pull requests adding `certs/community/*.cert.json` files run through `tests/test_verify_white.py` and `ci/sengu_clean_lot.sh` across Python 3.9, 3.11, and 3.12 under a 5-minute timeout.
