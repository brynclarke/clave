# Contributing to `clave`

`clave` is an open 12-day mathematical sprint (`Dec 14–25, 2026`, `MIT` license). There are no sign-up forms or credential gates—the Git log and the zero-float referee (`referee/verify_white.py`) are the entire governance layer.

## Fastest Way to Start (`< 5 Minutes`)

Open **[`GOOD_FIRST_CERTS.md`](GOOD_FIRST_CERTS.md)**, pick an unclaimed target from Rung 1, Rung 2, or Rung 3, and run one of the three `< 85`-line pure-stdlib starter generators in `examples/`:

```sh
python3 -I -B examples/mint_carry_crossover.py --q 2049 --out certs/community/wedge_q2049_n225.cert.json
python3 -I -B clave.py white
python3 -I -B -m unittest discover -s tests -v
```

## Rules for Community Certificates (`certs/community/*.cert.json`)

1. **Declarative JSON Proofs Only (Zero Code Execution):**
   Community milestones are submitted as pure JSON proof certificates (`certs/community/<slug>.cert.json`) conforming to [`certs/SCHEMA.md`](certs/SCHEMA.md). You may use any offline tool (MIP/SAT solvers, C/Rust/CUDA, Lean, computer algebra, or coding agents) to *discover* a witness, then export it to exact rational JSON.
2. **Zero Floating-Point Tokens:**
   `referee/verify_white.py` bans `float` literals in its own AST and rejects decimal or scientific-notation strings (`1.5`, `1e-3`) in `.cert.json` files. Use exact integers or `"numerator/denominator"` strings.
3. **Bug Reports & Referee Tests:**
   If you find an edge case in `referee/verify_white.py`, add a reproducing unit test in `tests/test_verify_white.py` and open an issue or pull request.
