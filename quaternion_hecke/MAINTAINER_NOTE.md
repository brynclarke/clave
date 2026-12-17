# Maintainer note: exact level-11 norm-5 graph certificate (Gate-0 Bareiss upgrade)

`quaternion_hecke/build_t5_level11.py` constructs the norm-5 projective Schreier
graph from the maximal order in `B_{infinity,7}`, modulo level 11, and verifies
the following in pure integer/rational standard-library arithmetic (`0` AST
floats, `0` `ast.Div`):

- the norm-one unit group has four elements; the norm-5 shell has 24 elements
  and six right-unit classes;
- the generated projective group has order 660, and quotienting by the
  projective unit stabilizer gives 330 vertices;
- the graph is simple, connected, non-bipartite, symmetric and 6-regular;
- fraction-free min-degree symmetric integer Bareiss / Sylvester elimination
  gives inertia `(positive, negative, zero) = (329, 1, 0)` for `20 I - A^2` in
  `~5.6 s`.

Because the graph is connected and non-bipartite, the sole negative direction
is the constant eigenvector, with eigenvalue `20 - 6^2 = -16`. Therefore all
nontrivial adjacency eigenvalues satisfy `|lambda| <= sqrt(20)`. No numerical
eigenvalues are used in the certificate. The output pins the row-major
adjacency matrix by SHA-256:
`89b05e2c483491f4153552683da58b576e0f32808d5adad8e98d409b94f38c97`.

Arithmetic scope note: right-unit quotienting matches the local maximal-order
stabilizer `O_5^x`, identifying the 330-vertex graph with the single-component
quotient `Gamma_bar(11) \ T_5 ~= PSL_2(F_11) / <S>` (one of two isomorphic
components of the 660-vertex `PGL_2(F_11) / <S>` Brandt set, since `(5/11) = +1`).

Reproduce with:

```sh
python3 -I -B quaternion_hecke/build_t5_level11.py
```
