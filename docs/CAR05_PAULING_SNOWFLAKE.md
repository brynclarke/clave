# Car 5 (`2026-12-18`) — Pauling's Hexagonal Snowflake, Five-Framework Ice-Rule Loop Expansions, and the `T = 2` Zugzwang Parlor Board

**Sealed Day-1 Specification (`SEALED_6DAY_RAMP.json`, Car 5):**
- **Handles:** `clef-unfolds-quartet` · `shutter-spares-bowler`
- **Omen:** *Pauling's Hexagonal Snowflake*
- **Deliverable:** Exact zero-float ice-rule loop expansions across **`Ih`, `Ic`, `sI`, `sII`, and `sH`**, cross-checked against the two pre-registered real blind crystal pairs in `certs/car05_blind_crystal_seed.cert.json` (`sha256 = e280923bfd84f29960706ad83f531f73e4c66a74136041083cf0ff9feac0a269`, out to `7.28 Å`), paired with the `64`-square `T = 2` Zugzwang & King-Triangulation parlor sidecar.

## 1. Exact Finite-Graph Pauling–Nagle Theorem (`0` Floats)

Let $G = (V, E)$ be any finite $4$-regular graph (or multigraph) with $|V| = N$ oxygen sites and $|E| = 2N$ hydrogen bonds. Expanding each local `2-in, 2-out` constraint on $\sigma_e \in \{\pm 1\}$ as its exact symmetric polynomial on $\{\pm 1\}^4$,

$$\mathbf{1}_{\{\sum_{e \ni v} \sigma_e = 0\}} = \frac{3}{8}\left(1 - \frac{1}{3}\sum_{e < e' \ni v} \sigma_e \sigma_{e'} + \prod_{e \ni v} \sigma_e\right),$$

selects at every vertex $v$ an even subset of incident bonds ($0$, $2$, or $4$) with weights $1$, $-\frac{1}{3}$, and $+1$. Across any Eulerian subgraph $H \subseteq E$ ($\deg_H(v) \in \{0, 2, 4\}$), the degree sum $2|E(H)| = 2 v_2(H) + 4 v_4(H)$ enforces

$$|E(H)| - v_2(H) = 2\,v_4(H) \equiv 0 \pmod 2.$$

Because edge-reversal parity and vertex-sign parity differ by $2 v_4(H)$, **every minus sign cancels globally** on every $4$-regular graph—bipartite or non-bipartite—giving the strictly positive rational identity

$$W(G) = \#\{\text{2-in, 2-out orientations}\} = \left(\frac{3}{2}\right)^N \sum_{H \subseteq E \text{ Eulerian}} \left(\frac{1}{3}\right)^{v_2(H)}.$$

`examples/pauling_ice_clathrate_loops.py` (`0` AST floats, `0` `ast.Div`, strict 7-bit ASCII) verifies this identity directly against exhaustive orientation enumeration on three finite $4$-regular testbeds:
- **`Ih` $1\times 1\times 1$ quotient multigraph ($N = 4, E = 8$):** $W = 18 = \left(\frac{3}{2}\right)^4 \cdot \frac{32}{9}$ across `32` Eulerian subgraphs.
- **Octahedron $K_{2,2,2}$ ($N = 6, E = 12$):** $W = 38 = \left(\frac{3}{2}\right)^6 \cdot \frac{2432}{729}$ across `128` Eulerian subgraphs.
- **Complete bipartite $K_{4,4}$ ($N = 8, E = 16$):** $W = 90 = \left(\frac{3}{2}\right)^8 \cdot \frac{2560}{729}$ across `512` Eulerian subgraphs.

## 2. Five Canonical Distance-Thresholded Water Frameworks (`Ih, Ic, sI, sII, sH`)

All five periodic hydrogen-bond networks are generated from exact rational Wyckoff seeds and Gram matrices with a strictly positive **global squared-distance cutoff gap** ($\max_{\text{bond}} d^2 < \min_{\text{non-bond}} d^2$), certifying canonical $4$-regularity without heuristic $k$-nearest-neighbor pruning:

