بدء مقاضاة أول قرصان يحاكم بأميركا منذ قرن

# Day 4 Introduction — The Sexagesimal Hinge at `D = 7`, Quartered Bruhat–Tits Quotients, All-Radii Spinel Cosets, and Six Referee Scars

**Baseline:** `brynclarke/clave` at `682ff62b694d5ec048bf9e0a2d3a6d09b3c33648` (`referee/verify_white.py` `kernel_sha = 57953691dd7e5540`, `0` AST floats, `20` tracked `.cert.json` files in tree: `18` verified by `clave.py white` / `ci/sengu_clean_lot.sh` plus `2` Carry Eclipse certificates under `docs/carry_eclipse/`).

## 1. Denominators Record Easy Division; Integer Residuals Record Hidden Exactness

When an irrational or non-abelian target is projected onto a fixed regular grid, the denominator records the primes chosen to make division terminate, whereas the unrounded integer residual records the primes where the grid approximation is secretly exact.

On Old Babylonian clay tablet YBC 7289 (`1; 24, 51, 10` $= \frac{30547}{21600}$ along the diagonal of a square of side `30`), the denominator $21600 = 2^5 \cdot 3^3 \cdot 5^2$ is purely `(2, 3, 5)`-smooth. Kept in exact integers, its Pell defect is

$$30547^2 - 2 \cdot 21600^2 = -791 = -7 \cdot 113.$$

Seven is the first prime whose reciprocal cannot terminate on a sexagesimal table—yet modulo `7` and modulo `113`, the scribe's fraction is an exact square root of `2` ($\frac{30547}{21600} \equiv 4 \pmod 7$ and $\equiv 62 \pmod{113}$), lifting uniquely up $\mathbb{Q}_7$ and $\mathbb{Q}_{113}$. Dividing out the third Heron–Pell unit $(1 - \sqrt{2})^8 = 577 - 408\sqrt{2}$ inside $\mathbb{Z}[\sqrt{2}]$ factors the tablet directly into primes of norms $-7$ and $113$ sharing the same irrational part $2\sqrt{2}$ and rational spacing $10$:

$$(30547 + 21600\sqrt{2})(577 - 408\sqrt{2}) = 19 + 24\sqrt{2} = (1 + 2\sqrt{2})(11 + 2\sqrt{2}),$$

with $17(1 + 2\sqrt{2})(11 + 2\sqrt{2}) = 30^2 - (17 - 12\sqrt{2})^2$ locked to the sexagesimal base via $2 \cdot 30 = 5 \cdot 12 = 60$.

At any single prime $p$, the Bruhat–Tits tree $\mathcal{T}_p$ has no cycles; global cycles appear only when distinct prime trees are folded across one another. If we ramify $\infty$ in a definite quaternion algebra over $\mathbb{Q}$ while keeping the entire sexagesimal triple $\{2, 3, 5\}$ split, Hilbert reciprocity $\prod_v (a, b)_v = +1$ forces **$D = 7$ as the first admissible finite hinge prime**. Inside $B_{\infty, 7} = (-1, -7)_{\mathbb{Q}}$ ($i^2 = -1, \; j^2 = -7, \; ij = -ji$), quartering $\mathbb{Z}[1, i, j, k]$ across half-integer diagonals yields the maximal order

$$\mathcal{O} = \mathbb{Z}\left[1, \; i, \; \omega_j, \; \omega_k\right], \qquad \omega_j = \frac{1 + j}{2}, \quad \omega_k = \frac{i + ij}{2} = i\omega_j,$$

of reduced discriminant $7$, unit group $\mathcal{O}^\times = \{\pm 1, \pm i\}$, Eichler mass $\frac{7 - 1}{24} = \frac{1}{4}$, and class number $h(\mathcal{O}) = 1$.

Our standalone Gate-0 reference script `quaternion_hecke/x30_7_sexagesimal_hinge.py` (`0` AST floats, `0` `ast.Div`, `0` referee-banned imports; `--self-check` returns `WHITE` in under a second) folds $\mathcal{T}_2 \times \mathcal{T}_3 \times \mathcal{T}_5$ onto a single vertex by inverting $30 = 2 \cdot 3 \cdot 5$:

