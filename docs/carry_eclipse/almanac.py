"""Eclipse almanac: shallow (n <= N0) exact data -> sealed deep predictions.

  python3 -I -B almanac.py seal OUT.json      # touches only levels <= N0
"""
import cmath
import hashlib
import json
import math
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eclipse_lab as E  # noqa: E402

N0 = 120
N_MAX = 1600
BLOCKS = {
    "main": list(range(2989, 3024, 2)),
    "control_low": list(range(301, 336, 2)),
    "control_high": list(range(30001, 30036, 2)),
}
HARMONIC_Q = 3001
HARMONIC_K = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25]
TIE_REL = 1e-12


def shallow(q, c):
    """Exact referee-arithmetic W_t enclosures for t=2..N0 and the complex level-N0 profile."""
    from fractions import Fraction
    rows = {}
    one = E.ONE

    def hook(t, r_burn, px, py, pr, qt):
        if t < 2:
            return
        r = 0
        w_lo = w_hi = 0
        while c * (1 << r) < qt:
            ml, mh = E.VW._disk_abs_interval((px[r_burn + r], py[r_burn + r], pr[r_burn + r]))
            w_lo = max(w_lo, ml)
            w_hi = max(w_hi, mh)
            r += 1
        rows[t] = (Fraction(w_lo, one), Fraction(w_hi, one))

    _, r_burn, px, py, pr = E.LAB(q, N0, c, 200, hook=hook)
    vals = [complex(x / one, y / one) for x, y in zip(px, py)]
    rad = max(r / one for r in pr[r_burn:])
    return rows, -r_burn, vals, rad


def moments(s_lo, vals):
    base = -s_lo
    u = [(s, vals[base + s]) for s in range(0, len(vals) - base)]
    lam = sum(v for _, v in u)
    mu = sum(s * v for s, v in u) / lam
    k2 = sum((s - mu) ** 2 * v for s, v in u) / lam
    k3 = sum((s - mu) ** 3 * v for s, v in u) / lam
    m4 = sum((s - mu) ** 4 * v for s, v in u) / lam
    k4 = m4 - 3 * k2 * k2
    return lam, mu, k2, k3, k4


def edgeworth_logW(mom, q, c, N):
    lam, mu, k2, k3, k4 = mom
    m = N - N0
    K1, K2, K3, K4 = mu + 2 * m, k2 + 2 * m, k3 + 6 * m, k4 + 26 * m
    sq = cmath.sqrt(K2)
    best = -1e300
    for r in range(int(K1.real) - 6, int(K1.real) + 7):
        z = (r - K1) / sq
        he3, he4, he6 = z ** 3 - 3 * z, z ** 4 - 6 * z ** 2 + 3, z ** 6 - 15 * z ** 4 + 45 * z ** 2 - 15
        corr = 1 + K3 / (6 * K2 ** 1.5) * he3 + K4 / (24 * K2 ** 2) * he4 + K3 ** 2 / (72 * K2 ** 3) * he6
        val = lam / cmath.sqrt(2 * math.pi * K2) * cmath.exp(-(r - K1) ** 2 / (2 * K2)) * corr
        best = max(best, math.log(abs(val)))
    return best


def resummed_logW(mom, N):
    """log|Lam| - 1/2 log(2N+v) + ((Im mu)^2 - delta^2) / (2(2N+v)), up to seed-independent terms."""
    lam, mu, k2, k3, k4 = mom
    v = k2.real - 2 * N0
    loc = mu.real - 2 * N0 - 1.5
    delta = abs(loc - round(loc))
    S = 2 * N + v
    return math.log(abs(lam)) - 0.5 * math.log(S) + (mu.imag ** 2 - delta ** 2) / (2 * S)


def first_order_law(mom_a, mom_b):
    """N* = (Gamma_b - Gamma_a) / (4 log|Lam_a/Lam_b|), Gamma = (Im mu)^2 - v - delta^2."""
    def gamma(mom):
        lam, mu, k2, k3, k4 = mom
        v = k2.real - 2 * N0
        loc = mu.real - 2 * N0 - 1.5
        delta = abs(loc - round(loc))
        return mu.imag ** 2 - v - delta ** 2, v, loc
    ga, va, la = gamma(mom_a)
    gb, vb, lb = gamma(mom_b)
    dlog = math.log(abs(mom_a[0]) / abs(mom_b[0]))
    n_star = (gb - ga) / (4 * dlog) if dlog != 0 else None
    return {"dlogLam": dlog, "Gamma_a": ga, "Gamma_b": gb, "n_star_first_order": n_star}


def sign_pattern(shallow_a, shallow_b, pred_a, pred_b):
    signs = {}
    for t in range(2, N0 + 1):
        (la, ha), (lb, hb) = shallow_a[t], shallow_b[t]
        signs[t] = 1 if la > hb else (-1 if ha < lb else 0)
    for t in range(N0 + 1, N_MAX + 1):
        a, b = pred_a[t][0], pred_b[t][0]
        signs[t] = 0 if abs(a - b) <= TIE_REL * max(a, b) else (1 if a > b else -1)
    up = [t for t in range(3, N_MAX + 1) if signs[t - 1] == -1 and signs[t] == 1]
    down = [t for t in range(3, N_MAX + 1) if signs[t - 1] == 1 and signs[t] == -1]
    ties = [t for t in range(2, N_MAX + 1) if signs[t] == 0]
    return signs, up, down, ties


