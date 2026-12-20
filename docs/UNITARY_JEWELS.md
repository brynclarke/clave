# Day 6 Unitary Jewels: which rhythms need a fourth voice?

`santa-jolly-feller` and `pirate-catches-smuggler` | C-G table, 2026-12-19

Tap the two bars in [rhythm_lift.py](../examples/rhythm_lift.py). Number the
beats from zero. The `b` accents of `abbabaaabaaa` fall on `{1,2,4,8}`;
those of `aaabbaababaa` fall on `{3,4,7,9}`. Up to turns and mirrors these
are **`0137` (Forte 4-Z29)** and **`0146` (4-Z15)**. Each plays every
interval class once. But `013` occurs in the first and not the second.
This is a minimal-cardinality homometric pair on the twelve-note circle.

The [verifier](../examples/unitary_jewels.py) reads the actual words,
$T=3001$ and $\omega=934$ and checks $\omega^2+\omega+1=0\bmod T$.
The timetable uses the order of the switches. Sharing these specimens does
not equate homometry with affine monodromy.

## Chromatic evidence spine

On $\mathbb Z/N\mathbb Z$, a **shape** is an orbit under the $2N$ turns
and mirrors $x\mapsto s\pm x$ of $D_N$. The dihedral $k$-deck counts the
unordered $k$-note subsets of each shape. Write $v_d$ for the number of
unordered pairs at shorter distance $d$. **Twins** are distinct shapes with
the same signature (size and interval vector). The table credits the seats
that brought each example. Unit IDs refer to the [ledger](unitary_jewels/unitary_jewels_ledger.json).

| Note | Evidence | What the default check replays | Seats |
| :--- | :--- | :--- | :--- |
| C | `U01` Foil | Only 6 has order two mod 12. The lifts $+6,-6$ differ by 12. For `P = {0,2,4,5,7}`, `P` and `P+6` are disjoint and leave `{3,9}`. | host, E, C |
| C# | `U03` Gifts | All deals for $1\le n\le7$. At seven, the derangement share is $1854/5040=103/280$. | D, G, F |
| D | `U09` Mirrors | For a uniform mirror $p\mapsto c-p$, the fixed-note count $X$ on an $m$-note chord satisfies $\mathbb E(1+t)^X=1+mt/12+v_6t^2/12$. All 4,096 chords. | G, D |
| D# | `U02` Spin | Gaussian-integer matrices lifting the four maps $z,-z,1/z,-1/z$ satisfy $A^2=B^2=C^2=ABC=-I$ and $AB=-BA$. | G, D, C |
| E | `U01` Octave | For $T_6(p)=p+6$ and $M_c(p)=2c-p$, subtraction gives $T_6(M_c(p))-M_c(T_6(p))=12$. Checked on $-24\le p\le24$, $-12\le c\le12$. | D, C, E |
| F | `U03`, `U09` Orbits | First three fixed-point factorial moments: $(1,6,55)$ for $D_{12}$, $(1,5,34)$ for the 48 affine maps. Singleton insertion identity through $n=12$. | G, C, D |
| F# | `U04` Tuning | $729/512$ and $1024/729$ multiply to 2. Their ratio is the Pythagorean comma $3^{12}/2^{19}=531441/524288$. | G, E |
| G | `U04` Units | The units $1,5,7,11$ form a Klein four-group. Multiplication by 7 fixes even notes and adds 6 to odd ones. Power difference checked on all 224 shapes. | G, C, F |
| G# | `U05` Census | 4,096 chords, 224 shapes, 201 signatures, 23 twin pairs. Of 50 hexachord shapes, 20 are self-complementary and 30 form 15 complementary homometric pairs. | C, D, F, G |
| A | `U06` Flips | All 12,288 directed single-note moves to an empty antipode. Eleven twin pairs join by one flip and six more by two simultaneous flips. Complementation and flips together cover all 23. | C, G, D |
| A# | `U10`, `U11`, `U12` Third voice | Exact Parseval probes, two separating rulers among 220 sums, and complementary scores on all 924 hexachords. | G, D, C |
| B | `U07`, `U08` Fourth voice | One checked pair each at $N=18,20,21,24$ ties on the dihedral 3-deck and splits on the 4-deck. | G, D |