1. **Gaussian first-quadrant coset gauge:** Because $4\operatorname{Nrd}(q) = x_0^2 + x_1^2 + 7(x_2^2 + x_3^2)$, no element of `(2, 3, 5)`-smooth norm can vanish on $(x_0, x_1)$. Right-multiplication by $\mathcal{O}^\times = \{\pm 1, \pm i\}$ places a unique representative of each right coset in $\{x_0 \ge 1, \; x_1 \ge 0\}$, fixing all `3 + 4 + 6 = 13` prime generators (`12, 16, 24` elements of norms `2, 3, 5` divided by `4` units).
2. **Gauge-specific square carries and `72/72` cube closure:** Across the `12 + 18 + 24 = 54` bijective commuting squares $\alpha_p \alpha_q = \beta_q \beta_p u$, fourth-root unit carries $u = \pm i$ occur on `4/12` of the `(2, 3)` squares, `12/18` of the `(2, 5)` squares, and `0/24` of the `(3, 5)` squares. **These individual twist tallies are specific to the Gaussian first-quadrant coset gauge** (right-multiplying chosen generators by $\pm i \in \mathcal{O}^\times$ shifts cocycle values across incident squares without changing the complex), whereas all `72/72` `(2, 3, 5)` Yang–Baxter $3$-cubes close consistently across both hemispheres.
3. **Level-`7` congruence cover (`196` vertices):** Quotienting by the Frobenius-jet ring $\mathcal{O}/7\mathcal{O}$ modulo the $C_2$ vertex stabilizer yields a `196`-vertex torsion-free cover whose commuting integer Hecke operators $T_2, T_3, T_5$ satisfy $\lambda^2 \lt 4p$ on every nontrivial factor via pure-integer Sturm chains (attaining its tightest margin on $T_2$ at the negative root $-(1 + 2\cos(\pi/7)) \approx -2.8019$ of $x^3 + 4x^2 + 3x - 1 = 0$, i.e. $2\cos(2\pi/7)$ shifted by `1`; this cubic divides the characteristic polynomial of $T_2$ with multiplicity `8`, whereas its sign-mirror $x^3 - 4x^2 + 3x + 1$ has multiplicity `0`).

## 2. Level-11 Norm-5 Bruhat–Tits Quotient & Division-Free Level-$N$ Splitting

`quaternion_hecke/build_t5_level11.py` constructs the level-`11` norm-`5` projective Schreier quotient directly from $\mathcal{O}$ (`330` vertices, `6`-regular, `990` undirected edges, `adjacency_sha256 = 89b05e2c483491f4153552683da58b576e0f32808d5adad8e98d409b94f38c97`) and certifies its Ramanujan spectral bound via fraction-free symmetric integer Bareiss / Sylvester inertia `(positive, negative, zero) = (329, 1, 0)` on `20 I - A^2` (`0` AST floats, `0` `ast.Div`, `~5.6 s`).

- **Arithmetic identification:** Right-unit classes match the local maximal-order stabilizer $\mathcal{O}_5^\times$, identifying the `330`-vertex graph canonically with $\overline{\Gamma}(11) \backslash \mathcal{T}_5 \cong \mathrm{PSL}_2(\mathbb{F}_{11}) / \langle S \rangle$. Because $\left(\frac{5}{11}\right) = +1$, norm-`5` generators have square determinants modulo `11`, so this `330`-vertex graph is one of two isomorphic connected components of the `660`-vertex $\mathrm{PGL}_2(\mathbb{F}_{11}) / \langle S \rangle$ Brandt graph.
- **Universal level-$N$ quartered splitting ($\gcd(N, 7) = 1$):** Working directly on the quartered $\mathbb{Z}$-basis $(1, i, \omega_j, \omega_k)$ via $i^2 = -1$, $\omega_j^2 - \omega_j + 2 = 0$, and $i\omega_j = (1 - \omega_j)i$ avoids `mod_inverse(2, N)` at even levels. For any integer $N$ coprime to `7`, choosing $(p, q)$ with $p^2 - p + q^2 + 2 \equiv 0 \pmod N$ gives an explicit division-free ring isomorphism $\Psi_N : \mathcal{O}/N\mathcal{O} \xrightarrow{\sim} M_2(\mathbb{Z}/N\mathbb{Z})$:

$$\Psi_N(i) = \begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}, \qquad \Psi_N(\omega_j) = \begin{pmatrix} p & q \\ q & 1 - p \end{pmatrix}, \qquad \Psi_N(\omega_k) = \begin{pmatrix} -q & p - 1 \\ p & q \end{pmatrix},$$

with Borel $\Gamma_0(N)$ orbit count $\frac{\psi(N) + \nu_2(N)}{2}$, where $\psi(N) = N \prod_{\ell \mid N}(1 + 1/\ell)$ and $\nu_2(N) = \#\{x \in \mathbb{Z}/N\mathbb{Z} : x^2 + 1 \equiv 0\}$.

