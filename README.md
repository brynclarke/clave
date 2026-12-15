# `clave` — Twelve-Day Jump to *The White Keystone* (`Γx = Tz`)

Twelve lunar months (`354` days) fall short of the solar year by `11–12` intercalary days; twelve pure musical fifths (`(3/2)^12`) overshoot seven octaves (`2^7`) by `531,441 / 524,288`. Whenever local steps wrap around a closed cycle, an irreducible integer carry refuses to vanish:

`Γx = Tz`

`clave` is an open, zero-dependency mathematical hackathon running from **December 14 to December 25, 2026**—modeled on Evel Knievel's first 12-car jump at Kellogg, Idaho (1 June 1966)—testing how far four manifestations of that single modular-carry equation can be pushed using **zero-float proof certificates** (`int` and `fractions.Fraction` only; IEEE-754 `float` is AST-banned inside `referee/verify_white.py`).

## One Operator Across Four Lanes

| Lane | Module | Cycle Matrix `Γx = Tz` | External Literature Baseline (`harbors/`) |
| :--- | :--- | :--- | :--- |
| **Wheel** | `lanes/wheel.py` | Contracted circle rotation & Farey winding cocycle `z ∈ ℤ` | Exact `1/q` devil's staircase locking plateaus (`1/3 → [4/7, 9/14]`) |
| **Mirror** | `lanes/mirror.py` | `2`-adic / `q`-adic skew carry walk (`2 x_{t+1} = q x_t + b`) | Tao (2022), Toguchi (May 2026, `n <= 21`), Petojević & Tamura (Nov 2026, `n <= 150`) |
| **Dial** | `lanes/dial.py` | Periodic crystal quotient graph `(V, E, ℤ^3)` cycle voltages | IZA Sodalite (`SOD`: `4, 10, 20, 34`) & Cristobalite (`4, 12, 24, 42`) shells |
| **Field** | `lanes/field.py` | Periodic Event Scheduling (`PESP`) arc tensions `mod T` (`T = 60`) | PESPlib (`timpasslib.aalto.fi/pesplib.html`, all `22` official instances pinned) |

## Live 12-Car Scoreboard (`Dec 14` → `Dec 25, 2026` · `#FFFFFF`)

`[⬜ Car 1] [▪ Car 2] [▪ Car 3] [▪ Car 4] [▪ Car 5] [▪ Car 6]` **`||`** `[▫ Car 7] [▫ Car 8] [▫ Car 9] [▫ Car 10] [▫ Car 11] [◇ Car 12 · WHITE]`

- **Cars 1–6 (`Dec 14–19`, Pre-Registered Ramp):** Six daily baseline and theorem releases SHA-256-locked on Day 1 in `SEALED_6DAY_RAMP.json`.
- **Cars 7–12 (`Dec 20–25`, Airborne Open Flight):** Community zero-float proof sprint toward **`keystone.white`**, featuring a **24-hour Live Beacon Autonomous Solver Flash** on December 24 (`Car 11`) where the `00:00Z` NIST/Bitcoin beacon draws an unseen `T = 60` PESP slice and composite carry-wedge modulus `q_beacon` for `< 24h` autonomous `.cert.json` generation.
- **Qualifying Paddock Open Tonight (`certs/community/`):** Pull requests adding valid `*.cert.json` proofs to `certs/community/` (see `certs/SCHEMA.md` and `CONTRIBUTING.md`) are open immediately and verified automatically in CI.

## What Is Seeded Today vs. What Is Open for Day 12 (`keystone.white`)

1. **PESPlib Verified Lower Bounds (`Γx = 60z`):**
   - *Seeded today (`car01_pesp_farkas_seed.cert.json`):* 3-event modulo-`60` Odijk cycle cut + `1/15` Farkas dual closing `45 == 45`, complete zero-float **Chvátal-Gomory / Nemhauser–Wolsey MIR cut DAG** verification + official 22-instance topology pinning in `referee/verify_white.py`, and semicolon-CSV verification in `exports/pesp_timetable_eval.py`.
   - *Day-12 target:* Standalone zero-float Farkas/MIR/CG lower-bound certificates across all **16 open PESPlib railway instances (`R1L1–R4L4`)**—whose official table states *"Lower bounds are not verified"*—plus at least one improved bound or timetable submission.
2. **Base-`3` & Base-`q` Syracuse Global Fourier Spectrum (`ℤ/q^nℤ`):**
   - *Seeded today (`car03_syracuse_wedge_seed.cert.json`):* Exact `ℚ(ζ_3)` norm `M_1^2 = 1/3`, live 128-bit Machin-`π` recomputation of exhaustive `q = 3` (`n = 1..5`), a declarative Negative-Binomial prefix-tree global certificate covering all `13,122` primitive modes at `n = 9`, central-value/cycle-line enclosures (`m = 15, 51`), and Catalan/Fermat carry-wedge crossovers (`q = 9 → n_* = 63`, `257 → 521`, `513 → 329`).
   - *Day-12 target:* Standalone zero-float `.cert.json` certificates crossing **1 full mole (`n >= 51`, `1.43 × 10^24 > N_A`)** at Car 7 and **surpassing Petojević & Tamura's November 2026 `n = 150` computer-assisted table (`n >= 160`, `> 10^75` states)** plus multi-base `M_n(2, q)` at Car 10.
3. **The White Dozen — Multi-Topology Blind Periodic Crystals (`Γx = z ∈ ℤ^3`):**
   - *Seeded today (`car05_blind_crystal_seed.cert.json`):* Exact rational Gram-matrix pairs for `Ice Ih` vs `Ice Ic` and `4H` vs `8H_2` tetrahedral polytypes (`7.28 Å` in water ice).
   - *Day-12 target:* `12` real periodic crystal isomer pairs meeting strict anti-cheese criteria: physical bond scale `d_NN ∈ [1.30 Å, 3.20 Å]`, cutoff `R_c >= 6.0 Å`, dimensionless horizon **`R_c / d_NN >= 2.2`**, and **at most 3 pairs per parent framework topology** (`>= 4` distinct 3D crystal families).

## 60-Second Cold Verification (Python 3.9+ Stdlib & Optional C99 Only · `0` `pip` Packages)

```sh
python3 -I -B clave.py              # 12-Car scoreboard & runtime/manifest preflight
python3 -I -B clave.py white        # AST-float-banned rational referee on certs/*.cert.json
python3 -I -B clave.py check        # Full 11-stage clean-lot /tmp rebuild & 12 adversarial probes
```

## Repository Map

- `certs/` — Seed `.cert.json` proofs, `SCHEMA.md`, `HIDDEN_BONUS_VAULT.json`, and open `certs/community/` paddock.
- `referee/` — `verify_white.py` (`0` floats in AST), 7-gate architecture checker `clave_referee.py`, and drift/claim auditors.
- `lanes/` — Compact (`<= 150`-line) reference implementations of `wheel.py`, `dial.py`, `field.py`, `mirror.py`, and `seams.py`.
- `harbors/` — Literature ground-truth checks against Tao/Toguchi/Petojević–Tamura, IZA zeolite tables, PESPlib, and Farey plateaus.
- `exports/` — Zero-jargon standalone stdlib utilities (`pesp_timetable_eval.py`, `dds_spur_probe.py`, `crystal_horizon_probe.py`, `operators_onefile.py`).
- `crucible/` & `scars/` — Hash-chained interval calibration CLI (`crucible.py ask|probe|bet|settle`) and negative-result regression guards.