### Arguments behind the finite checks

* **Lifts.** On the spiral $q=2^{1/12}e^{i\pi/6}$, the two lifts give
  $q^6=-\sqrt{2}$ and $q^{-6}=-1/\sqrt{2}$. A rational half-octave would
  square to 2, impossible by parity of the exponent of 2. On the unit
  circle, $z=1/z$ at $\pm1$ and $z=-1/z$ at $\pm i$. The determinant-one
  unitary matrices $A=\operatorname{diag}(i,-i)$, $B=\left(\begin{smallmatrix}0&i\\i&0\end{smallmatrix}\right)$
  and $C=AB$ act projectively by $-z,1/z,-1/z$. Their relations give
  $Q_8$ above the Klein group. The octave lift retains an integer, the
  spin lift a sign. Separately, $\mathbb R$ and $SU(2)\cong S^3$ are
  simply connected: neither has a nontrivial connected cover, though both
  cover other spaces. The matrix check does not prove this topological fact.
* **Fixed points.** For a finite group acting on a finite set, $(X)_k$
  counts ordered distinct fixed $k$-tuples. Burnside's lemma gives one
  unit of expectation per orbit. For $S_n$ this gives
  $\mathbb E(1+t)^X=\sum_{k=0}^n t^k/k!$. For the mirror formula, each
  note fixes the choice $c=2p$; only antipodes share that choice and no
  three notes do.
* **Singletons.** In Chinese-restaurant growth of a uniform permutation,
  insert the new element as its own cycle or after any existing element,
  each with probability $1/(n+1)$. Given the whole history with $F_n=f$
  singleton cycles, the change is $+1$ in one slot, $-1$ in $f$ slots,
  zero otherwise. Thus $(n+1)\mathbb E[F_{n+1}-1\mid\text{history}]=n(f-1)$:
  it is $n(F_n-1)$ that is a martingale.
* **Flips.** Moving $p$ to a vacant $p+6$ exchanges incident distances
  $1,5$ and $2,4$, fixing 3. So the interval vector survives exactly when
  $n_1=n_5$ and $n_2=n_4$ for the counts incident to $p$. Reduction mod 6
  with multiplicity is unchanged. The 17 pairs it permits up to turns and
  mirrors are precisely the ones joined above. A simultaneous double
  flip need not preserve the vector at an intermediate step.

## What a third voice measures

Use the unnormalized transform $F_A(k)=\sum_{x\in A}e^{2\pi ikx/N}$.
Its power spectrum is the transform of the ordered pair correlation,
which is determined by the size and interval vector. At $N=12$,
subtracting the cosine sums at 1 and 5 leaves
$|F_A(1)|^2-|F_A(5)|^2=2\sqrt{3}(v_1-v_5)$.
The verifier works in $\mathbb Z[x]/(x^4-x^2+1)$, with $x=e^{i\pi/6}$.

Let $B_A(k,l)=F_A(k)F_A(l)\overline{F_A(k+l)}$. For a dihedral orbit
$S$ of $j$-subsets let $n_S$ be its number of distinct placements and
$a_S,b_S$ their counts inside $A,B$. Write
$\Delta c_j=\sum_S(a_S-b_S)^2/n_S$. For **any** two chords:

$$
\frac{\sum_{k,l=0}^{N-1}(\operatorname{Re}B_A(k,l)-\operatorname{Re}B_B(k,l))^2}{6N^3}
=\Delta c_3+\Delta c_2+\frac{(|A|-|B|)^2}{6N}.
$$