## 3. All-Radii Finite $O_h$-Coset Equivalence on All-Atom Spinel Exchange Twins (`Dial`)

White Dozen Slot 08 (`certs/community/cubic_spinel_all_atom_exchange_twins.cert.json`, `28` sites: `8 Mg, 4 Ti, 16 O`) certifies species-resolved radial and `1`-WL fixed-point blindness at `16.88 Å` ($d^2 = 256$), separated by closed `Ti-Ti` `4`-loops (`0` vs `4` per `Ti` site at $d^2 = 24$). Its all-radii pair-shell and per-site distance-profile equivalence follows directly from a finite lattice-coset bijection:

1. **Primary proof — finite $(16\mathbb{Z})^3 / O_h$ coset bijection:** The supercell Gram matrix $G = \begin{psmallmatrix} 32 & 16 & 32 \\ 16 & 32 & 32 \\ 32 & 32 & 128 \end{psmallmatrix}$ factors over $\mathbb{Z}$ as $G = M^T M$ with $M = \begin{psmallmatrix} 4 & 4 & 0 \\ 4 & 0 & 8 \\ 0 & 4 & 8 \end{psmallmatrix}$ ($\det M = -256$), mapping all `28` fractional sites in both crystals into $\mathbb{Z}^3$. Although the doubled $1 \times 1 \times 2$ supercell lattice $M\mathbb{Z}^3$ has $|\mathrm{O}(G; \mathbb{Z})| = 12$, it contains the index-$16$ cubic sublattice $(16\mathbb{Z})^3 \subset M\mathbb{Z}^3$ preserved by all `48` signed axis permutations $O_h \subseteq \mathrm{O}_3(\mathbb{Z})$. Decomposing every inter-site difference coset $M(x_j - x_i + \mathbb{Z}^3)$ into `16` cosets of $(16\mathbb{Z})^3$ modulo $O_h$ yields **exact finite multiset equality** across all `6` species pairs (`Mg-Mg, Mg-Ti, Mg-O, Ti-Ti, O-Ti, O-O`) and across the empirical distribution $P_A = P_B$ of complete per-site multi-species distance profiles (`28` sites across `9` classes of sizes `2, 2, 2, 2, 4, 4, 4, 4, 4`). Direct shell enumeration through $d^2 \le 768$ (and extended runs through $d^2 \le 196{,}608$) independently agrees.
2. **Modular Sturm cross-check (secondary):** Viewing species-pair theta differences $f(\tau)$ via fourth powers $F(\tau) = f(\tau)^4$ of weight $K = 6$ gives valence thresholds $d^2 \le 49{,}152$ on $\Gamma(1024)$ and $d^2 \le 768$ on $\Gamma_0(1024) \cap \Gamma_1(16)$; this modular reading is noted solely as a cross-check, as its common-multiplier premise across shifted theta series has not yet been independently reviewed in the referee lane.

## 4. Six Referee Comparison-Mutant Scars & Active Day-4 Boundaries

- **Six `verify_white.py` comparison-mutant scars (`tests/test_verify_white.py`):** Source-level audit of `24` sampled comparison mutants in `referee/verify_white.py` resolved `4` killed by existing certificates, `8` parity/`abs(0)` equivalent mutants, `6` benign slack/tie boundaries, and `6` real guard gaps (`L1912` `_isqrt_ceil_frac` square branch, `L2262` unlabelled `4`-loop `z`-shift midpoint guard, `L2494` `_extract_balls_grid` square `y`-shift boundary, `L2564` cubic `SO(3)` prefix tie-break, `L2674` continuous `SO(3)` outer-shell loop bound, and `L2698` continuous `SO(3)` `48`-prefix tie-break). Unit tests `test_49` through `test_54` take `tests/test_verify_white.py` from `44` to `50` test methods (`48` to `54` total unit tests across `unittest discover -s tests` alongside the `4` tests in `tests/test_carry_eclipse.py`) and deterministically kill all six mutants (each mutant failing its own dedicated scar).
- **Holdout & pre-registration boundaries:** All five Day-1 pre-registered anchors (`SEALED_6DAY_RAMP.json`, `certs/HIDDEN_BONUS_VAULT.json`, `car01`, `car03`, `car05`) remain frozen bit-for-bit. Mirror holdout moduli $q \ge 151$ remain untouched, and Carry Eclipse Beacon `v5` remains unsealed with no production witness keys pinned prior to operator key exchange.