def crossings_from_logs(la, lb, lo, hi):
    """Upward sign changes of la-lb on integers in [lo, hi] (log grid + integer bisection)."""
    grid = sorted({lo, hi} | {int(lo * (hi / lo) ** (i / 4000)) for i in range(4001)})
    out = []
    for a, b in zip(grid, grid[1:]):
        fa, fb = la(a) - lb(a), la(b) - lb(b)
        if fa < 0 < fb:
            while b - a > 1:
                mid = (a + b) // 2
                if la(mid) - lb(mid) < 0:
                    a = mid
                else:
                    b = mid
            out.append(b)
    return out


def analyse_pair(q, c_a, c_b, cache):
    for c in (c_a, c_b):
        if c not in cache:
            rows, s_lo, vals, rad = shallow(q, c)
            pred, neg, _ = E.propagate(q, c, N0, N_MAX, s_lo, vals)
            cache[c] = (rows, pred, moments(s_lo, vals), neg, rad)
    ra, pa, ma, na, rada = cache[c_a]
    rb, pb, mb, nb, radb = cache[c_b]
    signs, up, down, ties = sign_pattern(ra, rb, pa, pb)
    edge = crossings_from_logs(lambda t: resummed_logW(ma, t), lambda t: resummed_logW(mb, t), N0 + 1, 10 ** 6)[:3]
    law = first_order_law(ma, mb)
    rec = {
        "q": q, "c_law": c_b, "c_rival": c_a,
        "pred_up_crossings": up, "pred_down_crossings": down, "pred_ties": ties,
        "final_sign_at_1600": signs[N_MAX],
        "resummed_law_up_crossings": edge,
        "first_order_law": law,
        "Lambda_rival": [ma[0].real, ma[0].imag], "Lambda_law": [mb[0].real, mb[0].imag],
        "dropped_negative_mass": max(na, nb), "max_radius_level_N0": max(rada, radb),
    }
    def val(rows, pred, t):
        if t <= N0:
            lo, hi = rows[t]
            return float((lo + hi) / 2)
        return pred[t][0]
    rec["initial_sign_n2"] = signs[2]
    for t in up[:3] + down[:3]:
        rec.setdefault("pred_values", {})[str(t)] = {
            "law_prev": val(rb, pb, t - 1), "rival_prev": val(ra, pa, t - 1),
            "law_curr": val(rb, pb, t), "rival_curr": val(ra, pa, t),
            "source": "exact_shallow" if t <= N0 else "transfer_prediction"}
    return rec


def seal(out_path):
    t0 = time.time()
    almanac = {"protocol": {
        "N0": N0, "N_MAX": N_MAX, "tie_rel": TIE_REL,
        "statement": "Only referee-operator levels t <= N0 were evaluated for every q below; deeper values are predictions.",
        "non_blind": ["q=3001 seeds 2999, 2995, 8997 were already traced to 1600 before sealing"],
        "code_sha256": {p: hashlib.sha256((HERE / p).read_bytes()).hexdigest() for p in ("eclipse_lab.py", "almanac.py")},
        "referee_sha256": hashlib.sha256((Path.cwd() / "referee/verify_white.py").read_bytes()).hexdigest(),
    }, "blocks": {}, "harmonics": {}}
    for name, qs in BLOCKS.items():
        recs = []
        for q in qs:
            if gcd(3, q) != 1:
                recs.append({"q": q, "hole": "3 | q, so 3(q-2) is not a unit"})
                continue
            recs.append(analyse_pair(q, 3 * (q - 2), q - 2, {}))
            print(name, q, recs[-1]["pred_up_crossings"], recs[-1]["resummed_law_up_crossings"],
                  round(recs[-1]["first_order_law"]["n_star_first_order"] or -1, 1), f"{time.time() - t0:.0f}s", flush=True)
        almanac["blocks"][name] = recs
    q = HARMONIC_Q
    cache = {}
    ks = [k for k in HARMONIC_K if gcd(k, q) == 1]
    for k in ks:
        analyse_pair(q, k * (q - 2), q - 2, cache)
    pred = {k: cache[k * (q - 2)][1] for k in ks}
    shallow_rows = {k: cache[k * (q - 2)][0] for k in ks}

    def wval(k, t):
        if t <= N0:
            lo, hi = shallow_rows[k][t]
            return float((lo + hi) / 2)
        return pred[k][t][0]
    leader = {t: max(ks, key=lambda k: wval(k, t)) for t in range(2, N_MAX + 1)}
    changes = [[t, leader[t - 1], leader[t]] for t in range(3, N_MAX + 1) if leader[t] != leader[t - 1]]
    lam = {str(k): abs(cache[k * (q - 2)][2][0]) for k in ks}
    pair = {}
    for i, ka in enumerate(ks):
        for kb in ks[:i]:
            pa, pb = pred[ka], pred[kb]
            ups = [t for t in range(N0 + 2, N_MAX + 1) if pa[t - 1][0] < pb[t - 1][0] and pa[t][0] > pb[t][0]]
            downs = [t for t in range(N0 + 2, N_MAX + 1) if pa[t - 1][0] > pb[t - 1][0] and pa[t][0] < pb[t][0]]
            law = first_order_law(cache[ka * (q - 2)][2], cache[kb * (q - 2)][2])
            pair[f"{ka}>{kb}"] = {"up": ups, "down": downs, "first_order_n_star": law["n_star_first_order"], "dlogLam": law["dlogLam"]}
    almanac["harmonics"] = {"q": q, "k": ks, "abs_Lambda": lam, "leader_changes": changes,
                            "leader_at_1600": leader[N_MAX], "pairwise": pair}
    print("harmonic leader changes", changes, "Lambda", lam, flush=True)
    data = json.dumps(almanac, indent=1, sort_keys=True) + "\n"
    Path(out_path).write_text(data)
    print("SEALED", out_path, hashlib.sha256(data.encode()).hexdigest(), f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    if sys.argv[1] == "seal":
        seal(sys.argv[2])
