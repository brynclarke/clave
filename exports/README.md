# Standalone Pocket Tools (`exports/`)

Every utility in this folder uses only the Python 3 standard library, has **zero imports** from internal modules, and requires zero familiarity with project terminology:

1. `dds_spur_probe.py` — Exact arithmetic-ray spurious-tone evaluator for multi-stage digital phase and quantized carry accumulators (benchmarked live against a 64-draw blind random frequency-probe baseline).
2. `pesp_timetable_eval.py` — Exact modulo-`T` Periodic Event Scheduling Problem (PESP) verifier supporting both in-memory `(potentials, activities)` tuples and official PESPlib semicolon-delimited `N; O; T; L; U; W` instance and `N; D` duration files (`T = 60`).
3. `crystal_horizon_probe.py` — Exact periodic coordination-sequence and local-cutoff indistinguishability horizon calculator for crystal frameworks.
4. `operators_onefile.py` — Single-file portable bundle combining core staircase, coordination-horizon, max-plus cycle-mean, and spur evaluators.
