"""Day 4 eclipse lab: reuse the referee's exact carry-wedge recursion.

Run from the clave root.  The referee file is never modified: its evaluator
source is re-executed with capture hooks.
"""
import inspect
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from referee import verify_white as VW  # noqa: E402

TAU = 2 * math.pi
_SRC = inspect.getsource(VW._certify_wedge_int128_from_scratch)


def _build():
    src = _SRC.replace(
        "def _certify_wedge_int128_from_scratch(q: int, n_max: int, c_seed: int) -> dict:",
        "def _lab(q, n_max, c_seed, extra_burn=0, window=None, hook=None):", 1)
    old_burn = "    r_burn = 2 * n_max + 180\n"
    assert src.count(old_burn) == 1
    src = src.replace(old_burn, "    r_burn = 2 * n_max + 180 + extra_burn\n")
    old_read = "        if t >= n_max - 1:\n"
    assert src.count(old_read) == 1
    src = src.replace(old_read, "        if hook is not None:\n            hook(t, r_burn, px_arr, py_arr, pr_arr, qt)\n" + old_read)
    old_ret = "    return out\n"
    assert src.endswith(old_ret)
    src = src[: -len(old_ret)] + "    return out, r_burn, px_arr, py_arr, pr_arr\n"
    ns = dict(vars(VW))
    exec(compile(src, "eclipse_lab_kernel", "exec"), ns)
    return ns["_lab"]


LAB = _build()
ONE = VW.ONE_128


def shallow_profile(q, c, n0, extra_burn=200):
    """Complex level-n0 spine values u[s] = v_n0(c*2^s), s >= s_lo, plus radius bound."""
    _, r_burn, px, py, pr = LAB(q, n0, c, extra_burn)
    s_lo = -r_burn
    vals = [complex(x / ONE, y / ONE) for x, y in zip(px, py)]
    rad = [r / ONE for r in pr]
    return s_lo, vals, rad


def exact_trace(q, c, n_max, windows=None, half=12):
    """Exact W_t for t=2..n_max with the referee arithmetic; optional complex windows around the peak."""
    from fractions import Fraction
    rows = {}

    def hook(t, r_burn, px, py, pr, qt):
        if t < 2:
            return
        best = (-1, 0, 0)
        r = 0
        w_lo = w_hi = 0
        while c * (1 << r) < qt:
            ml, mh = VW._disk_abs_interval((px[r_burn + r], py[r_burn + r], pr[r_burn + r]))
            if ml > w_lo:
                w_lo = ml
            if mh > w_hi:
                w_hi = mh
                best = (mh, r, ml)
            r += 1
        rec = {"lo": Fraction(w_lo, ONE), "hi": Fraction(w_hi, ONE), "r": best[1]}
        if windows is None or t in windows:
            rp = best[1]
            rec["win"] = [(s, complex(px[r_burn + s] / ONE, py[r_burn + s] / ONE), pr[r_burn + s] / ONE)
                          for s in range(max(0, rp - half), rp + half + 1)]
        rows[t] = rec

    LAB(q, n_max, c, 0, hook=hook)
    return rows


def propagate(q, c, n0, n_max, s_lo, vals, zero_negative=True, record_profiles=()):
    """Phase-free binomial smoother from level n0 to n_max.  Returns W_pred[t] and peak r."""
    s_hi = 2 * n_max + 40 * int(math.sqrt(2 * n_max)) + 400
    base = -s_lo
    u = [0j] * (s_hi + 1)
    for s in range(0, s_hi + 1):
        j = base + s
        if j < len(vals):
            u[s] = vals[j]
    neg_mass = sum(abs(vals[j]) for j in range(0, base))
    out = {}
    profiles = {}
    for t in range(n0 + 1, n_max + 1):
        nxt = [0j] * (s_hi + 1)
        acc = 0j
        for s in range(s_hi):
            acc = (acc + u[s]) * 0.5
            nxt[s + 1] = acc
        u = nxt
        lim = (t * math.log2(q) - math.log2(c))
        best_v, best_r = -1.0, -1
        for s in range(0, min(s_hi + 1, int(lim) + 1)):
            a = abs(u[s])
            if a > best_v:
                best_v, best_r = a, s
        out[t] = (best_v, best_r)
        if t in record_profiles:
            profiles[t] = list(u)
    return out, neg_mass, profiles