| Framework | Space Group | Primitive $V$ / $E$ | Clathrate Cage Decomposition & $\chi(\mathbb{T}^3) = V - E + F - C$ | Cycles per Site $(c_4, c_5, c_6, c_7, c_8)$ | First-Order $W_1$ ($L \le 8$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`sH`** (`DOH` / Bosoite) | $P6/mmm$ (No. 191) | `34` / `68` | $3\,[5^{12}] + 2\,[4^3 5^6 6^3] + 1\,[5^{12}6^8] = 6$ cages (`F = 40`, $\chi = 0$) | $\left(\frac{3}{34}, \frac{15}{17}, \frac{7}{34}, \frac{6}{17}, \frac{63}{17}\right)$ | **`6232 / 4131`** (`1.508594`) |
| **`sII`** (`MTN`) | $Fd\overline{3}m$ (No. 227, conv `136`) | `34` / `68` | $4\,[5^{12}] + 2\,[5^{12}6^4] = 6$ cages (`F = 40`, $\chi = 0$) | $\left(0, \frac{18}{17}, \frac{2}{17}, 0, \frac{78}{17}\right)$ | **`37373 / 24786`** (`1.507827`) |
| **`sI`** (`MEP`) | $Pm\overline{3}n$ (No. 223) | `46` / `92` | $2\,[5^{12}] + 6\,[5^{12}6^2] = 8$ cages (`F = 54`, $\chi = 0$) | $\left(0, \frac{24}{23}, \frac{3}{23}, 0, \frac{102}{23}\right)$ | **`25280 / 16767`** (`1.507724`) |
| **`Ih`** (Hexagonal Ice) | $P6_3/mmc$ (No. 194) | `4` / `8` | Open chair + boat bilayer channels (aligned to `car05` seed) | $(0, 0, 2, 0, 3)$ | **`1097 / 729`** (`1.504801`) |
| **`Ic`** (Cubic Ice) | $Fd\overline{3}m$ (No. 227, conv `8`) | `2` / `4` | Open all-chair diamond channels | $(0, 0, 2, 0, 3)$ | **`1097 / 729`** (`1.504801`) |

Short square ($3^{-4} = \frac{1}{81}$) and pentagonal ($3^{-5} = \frac{1}{243}$) faces raise the empty clathrate host frameworks strictly above hexagonal and cubic ice ($W_1(\text{sH}) > W_1(\text{sII}) > W_1(\text{sI}) > W_1(\text{Ih}) = W_1(\text{Ic}) > \frac{3}{2}$). Across the train, every clathrate host builds pentagonal dodecahedral $5^{12}$ guest rooms (`20` vertices, $A_5$ symmetry), `sH` and primitive `sII` both carry **`34` vertices per cell** (matching the Levi genus $g = 34$ of the level-$11$ Paley biplane), and `sII` and `Ic` share Car 4's spinel space group $Fd\overline{3}m$.

## 3. Euclidean Shell Blindness (`7.28 Å`) vs. Topological Ice-Rule Blindness Through $u^{14}$

Car 5 juxtaposes **two distinct blindness horizons** on tetrahedral crystals:

1. **Euclidean 3D Radial Shells (`certs/car05_blind_crystal_seed.cert.json`):**
   - **`ice_Ih_2H_vs_Ic_3C_shell2`:** Identical first shell (`4` neighbors at $d^2 = \frac{3}{8}$, `2.76 Å`) and second shell (`12` neighbors at $d^2 = 1$, `4.51 Å`, $R_c / d_{\text{NN}} = \sqrt{8/3} \approx 1.63\times$), plus `∞`-round 1-WL graph indistinguishability inside $d^2 \le 1$; separates immediately at the third Euclidean shell $d^2 = \frac{25}{24}$ (`4.60 Å`), where `Ih` has **`1` eclipsed $c$-axis boat-prism neighbor** and `Ic` has `0`.
   - **`tetra_4H_vs_8H2_7p28A_blind` (White Dozen Slot #01):** Stacking sequences `4H (ABCB)` and `8H₂ (ABACBCAB)` equalize their eclipsed boat-dimer fractions (`1/2 = 1/2`), pushing exact 2-body radial blindness out to **`7.28 Å`** ($d^2 = 2$, $R_c / d_{\text{NN}} = \sqrt{16/3} \approx 2.31\times$) before separating at $d^2 = \frac{11}{4}$ (`8.54 Å`).
2. **Unembedded Hydrogen-Bond Topology (`Ih` vs `Ic` Linked-Cluster Series Through $u^{14}$):**
   Strip the 3D coordinates away and look purely at the hydrogen-bond graph. Simple-cycle densities per oxygen site stay **completely identical through `14` bonds**:

   $$(c_6, c_8, c_{10}, c_{12}, c_{14}) = (2, \; 3, \; 24, \; 94, \; 582) \quad \text{in both } \mathrm{Ih} \text{ and } \mathrm{Ic}.$$

   Decomposing every Eulerian subgraph uniquely into vertex-disjoint connected Eulerian polymers of activity $u^{v_2(\gamma)}$ ($u = \frac{1}{3}$) exposes BOTH the **`u^{12}` pinched-cage split (`114` vs `111`)** AND **`Ic`'s `u^{14}` rebound (`1044` vs `1068`)** in Nagle's series $W^{1/N} = \frac{3}{2}\left(1 + \sum_{n \ge 6} a_n u^n\right)$:

   | Order $u^n$ | Simple Cycles $c_n$ (`Ih` / `Ic`) | Multi-Cycle Polymers (`Ih` / `Ic`) | Mayer Exclusion (`Ih` / `Ic`) | Cumulant $\kappa_n$ (`Ih` / `Ic`) | Nagle $a_n$ (`Ih` / `Ic`) |
   | :--- | :--- | :--- | :--- | :--- | :--- |
   | **$u^6$** | `2` / `2` | `0` / `0` | `0` / `0` | `2` / `2` | **`2` / `2`** *(tie)* |
   | **$u^8$** | `3` / `3` | `0` / `0` | `0` / `0` | `3` / `3` | **`3` / `3`** *(tie)* |
   | **$u^{10}$** | `24` / `24` | `12` / `12` (`6+6` 1-vertex) | `0` / `0` | `36` / `36` | **`36` / `36`** *(tie)* |
   | **$u^{12}$** | `94` / `94` | `48` / `48` (`6+8` 1-v) + **`7` / `4`** (`6+10` 2-v) | `-37` / `-37` (`6x6` pairs) | `112` / `109` | **`114` / `111`** *(`+3` `Ih`)* |
   | **$u^{14}$** | `582` / `582` | **`600` / `624`** (`2`- & `3`-cycle cages) | `-144` / `-144` (`6x8` pairs) | `1038` / `1062` | **`1044` / `1068`** *(`-24` `Ic`)* |

   Notice the double cancellation and oscillation:
   - At $u^{12}$, proper `6`-ring pair overlaps differ geometrically (`Ih` has `3/2` boat-prism `(4, 3)` overlaps per site vs `0` in `Ic`), yet total `(6, 6)` Mayer exclusions tie at `-37 = -37`, and 1-vertex `(6, 8)` figure-eights tie at `48 = 48`—leaving **two-vertex-pinched `(6, 10)` cages (`16` bonds, $v_4 = 2, v_2 = 12$: `7` vs `4`)** as the sole source of $\Delta a_{12} = +3$ ($\Delta W_{\le 12}^{1/N} = \frac{1}{118098}$).
   - At $u^{14}$, simple $14$-cycles (`582 = 582`) and `(6, 8)` Mayer exclusions (`-144 = -144`) *still* tie, while `Ic` gains `+24` more multi-cycle $v_2 = 14$ cages (`624` vs `600`), shifting $\kappa_{14}$ (`1038` vs `1062`) and $a_{14} = \kappa_{14} + \kappa_6 \kappa_8$ (`1044` vs `1068`). Because $\frac{+3}{3^{12}} + \frac{-24}{3^{14}} = \frac{27 - 24}{3^{14}} = \frac{+3}{3^{14}}$, cubic ice's `-24` rebound at $u^{14}$ cancels **exactly $\frac{8}{9}$ (`24/27`)** of hexagonal ice's $u^{12}$ lead, leaving `Ih` ahead by $\Delta W_{\le 14}^{1/N} = \frac{266848}{177147} - \frac{1601087}{1062882} = \frac{1}{2 \cdot 3^{12}} = \frac{1}{1062882}$.

## 4. The Parlor Board Decoration — `T = 2` Zugzwang & King Triangulation (`shutter-spares-bowler`)

On the `64`-square chessboard (`8 × 8`), locked-pawn King endgames realize **`Γx = Tz` at period `T = 2`**: every quiet King move is locally reversible, yet strict turn alternation forces a player who must return the board to the same King placement with the *opponent* to move to traverse a closed loop of **odd length** ($\Gamma x = 2z + 1$).

`examples/zugzwang_triangulation_parlor.py` (`0` AST floats, `0` `ast.Div`, `~15 ms`) certifies the locked-pawn corresponding-squares study of **Emanuel Lasker & Gustavus Charles Reichhelm** (*Chicago Tribune*, 1901; analyzed by Marcel Duchamp & Vitaly Halberstadt, 1932):

- **FEN:** `8/k7/3p4/p2P1p2/P2P1P2/8/8/K7 w - - 0 1` (`White: Ka1, Pa4, Pd4, Pd5, Pf4` vs `Black: Ka7, Pa5, Pd6, Pf5`).
- **Frozen Pawn Skeleton (`8,192` states):** All seven pawns are mutually blocked (`0` pawn pushes or pawn-pawn captures exist), reducing pre-capture FIDE play to one deterministic `64 × 64 × 2` arena.
- **Zero-Search Saddle Proof (`docs/car05_snowflake/lasker_reichhelm_1901_saddle.json`):**
  1. **Winning Rank Witness $W_{\text{win}}$ (`292` states):** Certifies without search that **`1. Kb1!!`** forces a clean pawn capture in at most **`27` plies (`14` moves)** against every legal Black reply, immediately entering the first of **`13` reciprocal-zugzwang corresponding-square pairs**. (Lasker's 1901 human prose stops at ply `17` once `7. Kd3!` breaks the final `(d3 <-> c7)` pair; exact minimax play requires `10` further plies to convert the outflanking into `14. Kxf5` or `Kxa5`.)
  2. **Post-Capture Promotion Corridor Audit:** Certifies that all `38` terminal rank-`1` captures (`20` `Kxa5` from `WK = b5` and `18` `Kxf5` from `WK = g5`) convert cleanly to promotion: Black's remaining `Pd6` attacks only `c5` and `e5`, leaving `b5` open against `...Kb7` traps after `Kxa5` and leaving the entire `f5–f8 / g6 / h6` promotion corridor clear after `Kxf5`.
  3. **Closed Drawing Fortress $D_{\text{fort}}$ (`164` states):** Certifies without search that **`1. Ka2?`**, **`1. Kb2?`**, and `(Ka1, Ka7)` with Black to move are trapped inside an invariant defensive set with zero pawn loss.
  4. **Topological `T = 2` Hinge Excision:** White's King carries the odd `3`-cycle `c3 -> d3 -> c4 -> c3` ($\Gamma x = 3 = 2(1) + 1$), while White's `Pd5` (attacking `c6`) and Black's own `Pd6` (occupying `d6`) excise the `c6` hinge square Black needs to answer `d3 -> c4` (`b6`) and `d3 -> e2` (`c7`) simultaneously.

## 5. Round-Table Verification & Audit Commands

```sh
python3 -I -B examples/pauling_ice_clathrate_loops.py --self-check
python3 -I -B examples/pauling_ice_clathrate_loops.py --deep-u14
python3 -I -B examples/pauling_ice_clathrate_loops.py --verify docs/car05_snowflake/pauling_5framework_loops.json
python3 -I -B examples/zugzwang_triangulation_parlor.py --self-check
python3 -I -B examples/zugzwang_triangulation_parlor.py --verify docs/car05_snowflake/lasker_reichhelm_1901_saddle.json
python3 -I -B -m unittest discover -s tests -p "test_car05_snowflake.py" -v
```