Indeed, for uniform $g\in D_N$, put $Y=|A\cap gB|$. Uniform placement gives
$\mathbb E\binom{Y}{j}=\sum_S a_S b_S/n_S$. As a function of the shift,
the overlap has transform $F_A\overline{F_B}$ or $F_AF_B$ according to
orientation. Cubing its inverse transform and averaging over shifts keeps
only triples of frequencies summing to zero. Averaging the two orientations
then gives $\mathbb EY^3=N^{-3}\sum_{k,l}\operatorname{Re}B_A\operatorname{Re}B_B$.
Apply this to $AA+BB-2AB$, use $Y^3=6\binom Y3+6\binom Y2+Y$, and divide by 6.

The default check compares both sides on all 23 twins, where
$\Delta c_1=\Delta c_2=0$ and only $\Delta c_3$ remains (`0146` vs `0137`:
$1728/10368=1/6$). For `0146` vs `0125` it gets $5/24+1/4+0=11/24$.
For `012` vs `01` all terms matter: $1/12+1/6+1/72=19/72$.

Among the $\binom{12}{3}=220$ **unweighted sums of three distinct
dihedral trichord counts**, exactly `012+026+037` and `014+026+027`
separate all 23 twin pairs. Multiplication by 5 exchanges these rulers.
Even reading two counts separately separates at most 22 pairs.
For either score and any hexachord $H$ the exhaustive check gives
$\operatorname{score}(H)+\operatorname{score}(H^c)=v_2(H)+2v_4(H)+2v_6(H)$.

## Where the fourth voice matters

A **handed** deck quotients subsets by translations only. To separate
dihedral shapes, the handed deck of $A$ must differ from those of **both**
$B$ and $-B$: the entire second chord can be reflected. A **registered**
count fixes offsets and counts origins realizing them. The ledger gives
the pitches. Each row below is one checked pair, not an exhaustive count.

| Circle | Handed 3-deck splits | Differing 4-shapes | One shape | Counts in A, B |
| ---: | :---: | ---: | :--- | :--- |
| 18 | yes | 12 | `0,1,3,9` | 3, 4 |
| 20 | yes | 46 | `0,1,2,4` | 1, 2 |
| 21 | yes | 14 | `0,1,3,9` | 3, 4 |
| 24 | no | 92 | `0,1,2,3` | 4, 3 |

At $N=2m$, selecting one note from every antipodal pair gives an indicator
$f=(1+g)/2$ with $g(x+m)=-g(x)$. Shifting the origin by $m$ cancels
every odd product of $g$ in a correlation sum. Also $F_f(k)=0$ at every
nonzero even frequency. Expanding three factors of $f$ leaves just the
constant and pair correlations. At 24, the two such chords agree on
registered, handed and dihedral 2- and 3-decks. Their **differences**
vanish, not the counts.

**Reported offline, not checked by default CI.** The opt-in scan groups
shapes of size at least three by signature and tests each unordered pair.
Through $3\le N\le24$, dihedral 3-deck ties occur only at 18, 20, 21 and
24: respectively 4, 6, 2 and 68 pairs. Handed decks split 4, 6, 2 and 62.
The six survivors at 24 are antipodal selections. No tied pair also agrees
on the dihedral 4-deck. At 24 there are 352,698 shapes in total; removing
the empty shape, singleton and 12 dyads leaves 352,684 (`chords_ge_3`).

The ledger records finite evidence, not a new frozen referee certificate
kind or a replacement for the sealed Car 6 commitment. Replay binds the
reported counts without recomputing the offline census. Explicit witnesses
establish existence, not completeness. No novelty, priority, universal
fourth-order reconstruction, Syracuse or crystal-classification claim follows.

## Reproduce from the repository root

    python3 -I -B examples/unitary_jewels.py --self-check
    python3 -I -B examples/unitary_jewels.py --mint docs/unitary_jewels/unitary_jewels_ledger.json
    python3 -I -B examples/unitary_jewels.py --verify docs/unitary_jewels/unitary_jewels_ledger.json
    python3 -I -B -m unittest discover -s tests -p test_unitary_jewels.py

Optional offline scan only:

    python3 -I -B examples/unitary_jewels.py --full-census-max-n 24
