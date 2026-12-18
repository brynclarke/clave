# Exact Quartered Quaternion-Hecke Graph Certificates (`D = 7`)

Zero-float, standard-library Python 3.9+ reference scripts constructing Bruhat–Tits quotient and Ramanujan-certificate models from the quartered maximal order of reduced discriminant `7` in $B_{\infty, 7} = (-1, -7)_{\mathbb{Q}}$:

```text
O = Z[1, i, (1+j)/2, (i+ij)/2],  i^2 = -1, j^2 = -7, ij = -ji.
```

## Contents

1. **`build_t5_level11.py` — Level-11 Norm-5 Bruhat–Tits Schreier Quotient (`330` vertices):**
   Enumerates the `24` elements of reduced norm `5`, quotients on the right by the `4` norm-one units `O^x = {+-1, +-i}` to obtain `6` neighbor classes, constructs the generated projective group of order `660` modulo `11`, and quotients by the projective unit stabilizer `<S>` (`S^2 = -I`) to obtain a connected, non-bipartite, symmetric `6`-regular graph on `330` vertices (`adjacency_sha256 = 89b05e2c483491f4153552683da58b576e0f32808d5adad8e98d409b94f38c97`).
   - **Spectral verification (`0` AST floats, `0` `ast.Div`):** Fraction-free symmetric integer Bareiss / Sylvester elimination computes the exact inertia `(positive, negative, zero) = (329, 1, 0)` of `20 I - A^2` in `~5.6 s`. Because the graph is connected and non-bipartite, the sole negative eigenvalue is `20 - 6^2 = -16` on the constant eigenvector, certifying `lambda^2 <= 20` on all `329` nontrivial directions without computing floating-point eigenvalues.
   - **Classical Brandt scope:** Because `(5 / 11) = +1`, norm-`5` steps carry square determinants modulo `11`, so this `330`-vertex `PSL_2(F_11) / <S>` quotient is one of two isomorphic connected components of the `660`-vertex `PGL_2(F_11) / <S>` Brandt graph.

2. **`x30_7_sexagesimal_hinge.py` — Sexagesimal `(2, 3, 5)` Complex `X_{30; 7}` & Level-7 Cover (`196` vertices):**
   Certifies the `3 + 4 + 6 = 13` prime generators in the Gaussian first-quadrant coset gauge (`x_0 >= 1, x_1 >= 0`), all `54` bijective commuting squares (with gauge-specific `+-i` carry tallies `4/12`, `12/18`, and `0/24`), `72/72` closed `(2, 3, 5)` Yang–Baxter `3`-cubes, and pure-integer Sturm Ramanujan bounds across all nontrivial factors of the `196`-vertex torsion-free level-`7` Frobenius-jet congruence cover.

## Reproduction

```sh
python3 -I -B quaternion_hecke/build_t5_level11.py
python3 -I -B quaternion_hecke/x30_7_sexagesimal_hinge.py --self-check
```
