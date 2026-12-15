# Contributing to `clave`

`clave` is an open, transparent 12-day mathematical hackathon (`Dec 14–25, 2026`) run in the public domain of goodwill (`MIT` license). There are no sign-up forms, no credential gates, and no status hierarchies—the Git log and the zero-float referee (`referee/verify_white.py`) are the entire governance layer.

## How to Contribute (Starting Day 1)

1. **Declarative Proof Certificates Only (`certs/community/*.cert.json`):**
   To keep verification deterministic, fast, and immune to arbitrary code execution, community milestones are submitted as pure JSON proof certificates rather than executable solver binaries or Python/C plugins. You may use any tool you like offline (MIP solvers, SAT solvers, C/Rust/CUDA, Lean, computer algebra, or autonomous coding agents) to *discover* a witness, then export the witness to `certs/community/<descriptive_slug>.cert.json` following `certs/SCHEMA.md`.
2. **Verify Locally Before Opening a Pull Request (< 5s):**

```sh
python3 -I -B clave.py white certs/community/<descriptive_slug>.cert.json
```

3. **Zero Floating-Point Tokens:**
   `referee/verify_white.py` bans floating-point literals in its own AST and rejects decimal or scientific-notation strings in `.cert.json` files. Use exact integers or `"numerator/denominator"` strings.
4. **Bug Reports & Referee Tightening:**
   If you find a mathematical gap, an edge case in `verify_white.py`, or a cleaner verification algorithm that preserves the zero-float AST invariant and stdlib-only portability, open an issue or pull request with a minimal reproducing test case.
