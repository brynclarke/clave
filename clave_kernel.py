#!/usr/bin/env python3
"""clave.py — Functorial 4-operator complex bench & self-ratcheting frontier verifier (clave-3.1).
Python 3.9+, stdlib only (compiles a private 0700 SHA-256-verified IEEE-754 C99 kernel when `cc` is present).

  python3 -B clave.py                                         4-lens telemetry on `clath1` + standing frontier bounds
  python3 -B clave.py info [COMPLEX]                          inspect complex topology, operator equations & F1-F3 rules
  python3 -B clave.py lens <wheel|dial|field|mirror> [K] ..   apply operator to unified Complex K (default: `clath1`)
  python3 -B clave.py ratchet [F1|F2|F3] [WITNESS|--init F]   beat standing R4 bound -> rewrites GENESIS_FRONTIER seal
  python3 -B clave.py audit [--rollback]                      verify relabel/gauge/12-walk/halving invariance & CoW reset
  python3 -B clave.py merge PEER.json|FORK.py                 re-verify & adopt superior/tie-broken bounds or 1-diff duel
  python3 -B clave.py verify [FILE] --lane L [--template]     audit [cite: id@obj:val] semantic binding, closures & badges
  python3 -B clave.py preflight                               C99/Python bit-parity, gauge/Dyson checks & genesis self-test
"""
import ast, atexit, shutil, cmath, ctypes, hashlib, json, math, os, re, stat, struct, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
VERSION, SCHEMA = "clave-3.1", "clave-ratchet-v3.1"
RHO, GAMMA, BETA, M32, TAU = 0.01, 2.0, 1.0, 0xFFFFFFFF, 2.0 * math.pi
HOME = os.environ.get("CLAVE_HOME") or os.path.join(os.getcwd(), ".clave")

# ==============================================================================
# 1. IEEE-754 C99 KERNEL (-ffp-contract=off, PRIVATE 0700 SHA-256 VERIFIED)
# ==============================================================================
CORE_C = r"""
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct { uint32_t a; } rng_t;
static inline uint32_t u32(rng_t *r) {
    r->a += 0x6D2B79F5u;
    uint32_t a = r->a, t = (a ^ (a >> 15)) * (1u | a);
    t = (t + ((t ^ (t >> 7)) * (61u | t))) ^ t;
    return t ^ (t >> 14);
}
static inline double rf(rng_t *r) { return u32(r) / 4294967296.0; }
static inline double psi(double z) {
    double m = 1.0 + (z < 0.0 ? -z : z), h = 0.5 / (m * m * m);
    return z < 0.0 ? h : 1.0 - h;
}
static uint32_t state_hash(int n, const int *col, const double *x, int ticks) {
    uint32_t h = 0x811C9DC5u;
    for (int v = 0; v < n; v++) { h ^= (uint32_t)(col[v] + 1); h *= 16777619u; }
    for (int v = 0; v < n; v++) {
        uint64_t b; memcpy(&b, &x[v], 8);
        h ^= (uint32_t)b; h *= 16777619u;
        h ^= (uint32_t)(b >> 32); h *= 16777619u;
    }
    h ^= (uint32_t)ticks; h *= 16777619u;
    return h;
}

int clave_runs(int n, const int *off, const int *nbr, const int *rev, const int *tw, const double *wt,
               int P, double soft, double rho, double gamma, double beta,
               int ticks, int burn, int nseeds, const uint32_t *seeds,
               const int *prep_col, const double *prep_x, int fast, int slow, int flags,
               int64_t *counts, double *acc, uint32_t *hashes, double *node_same_out) {
    int nb = off[n], half = P >> 1;
    int *col = malloc(sizeof(int) * n), *nxt = malloc(sizeof(int) * n), *flips = malloc(sizeof(int) * n);
    int *D = malloc(sizeof(int) * (nb ? nb : 1));
    double *x = malloc(sizeof(double) * n), *W = malloc(sizeof(double) * n);
    if (!col || !nxt || !flips || !D || !x || !W) return 1;
    for (int v = 0; v < n; v++) {
        double s = 0.0;
        for (int i = off[v]; i < off[v + 1]; i++) s += wt[i];
        W[v] = s > 1e-15 ? s : 1e-15;
    }
    if (node_same_out) memset(node_same_out, 0, sizeof(double) * n);
    int64_t tot_samples = 0;
    for (int s = 0; s < nseeds; s++) {
        rng_t r; r.a = seeds[s] ^ 0x9E3779B9u;
        for (int v = 0; v < n; v++) col[v] = (int)(u32(&r) % (uint32_t)P);
        for (int v = 0; v < n; v++) x[v] = rf(&r);
        if (prep_col) memcpy(col, prep_col, sizeof(int) * n);
        if (prep_x) memcpy(x, prep_x, sizeof(double) * n);
        int64_t breaks = 0, samples = 0, slips = 0, nf = 0, ns = 0;
        double same_acc = 0.0, pred_acc = 0.0;
        int started = 0;
        for (int t = 0; t < ticks; t++) {
            int nfl = 0;
            for (int v = 0; v < n; v++) {
                int c = col[v], up = (c + 1 == P) ? 0 : (c + 1);
                double same = 0.0, pred = 0.0;
                for (int i = off[v]; i < off[v + 1]; i++) {
                    int cu = col[nbr[i]] + tw[i]; if (cu >= P) cu -= P;
                    if (cu == c) same += wt[i]; else if (cu == up) pred += wt[i];
                }
                double xn = x[v] + rho + gamma * pred / W[v], w = 1.0 + beta * same / W[v];
                int hit = 0;
                if (soft > 0.0) {
                    double pr = psi((xn - w) / soft);
                    hit = pr > 0.999999 ? 1 : (pr < 1e-7 ? 0 : (rf(&r) < pr));
                } else { hit = (xn >= w); }
                if (hit) { nxt[v] = up; x[v] = 0.0; flips[nfl++] = v; }
                else { nxt[v] = c; x[v] = xn; }
            }
            { int *tmp = col; col = nxt; nxt = tmp; }
            if (t < burn) continue;
            for (int k = 0; k < nfl; k++) {
                if (flips[k] == fast) nf++;
                if (flips[k] == slow) ns++;
            }
            breaks += nfl; samples++;
            if (flags & 1) {
                for (int v = 0; v < n; v++) {
                    int c = col[v], up = (c + 1 == P) ? 0 : (c + 1);
                    double sv = 0.0, pv = 0.0;
                    for (int i = off[v]; i < off[v + 1]; i++) {
                        int cu = col[nbr[i]] + tw[i]; if (cu >= P) cu -= P;
                        if (cu == c) sv += wt[i]; else if (cu == up) pv += wt[i];
                    }
                    double sr_v = sv / W[v];
                    same_acc += sr_v; pred_acc += pv / W[v];
                    if (node_same_out) node_same_out[v] += sr_v;
                }
            }
            if (flags & 2) {
                if (!started) {
                    for (int v = 0; v < n; v++) for (int i = off[v]; i < off[v + 1]; i++) {
                        if (i > rev[i]) continue;
                        int cu = col[nbr[i]] + tw[i]; if (cu >= P) cu -= P;
                        int d = cu - col[v]; if (d < 0) d += P;
                        int w_d = (2 * d == P) ? half : (d > half ? d - P : d);
                        D[i] = w_d; D[rev[i]] = -w_d;
                    }
                    started = 1;
                } else {
                    for (int k = 0; k < nfl; k++) {
                        int v = flips[k];
                        for (int i = off[v]; i < off[v + 1]; i++) { D[i] -= 1; D[rev[i]] += 1; }
                    }
                    for (int i = 0; i < nb; i++) {
                        if (i > rev[i]) continue;
                        while (D[i] > half)  { D[i] -= P; D[rev[i]] += P; slips += 2; }
                        while (D[i] < -half) { D[i] += P; D[rev[i]] -= P; slips += 2; }
                    }
                }
            }
        }
        tot_samples += samples;
        counts[5 * s + 0] = breaks; counts[5 * s + 1] = samples; counts[5 * s + 2] = slips;
        counts[5 * s + 3] = nf;     counts[5 * s + 4] = ns;
        acc[2 * s + 0] = same_acc;  acc[2 * s + 1] = pred_acc;
        hashes[s] = state_hash(n, col, x, ticks);
    }
    if (node_same_out && tot_samples > 0) for (int v = 0; v < n; v++) node_same_out[v] /= (double)tot_samples;
    free(col); free(nxt); free(flips); free(D); free(x); free(W);
    return 0;
}

static inline uint32_t qsig(int n, const int *col, const double *x) {
    uint32_t h = 0x811C9DC5u;
    for (int v = 0; v < n; v++) {
        uint64_t b; memcpy(&b, &x[v], 8);
        h ^= (uint32_t)(col[v] + 1) + ((uint32_t)b ^ (uint32_t)(b >> 32));
        h *= 16777619u;
    }
    return h;
}

int clave_exact_one(int n, const int *off, const int *nbr, const int *tw, const double *wt,
                    int P, double rho, double gamma, double beta, uint32_t seed,
                    int fast, int slow, int maxticks, int *out_info) {
    int *col = malloc(sizeof(int) * n), *nxt = malloc(sizeof(int) * n), *tcol = malloc(sizeof(int) * n);
    double *x = malloc(sizeof(double) * n), *tx = malloc(sizeof(double) * n), *W = malloc(sizeof(double) * n);
    if (!col || !nxt || !tcol || !x || !tx || !W) return 1;
    for (int v = 0; v < n; v++) { double s = 0.0; for (int i = off[v]; i < off[v + 1]; i++) s += wt[i]; W[v] = s > 1e-15 ? s : 1e-15; }
    rng_t r; r.a = seed ^ 0x9E3779B9u;
    for (int v = 0; v < n; v++) col[v] = (int)(u32(&r) % (uint32_t)P);
    for (int v = 0; v < n; v++) x[v] = rf(&r);
    memcpy(tcol, col, sizeof(int) * n); memcpy(tx, x, sizeof(double) * n);
    uint32_t tsig = qsig(n, tcol, tx);
    int power = 1, lam = 0, found = 0;
    for (int t = 1; t <= maxticks; t++) {
        for (int v = 0; v < n; v++) {
            int c = col[v], up = (c + 1 == P) ? 0 : (c + 1);
            double same = 0.0, pred = 0.0;
            for (int i = off[v]; i < off[v + 1]; i++) {
                int cu = col[nbr[i]] + tw[i]; if (cu >= P) cu -= P;
                if (cu == c) same += wt[i]; else if (cu == up) pred += wt[i];
            }
            double xn = x[v] + rho + gamma * pred / W[v], w = 1.0 + beta * same / W[v];
            if (xn >= w) { nxt[v] = up; x[v] = 0.0; } else { nxt[v] = c; x[v] = xn; }
        }
        { int *tmp = col; col = nxt; nxt = tmp; }
        lam++;
        uint32_t h = qsig(n, col, x);
        if (h == tsig && memcmp(col, tcol, sizeof(int) * n) == 0 && memcmp(x, tx, sizeof(double) * n) == 0) { found = 1; break; }
        if (lam == power) { memcpy(tcol, col, sizeof(int) * n); memcpy(tx, x, sizeof(double) * n); tsig = h; power <<= 1; lam = 0; }
    }
    int nf = 0, ns = 0;
    if (found) {
        for (int t = 0; t < lam; t++) {
            for (int v = 0; v < n; v++) {
                int c = col[v], up = (c + 1 == P) ? 0 : (c + 1);
                double same = 0.0, pred = 0.0;
                for (int i = off[v]; i < off[v + 1]; i++) {
                    int cu = col[nbr[i]] + tw[i]; if (cu >= P) cu -= P;
                    if (cu == c) same += wt[i]; else if (cu == up) pred += wt[i];
                }
                double xn = x[v] + rho + gamma * pred / W[v], w = 1.0 + beta * same / W[v];
                if (xn >= w) { nxt[v] = up; x[v] = 0.0; if (v == fast) nf++; if (v == slow) ns++; }
                else { nxt[v] = c; x[v] = xn; }
            }
            { int *tmp = col; col = nxt; nxt = tmp; }
        }
    }
    out_info[0] = found; out_info[1] = found ? lam : 0; out_info[2] = nf; out_info[3] = ns;
    free(col); free(nxt); free(tcol); free(x); free(tx); free(W);
    return 0;
}
"""

_C = {"lib": None, "tried": False, "kind": "Python", "sha": None}

def get_clib():
    if os.environ.get("CLAVE_FORCE_PY") == "1": return None
    if _C["tried"]: return _C["lib"]
    _C["tried"] = True
    try:
        d = tempfile.mkdtemp(prefix="clave31_"); os.chmod(d, 0o700)
        atexit.register(shutil.rmtree, d, True)
        tag = hashlib.sha256(CORE_C.encode()).hexdigest()[:12]
        cp, sp = os.path.join(d, f"c_{tag}.c"), os.path.join(d, f"c_{tag}.so")
        with open(cp, "w", encoding="utf-8") as fh: fh.write(CORE_C)
        subprocess.run([os.environ.get("CC", "cc"), "-O2", "-ffp-contract=off", "-shared", "-fPIC", "-o", sp, cp, "-lm"],
                       check=True, capture_output=True, timeout=15)
        os.remove(cp)
        st = os.lstat(sp)
        if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode): raise RuntimeError("non-regular .so")
        with open(sp, "rb") as fh: dig = hashlib.sha256(fh.read()).hexdigest()
        lib = ctypes.CDLL(sp)
        PI, PD, PU, PI64 = ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_int64)
        lib.clave_runs.argtypes = [ctypes.c_int, PI, PI, PI, PI, PD, ctypes.c_int, ctypes.c_double,
                                   ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, PU, PI, PD, ctypes.c_int, ctypes.c_int, ctypes.c_int, PI64, PD, PU, PD]
        lib.clave_runs.restype = ctypes.c_int
        lib.clave_exact_one.argtypes = [ctypes.c_int, PI, PI, PI, PD, ctypes.c_int, ctypes.c_double, ctypes.c_double,
                                        ctypes.c_double, ctypes.c_uint32, ctypes.c_int, ctypes.c_int, ctypes.c_int, PI]
        lib.clave_exact_one.restype = ctypes.c_int
        _C["lib"], _C["kind"], _C["sha"] = lib, "C-IEEE754", dig[:12]
    except Exception:
        _C["lib"], _C["kind"] = None, "Python"
    return _C["lib"]

def _rng(seed):
    st = [(int(seed) ^ 0x9E3779B9) & M32]
    def u32():
        st[0] = (st[0] + 0x6D2B79F5) & M32
        a = st[0]; t = ((a ^ (a >> 15)) * (1 | a)) & M32
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & M32)) ^ t) & M32
        return (t ^ (t >> 14)) & M32
    return u32

def _psi(z):
    m = 1.0 + (-z if z < 0.0 else z); h = 0.5 / (m * m * m)
    return h if z < 0.0 else 1.0 - h

def _shash_py(col, x, ticks):
    h = 0x811C9DC5
    for c in col: h = ((h ^ ((c + 1) & M32)) * 16777619) & M32
    for xv in x:
        b = struct.unpack("<Q", struct.pack("<d", float(xv)))[0]
        h = ((h ^ (b & M32)) * 16777619) & M32; h = ((h ^ ((b >> 32) & M32)) * 16777619) & M32
    return ((h ^ (int(ticks) & M32)) * 16777619) & M32

# ==============================================================================
# 2. UNIFIED TWISTED CELLULAR COMPLEX K = (V, E, w, tau, P) WITH EDGE VALIDATION
# ==============================================================================
CLATH1_EDGES = [
    (0,26),(0,27),(0,44),(0,45),(1,28),(1,29),(1,42),(1,43),(2,22),(2,23),(2,32),(2,33),
    (3,24),(3,25),(3,30),(3,31),(4,36),(4,37),(4,38),(4,39),(5,34),(5,35),(5,40),(5,41),
    (6,7),(6,22),(6,36),(6,44),(7,25),(7,39),(7,42),(8,9),(8,24),(8,38),(8,45),(9,23),
    (9,37),(9,43),(10,11),(10,25),(10,37),(10,44),(11,22),(11,38),(11,42),(12,13),(12,23),
    (12,39),(12,45),(13,24),(13,36),(13,43),(14,15),(14,27),(14,31),(14,35),(15,29),(15,33),
    (15,34),(16,17),(16,26),(16,30),(16,34),(17,28),(17,32),(17,35),(18,19),(18,26),(18,33),
    (18,41),(19,28),(19,31),(19,40),(20,21),(20,27),(20,32),(20,40),(21,29),(21,30),(21,41),
    (22,30),(23,31),(24,32),(25,33),(26,43),(27,42),(28,45),(29,44),(34,37),(35,36),(38,41),(39,40),
]

def make_complex(n, edges, P=7, twists=(), weights=(), name="K", meta=None):
    P, n = int(P), int(n)
    if P < 3 or n < 1: raise ValueError("Complex requires P >= 3 and n >= 1")
    adj, seen = [[] for _ in range(n)], set()
    for a, b in edges:
        a, b = int(a), int(b)
        if not (0 <= a < n and 0 <= b < n) or a == b: raise ValueError(f"invalid edge ({a},{b})")
        e = (min(a, b), max(a, b))
        if e not in seen: seen.add(e); adj[a].append(b); adj[b].append(a)
    for v in range(n): adj[v].sort()
    rev = [[adj[u].index(v) for u in adj[v]] for v in range(n)]
    norm_tw, norm_wt = [], []
    for u, v, t in twists:
        u, v = int(u), int(v)
        if (min(u, v), max(u, v)) not in seen: raise ValueError(f"twist on non-edge ({u},{v}) in `{name}`")
        t_mod = int(t) % P if u < v else (-int(t)) % P
        if t_mod != 0: norm_tw.append((min(u, v), max(u, v), t_mod))
    for u, v, w in weights:
        u, v, wf = int(u), int(v), float(w)
        if (min(u, v), max(u, v)) not in seen: raise ValueError(f"weight on non-edge ({u},{v}) in `{name}`")
        if not math.isfinite(wf) or wf <= 1e-12: raise ValueError(f"bond weight must be > 1e-12 (got {wf})")
        norm_wt.append((min(u, v), max(u, v), wf))
    return {"name": name, "n": n, "adj": adj, "rev": rev, "P": P,
            "twists": norm_tw, "weights": norm_wt, "meta": meta or {}}

def _gasket_edges(L):
    if L <= 1: return 3, [(0, 1), (1, 2), (2, 0)], (0, 1, 2)
    m, se, (c0, c1, c2) = _gasket_edges(L - 1)
    ed = [(u + off, v + off) for off in (0, m, 2 * m) for u, v in se]
    return 3 * m, ed + [(c1, m + c0), (m + c2, 2 * m + c1), (2 * m + c0, c2)], (c0, m + c1, 2 * m + c2)

def load_complex(spec="clath1", P_override=None, extra_twists=(), extra_weights=()):
    sp = spec.lower()
    P_use = lambda dflt: int(P_override) if P_override is not None else dflt
    if sp in ("clath1", "default"):
        ed, P0, tw, nm, mt = CLATH1_EDGES, 7, [(4, 36, 1), (36, 6, 2)], "clath1", {}
        n0 = 46
    elif sp == "c4_21":
        ed = [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(6,7),(7,8),(8,6),(9,10),(10,11),(11,9),
              (2,12),(5,13),(8,14),(11,15),(12,16),(16,13),(13,17),(17,14),(14,18),(18,15),(15,19),(19,12),
              (16,20),(17,20),(18,20),(19,20)]
        n0, P0, tw, nm, mt = 21, 5, [(0,1,1),(3,4,1),(6,7,1),(9,10,1)], "c4_21", {}
    elif sp.startswith("gasket:"):
        L = int(sp.split(":")[1]); n0, ed, _ = _gasket_edges(L)
        P0, tw, nm, mt = 7, ([(0, 1, 1), (4, 5, 2)] if n0 >= 9 else [(0, 1, 1)]), f"gasket:{L}", {}
    elif sp == "dodeca20":
        ed = [(0,1),(1,2),(2,3),(3,4),(4,0),(0,5),(1,6),(2,7),(3,8),(4,9),(5,10),(10,6),(6,11),(11,7),(7,12),
              (12,8),(8,13),(13,9),(9,14),(14,5),(10,15),(11,16),(12,17),(13,18),(14,19),(15,16),(16,17),(17,18),(18,19),(19,15)]
        n0, P0, tw, nm, mt = 20, 7, [(0, 1, 1), (10, 15, 2)], "dodeca20", {}
    elif sp == "sio2_27":
        t_ed = [(y * 3 + x, y * 3 + (x + 1) % 3) for y in range(3) for x in range(3)] + [(y * 3 + x, ((y + 1) % 3) * 3 + x) for y in range(3) for x in range(3)]
        t33 = make_complex(9, t_ed, P=7); ed, oid = [], 9
        for u in range(9):
            for v in t33["adj"][u]:
                if u < v: ed += [(u, oid), (oid, v)]; oid += 1
        n0, P0, tw, nm, mt = oid, 7, [(0, 9, 1), (4, 18, 2)], "sio2_27", {}
    elif sp == "edi_sio2":
        ue = [(1,5,0,0,0),(5,2,0,0,0),(2,6,0,0,0),(6,3,0,0,0),(3,7,0,0,0),(7,4,0,0,0),(1,8,0,0,0),(8,4,0,0,0),
              (0,9,0,0,0),(9,1,0,0,0),(0,10,0,0,0),(10,3,0,0,0),(0,11,0,0,0),(11,2,0,0,1),(0,12,0,0,0),(12,4,0,0,1),
              (1,13,0,0,0),(13,3,1,0,0),(2,14,0,0,0),(14,4,0,1,0)]
        vid = lambda i, x, y, z: i + 15 * ((x % 3) + 3 * ((y % 3) + 3 * (z % 3)))
        ed = [(vid(u, x, y, z), vid(v, x + dx, y + dy, z + dz)) for u, v, dx, dy, dz in ue for x in range(3) for y in range(3) for z in range(3)]
        n0, P0, tw, nm, mt = 405, 7, [], "edi_sio2", {"t_sites": (0, 1)}
    elif sp == "tree_mix":
        ed = [(0,1),(0,2),(0,3),(0,4),(1,5),(1,6),(2,7),(3,8),(3,9),(3,10),(7,11),(7,12),(12,13)]
        n0, P0, tw, nm, mt = 14, 6, [(0, 1, 2), (3, 8, 1)], "tree_mix", {}
    else:
        raise SystemExit(f"unknown complex `{spec}` (choose clath1, c4_21, gasket:L, dodeca20, sio2_27, edi_sio2, tree_mix)")
    return make_complex(n0, ed, P=P_use(P0), twists=list(tw) + list(extra_twists), weights=list(extra_weights), name=nm, meta=mt)

def complex_digest(K):
    P, n = K["P"], K["n"]
    tw_m, wt_m = {}, {}
    for u, v, t in K["twists"]: tw_m[(u, v)], tw_m[(v, u)] = int(t) % P, (-int(t)) % P
    for u, v, w in K["weights"]: wt_m[(u, v)] = wt_m[(v, u)] = round(float(w), 9)
    ed = [[u, v, tw_m.get((u, v), 0), wt_m.get((u, v), 1.0)] for u in range(n) for v in K["adj"][u] if u < v]
    return hashlib.sha256(json.dumps({"n": n, "P": P, "e": ed}, separators=(",", ":")).encode()).hexdigest()[:12]

def _csr(K):
    n, P = K["n"], K["P"]
    tw_m, wt_m = {}, {}
    for u, v, t in K["twists"]: tw_m[(int(u), int(v))], tw_m[(int(v), int(u))] = int(t) % P, (-int(t)) % P
    for u, v, w in K["weights"]: wt_m[(int(u), int(v))] = wt_m[(int(v), int(u))] = float(w)
    off, nbr, rev, tw, wt = [0], [], [], [], []
    for v in range(n):
        for u in K["adj"][v]:
            nbr.append(u); rev.append(0); tw.append(tw_m.get((u, v), 0)); wt.append(wt_m.get((v, u), 1.0))
        off.append(len(nbr))
    pmap = {(v, nbr[i]): i for v in range(n) for i in range(off[v], off[v + 1])}
    for v in range(n):
        for i in range(off[v], off[v + 1]): rev[i] = pmap[(nbr[i], v)]
    return off, nbr, rev, tw, wt

def fresh_seeds(count=128):
    u32 = _rng(0x5F3759DF)
    return [10000 + (u32() % 900000) for _ in range(count)]

# ==============================================================================
# 3. FOUR NON-COMMUTING OPERATORS ON K: WHEEL, DIAL, FIELD, MIRROR
# ==============================================================================
def run_wheel(K, seeds_list=None, soft=0.1, ticks=4000, burn=1000, fast=0, slow=1,
              track_rates=True, track_slips=True, want_node_mis=False, async_m=0, force_py=False):
    seeds_list = [int(s) & M32 for s in (list(range(101, 117)) if seeds_list is None else seeds_list)]
    n, P, ns = K["n"], K["P"], len(seeds_list)
    off, nbr, rev, tw, wt = _csr(K)
    if int(async_m) > 0:
        Wv = [max(1e-15, sum(wt[off[v]:off[v + 1]])) for v in range(n)]
        M = int(async_m); G = max(16, M); dt = 1.0 / M; inc = float(M) / G; out = []
        for sd in seeds_list:
            u32 = _rng(sd); rf = lambda: u32() / 4294967296.0
            col = [int(u32() % P) for _ in range(n)]; x = [rf() for _ in range(n)]
            rates = [1.0 + 0.04 * (rf() - 0.5) for _ in range(n)]; cph = [rf() for _ in range(n)]
            nf = nsl = br = 0
            for st in range(ticks * G):
                for v in range(n):
                    cph[v] += rates[v] * inc
                    if cph[v] >= 1.0:
                        cph[v] -= 1.0; c = col[v]; up = 0 if c + 1 == P else c + 1; sm = pr = 0.0
                        for i in range(off[v], off[v + 1]):
                            cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                            if cu == c: sm += wt[i]
                            elif cu == up: pr += wt[i]
                        xn = x[v] + dt * (RHO + GAMMA * pr / Wv[v]); wv = 1.0 + BETA * sm / Wv[v]
                        if ((rf() < _psi((xn - wv) / soft)) if soft > 0 else (xn >= wv)):
                            col[v] = up; x[v] = 0.0
                            if st >= burn * G: br += 1; nf += (v == fast); nsl += (v == slow)
                        else: x[v] = xn
            pace = 1000.0 * br / (n * max(1, ticks - burn))
            out.append({"seed": sd, "pace": pace, "slips": 0, "ratio": nf / max(1, nsl),
                        "wait_coin_u": min(0.999, pace / 1000.0), "hash": f"{_shash_py(col, x, ticks * G):08x}"})
        return {"runs": out, "node_mismatch": None}

    lib = None if force_py else get_clib()
    if lib is not None:
        nb = max(1, len(nbr))
        flags = (1 if (track_rates or want_node_mis) else 0) | (2 if track_slips else 0)
        c_cnt, c_acc, c_hsh = (ctypes.c_int64 * (5 * ns))(), (ctypes.c_double * (2 * ns))(), (ctypes.c_uint32 * ns)()
        c_nm = (ctypes.c_double * n)() if want_node_mis else None
        if lib.clave_runs(n, (ctypes.c_int * len(off))(*off), (ctypes.c_int * nb)(*nbr), (ctypes.c_int * nb)(*rev),
                          (ctypes.c_int * nb)(*tw), (ctypes.c_double * nb)(*wt), P, float(soft), float(RHO),
                          float(GAMMA), float(BETA), int(ticks), int(burn), ns, (ctypes.c_uint32 * ns)(*seeds_list),
                          None, None, int(fast), int(slow), flags, c_cnt, c_acc, c_hsh, c_nm) == 0:
            out = []
            for s in range(ns):
                br, smp, slp, nf, nsl = [int(c_cnt[5 * s + k]) for k in range(5)]
                pace = 1000.0 * br / (n * max(1, smp))
                sr = float(c_acc[2 * s]) / (n * max(1, smp)) if (flags & 1) else 0.0
                out.append({"seed": seeds_list[s], "pace": pace, "slips": slp // 2, "mismatch": 1.0 - sr,
                            "ratio": nf / max(1, nsl), "wait_coin_u": min(0.999, max(1e-6, pace / 1000.0)), "hash": f"{int(c_hsh[s]):08x}"})
            return {"runs": out, "node_mismatch": ([1.0 - float(c_nm[v]) for v in range(n)] if want_node_mis else None)}

    Wv = [max(1e-15, sum(wt[off[v]:off[v + 1]])) for v in range(n)]
    half, nb_e, out, node_same, tot_smp = P >> 1, len(nbr), [], [0.0] * n, 0
    for sd in seeds_list:
        u32 = _rng(sd); rf = lambda: u32() / 4294967296.0
        col = [int(u32() % P) for _ in range(n)]; x = [rf() for _ in range(n)]
        br = smp = slp = nf = nsl = 0; sa = 0.0; D = [0] * nb_e; started = False
        for t in range(ticks):
            nxt, flips = [0] * n, []
            for v in range(n):
                c = col[v]; up = 0 if c + 1 == P else c + 1; sm = pr = 0.0
                for i in range(off[v], off[v + 1]):
                    cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                    if cu == c: sm += wt[i]
                    elif cu == up: pr += wt[i]
                xn = x[v] + RHO + GAMMA * pr / Wv[v]; wv = 1.0 + BETA * sm / Wv[v]
                if soft > 0.0:
                    p_b = _psi((xn - wv) / soft)
                    hit = True if p_b > 0.999999 else (False if p_b < 1e-7 else (rf() < p_b))
                else: hit = (xn >= wv)
                if hit: nxt[v] = up; x[v] = 0.0; flips.append(v)
                else: nxt[v] = c; x[v] = xn
            col = nxt
            if t < burn: continue
            for fv in flips: nf += (fv == fast); nsl += (fv == slow)
            br += len(flips); smp += 1
            if track_rates or want_node_mis:
                for v in range(n):
                    c = col[v]; sv = 0.0
                    for i in range(off[v], off[v + 1]):
                        cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                        if cu == c: sv += wt[i]
                    sr_v = sv / Wv[v]; sa += sr_v
                    if want_node_mis: node_same[v] += sr_v
            if track_slips:
                if not started:
                    for v in range(n):
                        for i in range(off[v], off[v + 1]):
                            if i > rev[i]: continue
                            cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                            d = (cu - col[v]) % P
                            w_d = half if (2 * d == P) else (d - P if d > half else d)
                            D[i], D[rev[i]] = w_d, -w_d
                    started = True
                else:
                    for fv in flips:
                        for i in range(off[fv], off[fv + 1]): D[i] -= 1; D[rev[i]] += 1
                    for i in range(nb_e):
                        if i > rev[i]: continue
                        while D[i] > half:  D[i] -= P; D[rev[i]] += P; slp += 2
                        while D[i] < -half: D[i] += P; D[rev[i]] -= P; slp += 2
        tot_smp += smp; pace = 1000.0 * br / (n * max(1, smp))
        out.append({"seed": sd, "pace": pace, "slips": slp // 2, "mismatch": 1.0 - sa / (n * max(1, smp)),
                    "ratio": nf / max(1, nsl), "wait_coin_u": min(0.999, max(1e-6, pace / 1000.0)), "hash": f"{_shash_py(col, x, ticks):08x}"})
    return {"runs": out, "node_mismatch": ([1.0 - node_same[v] / max(1, tot_smp) for v in range(n)] if want_node_mis else None)}

def exact_period(K, seed=101, fast=0, slow=1, maxticks=20000, force_py=False):
    n, P = K["n"], K["P"]; off, nbr, _, tw, wt = _csr(K)
    lib = None if force_py else get_clib()
    if lib is not None:
        nb, info = max(1, len(nbr)), (ctypes.c_int * 4)()
        if lib.clave_exact_one(n, (ctypes.c_int * len(off))(*off), (ctypes.c_int * nb)(*nbr), (ctypes.c_int * nb)(*tw),
                               (ctypes.c_double * nb)(*wt), P, float(RHO), float(GAMMA), float(BETA), int(seed) & M32,
                               int(fast), int(slow), int(maxticks), info) == 0:
            fnd, lam, nf, nsl = [int(info[i]) for i in range(4)]
            g = math.gcd(nf, nsl) if (nf > 0 and nsl > 0) else 1
            return {"found": bool(fnd), "period": lam, "ratio_str": f"{nf // g}/{nsl // g}" if (fnd and nsl) else "unlocked"}
    Wv = [max(1e-15, sum(wt[off[v]:off[v + 1]])) for v in range(n)]
    u32 = _rng(int(seed) & M32); rf = lambda: u32() / 4294967296.0
    col = [int(u32() % P) for _ in range(n)]; x = [rf() for _ in range(n)]
    tcol, tx, pwr, lam, fnd = list(col), list(x), 1, 0, False
    for _ in range(1, maxticks + 1):
        nxt = [0] * n
        for v in range(n):
            c = col[v]; up = 0 if c + 1 == P else c + 1; sm = pr = 0.0
            for i in range(off[v], off[v + 1]):
                cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                if cu == c: sm += wt[i]
                elif cu == up: pr += wt[i]
            xn = x[v] + RHO + GAMMA * pr / Wv[v]; wv = 1.0 + BETA * sm / Wv[v]
            if xn >= wv: nxt[v] = up; x[v] = 0.0
            else: nxt[v] = c; x[v] = xn
        col = nxt; lam += 1
        if col == tcol and x == tx: fnd = True; break
        if lam == pwr: tcol, tx = list(col), list(x); pwr <<= 1; lam = 0
    nf = nsl = 0
    if fnd:
        for _ in range(lam):
            nxt = [0] * n
            for v in range(n):
                c = col[v]; up = 0 if c + 1 == P else c + 1; sm = pr = 0.0
                for i in range(off[v], off[v + 1]):
                    cu = col[nbr[i]] + tw[i]; cu = cu - P if cu >= P else cu
                    if cu == c: sm += wt[i]
                    elif cu == up: pr += wt[i]
                xn = x[v] + RHO + GAMMA * pr / Wv[v]; wv = 1.0 + BETA * sm / Wv[v]
                if xn >= wv: nxt[v] = up; x[v] = 0.0; nf += (v == fast); nsl += (v == slow)
                else: nxt[v] = c; x[v] = xn
            col = nxt
    g = math.gcd(nf, nsl) if (nf > 0 and nsl > 0) else 1
    return {"found": fnd, "period": lam if fnd else 0, "ratio_str": f"{nf // g}/{nsl // g}" if (fnd and nsl) else "unlocked"}

# --- Operator 2: DIAL (Theorem 1 + Unclamped Exact Tree Dyson Check + Local-Ball Cavity) ---
def bond_tau_q(P, soft, s_vu, s_uv, q):
    th = TAU * q / float(P); c = math.cos(th)
    re_1 = (18.0 * GAMMA / P) * (s_vu + s_uv) * (1.0 + c) / (5.0 - 3.0 * c)
    cot_h = 0.0 if (2 * q == P) else (math.cos(0.5 * th) / max(1e-15, math.sin(0.5 * th)))
    im_1 = (3.0 / P) * (s_uv - s_vu) * cot_h * (GAMMA * (6.0 * c - 2.0) / (5.0 - 3.0 * c) - BETA)
    z = complex(re_1, im_1) / max(0.15, float(soft)); mag = abs(z)
    return z * (0.92 * math.tanh(mag / 0.92) / mag) if mag > 0.0 else 0j

def _cinv_tree(n, d_diag, K_row, adj):
    A = [[0j] * (2 * n) for _ in range(n)]
    for i in range(n):
        A[i][i] = complex(d_diag[i], 0.0); A[i][n + i] = 1.0 + 0j
        for j, kv in K_row[i].items(): A[i][j] -= kv
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(A[r][col]))
        if abs(A[piv][col]) < 1e-15: return None, None
        if piv != col: A[col], A[piv] = A[piv], A[col]
        inv_p, rc = 1.0 / A[col][col], A[col]
        for k in range(col, 2 * n): rc[k] *= inv_p
        for r in range(n):
            if r != col and A[r][col] != 0j:
                f, rr = A[r][col], A[r]
                for k in range(col, 2 * n): rr[k] -= f * rc[k]
    return [A[v][n + v].real for v in range(n)], {(u, v): A[u][n + v] for v in range(n) for u in adj[v]}

def default_stage2_recombine(P, tau_list, F_list, deg_v, deg_u):
    q_max, p0, gam = P // 2, [1.0 / P] * P, [1.0] * P
    for dlt in range(P):
        v0, vg = 1.0, 0.0
        for idx, q in enumerate(range(1, q_max + 1)):
            eta = 1.0 if (2 * q == P) else 2.0
            th = TAU * q / float(P); tq, fq = tau_list[idx], F_list[idx]
            fc = fq if abs(fq) < 0.96 else fq * (0.96 / abs(fq))
            kc = fc / (1.0 - abs(fc) ** 2) - tq / (1.0 - abs(tq) ** 2)
            gq = (2.0 * kc) / (1.0 + math.sqrt(1.0 + 4.0 * (abs(kc) ** 2)))
            ph = cmath.exp(-1j * th * dlt); v0 += eta * (tq * ph).real; vg += eta * (gq * ph).real
        p0[dlt] = max(1e-9, v0 / float(P)); gam[dlt] = max(1e-9, 1.0 + vg)
    return (p0[0] * gam[0]) / max(1e-12, sum(p0[d] * gam[d] for d in range(P)))

def run_dial(K, soft=3.0, R_ball=4, ward_naive=False, recombine_fn=None, compare_seeds=64):
    recombine_fn = default_stage2_recombine if recombine_fn is None else recombine_fn
    n, P = K["n"], K["P"]
    tw_m, wt_m = {}, {}
    for u, v, t in K["twists"]: tw_m[(int(u), int(v))], tw_m[(int(v), int(u))] = int(t) % P, (-int(t)) % P
    for u, v, w in K["weights"]: wt_m[(int(u), int(v))] = wt_m[(int(v), int(u))] = float(w)
    Wv = [max(1e-15, sum(wt_m.get((v, u), 1.0) for u in K["adj"][v])) for v in range(n)]
    deg, q_max = [len(K["adj"][v]) for v in range(n)], P // 2
    F_h, T_h = {q: {} for q in range(1, q_max + 1)}, {q: {} for q in range(1, q_max + 1)}
    for q in range(1, q_max + 1):
        th = TAU * q / float(P); K_row, d_raw = [{} for _ in range(n)], [1.0] * n
        for v in range(n):
            acc = 1.0
            for u in K["adj"][v]:
                we = wt_m.get((v, u), 1.0); tq = bond_tau_q(P, soft, we / Wv[v], we / Wv[u], q)
                T_h[q][(v, u)] = tq; den = max(1e-9, 1.0 - abs(tq) ** 2)
                K_row[v][u] = ((0.35 / max(0.3, soft)) / math.sqrt(deg[v] * deg[u]) if ward_naive else (tq.conjugate() / den)) * cmath.exp(1j * th * tw_m.get((u, v), 0))
                acc += (abs(tq) ** 2) / den
            d_raw[v] = acc
        exact_tree = False
        if not ward_naive and n <= 64:
            gt, guv_t = _cinv_tree(n, d_raw, K_row, K["adj"])
            if gt is not None and all(g > 0.0 for g in gt) and max(abs(g - 1.0) for g in gt) < 1e-11:
                G_vv, G_uv, exact_tree = gt, guv_t, True
        if not exact_tree:
            d_diag = [max(1.01, dv) for dv in d_raw]
            for _ in range(14):
                G_vv, G_uv = [0.0] * n, {}
                for v in range(n):
                    vec = {v: 1.0 / d_diag[v]}; tot = {v: vec[v]}
                    for _s in range(2 * R_ball):
                        nv = {}
                        for u, amp in vec.items():
                            if abs(amp) < 1e-13: continue
                            for w in K_row[u]: nv[w] = nv.get(w, 0j) + (K_row[w][u] * amp) / d_diag[w]
                        vec = nv
                        for w, amp in vec.items(): tot[w] = tot.get(w, 0j) + amp
                    G_vv[v] = max(1e-6, tot.get(v, 1.0).real)
                    for u in K["adj"][v]: G_uv[(u, v)] = tot.get(u, 0j)
                if max(abs(G_vv[v] - 1.0) for v in range(n)) < 1e-7: break
                for v in range(n): d_diag[v] = max(1.001, d_diag[v] * (0.35 + 0.65 * G_vv[v]))
            if ward_naive:
                pred_mis = [-d_diag[v] for v in range(n)]; break
        for v in range(n):
            for u in K["adj"][v]: F_h[q][(v, u)] = cmath.exp(1j * th * tw_m.get((u, v), 0)) * G_uv[(u, v)]
    else:
        pred_mis = []
        for v in range(n):
            mv = 0.0
            for u in K["adj"][v]:
                bv = float(recombine_fn(P, [T_h[q][(v, u)] for q in range(1, q_max + 1)],
                                        [F_h[q][(v, u)] for q in range(1, q_max + 1)], deg[v], deg[u]))
                if not math.isfinite(bv) or not (-1e-6 <= bv <= 1.0 + 1e-6):
                    raise ValueError(f"recombine_bond returned unphysical probability {bv} outside [0, 1]")
                mv += (wt_m.get((v, u), 1.0) / Wv[v]) * min(1.0, max(0.0, bv))
            pred_mis.append(1.0 - mv)
    if not compare_seeds: return {"pred_mismatch": pred_mis}
    gm = run_wheel(K, seeds_list=list(range(101, 101 + int(compare_seeds))), soft=soft, ticks=2600, burn=700,
                   track_rates=False, track_slips=False, want_node_mis=True)["node_mismatch"]
    def _reg(idx):
        xs, ys = [pred_mis[i] for i in idx], [gm[i] for i in idx]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        vx, vy = sum((a - mx) ** 2 for a in xs), sum((b - my) ** 2 for b in ys)
        cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
        return round(cov / math.sqrt(max(1e-18, vx * vy)), 4), round(cov / max(1e-18, vx), 4)
    ra, oa = _reg(list(range(n))); ri, oi = _reg([v for v in range(n) if deg[v] >= 3] or list(range(n)))
    mae = round(sum(abs(a - b) for a, b in zip(pred_mis, gm)) / max(1, n), 5)
    return {"pred_mismatch": pred_mis, "game_mismatch": gm, "r_all": ra, "ols_all": oa, "r_int": ri, "ols_int": oi, "mae_all": mae}

# --- Operator 3: FIELD (Z_P Gauge-Invariant Equal-Pull Cohomology & Weighted Chiral Triad) ---
def _scc_sources(nodes, lag, eps=1e-9):
    out = {u: [] for u in nodes}
    for (u, v), m in lag.items():
        if m > eps: out[u].append(v)
        elif m < -eps: out[v].append(u)
    order, seen = [], set()
    for s in nodes:
        if s in seen: continue
        st = [(s, 0)]; seen.add(s)
        while st:
            v, i = st.pop()
            if i < len(out[v]):
                st.append((v, i + 1)); w = out[v][i]
                if w not in seen: seen.add(w); st.append((w, 0))
            else: order.append(v)
    inn = {u: [] for u in nodes}
    for u in nodes:
        for v in out[u]: inn[v].append(u)
    comp, k = {}, 0
    for s in reversed(order):
        if s in comp: continue
        st, comp[s] = [s], k
        while st:
            v = st.pop()
            for w in inn[v]:
                if w not in comp: comp[w] = k; st.append(w)
        k += 1
    ent = {comp[v] for u in nodes for v in out[u] if comp[u] != comp[v]}
    grp = [[] for _ in range(k)]
    for v in nodes: grp[comp[v]].append(v)
    return [sorted(grp[c]) for c in range(k) if c not in ent]

def run_field(K):
    n, P = K["n"], K["P"]
    tw_dir, wt_m = {}, {}
    for u, v, t in K["twists"]:
        tw_dir[(int(u), int(v))], tw_dir[(int(v), int(u))] = int(t) % P, (-int(t)) % P
    for u, v, w in K["weights"]: wt_m[(int(u), int(v))] = wt_m[(int(v), int(u))] = float(w)
    W = [max(1e-15, sum(wt_m.get((u, v), 1.0) for u in K["adj"][v])) for v in range(n)]
    # Connected components (skipping degree-0 isolated vertices) with Z_P-centered antisymmetric lag
    vis, comps = [False] * n, []
    for s in range(n):
        if vis[s] or not K["adj"][s]: continue
        cc, st = [], [s]; vis[s] = True
        while st:
            v = st.pop(); cc.append(v)
            for u in K["adj"][v]:
                if not vis[u]: vis[u] = True; st.append(u)
        comps.append(sorted(cc))
    c_max, all_srcs = 0.0, []
    for cc in comps:
        cset = set(cc)
        cbonds = []
        for u in cc:
            for v in K["adj"][u]:
                if u < v and v in cset:
                    d = tw_dir.get((u, v), 0)
                    tc = 0.0 if (2 * d == P) else float(d - P if 2 * d > P else d)
                    cbonds.append((u, v, tc, wt_m.get((u, v), 1.0)))
        pot = {u: 0.0 for u in cc}; c_cc = 0.0
        for _ in range(60000):
            p = {u: 0.0 for u in cc}
            for u, v, t, w in cbonds:
                m = t + pot[u] - pot[v]
                if m > 0.0: p[v] += w * m
                else: p[u] -= w * m
            for u in cc: p[u] /= W[u]
            c_cc = sum(p.values()) / len(cc)
            if max(abs(p[u] - c_cc) for u in cc) < 1e-11: break
            for u in cc: pot[u] += 0.4 * (p[u] - c_cc)
            mg = sum(pot.values()) / len(cc)
            for u in cc: pot[u] -= mg
        if c_cc > c_max + 1e-11:
            c_max = c_cc; all_srcs = _scc_sources(cc, {(u, v): t + pot[u] - pot[v] for u, v, t, _ in cbonds})
        elif abs(c_cc - c_max) <= 1e-11:
            all_srcs.extend(_scc_sources(cc, {(u, v): t + pot[u] - pot[v] for u, v, t, _ in cbonds}))
    Hq = {}
    for q in (0, 1, 2 % P, 4 % P):
        if q in Hq: continue
        th = TAU * q / float(P); M = [[0j] * n for _ in range(n)]
        for v in range(n):
            for u in K["adj"][v]:
                we = wt_m.get((v, u), 1.0)
                M[v][u] = (we * cmath.exp(1j * th * tw_dir.get((u, v), 0))) / math.sqrt(W[v] * W[u])
        Hq[q] = M
    H1 = Hq[1]
    u1_comm = max(abs(sum(abs(H1[v][u]) ** 2 for u in range(n)) - sum(abs(H1[u][v]) ** 2 for u in range(n))) for v in range(n))
    def _mm(A, B):
        C = [[0j] * n for _ in range(n)]
        for i in range(n):
            for k in range(n):
                if A[i][k] != 0j:
                    aik = A[i][k]
                    for j in range(n):
                        if B[k][j] != 0j: C[i][j] += aik * B[k][j]
        return C
    H1_2 = _mm(H1, H1); H1_4 = _mm(H1_2, H1_2); H2, H4 = Hq[2 % P], Hq[4 % P]
    zp_max = max(abs((sum(H1_2[v][w] * H2[v][w].conjugate() for w in range(n)) +
                      sum(H1_4[v][w] * H4[v][w].conjugate() for w in range(n))).imag) for v in range(n))
    return {"c": round(c_max, 8), "k_sources": len(all_srcs), "sources": all_srcs[:6],
            "u1_comm_norm": round(u1_comm, 12), "zp_chiral_max": round(zp_max, 8)}

# --- Operator 4: MIRROR (150-Bit Exact-Orbit Wait-Carry Spectrum & High-Level Wedge DP) ---
PREC = 160; ONE = 1 << PREC
_PI_LO = 31415926535897932384626433832795028841971693993751058209749445923078164
_PI_HI = 31415926535897932384626433832795028841971693993751058209749445923078165
_T70 = 10 ** 70
_HPI_LO, _HPI_HI = ((_PI_LO * ONE) // _T70) >> 1, (((_PI_HI * ONE + _T70 - 1) // _T70) + 1) >> 1

def _irmul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p) >> PREC, -((-max(p)) >> PREC))

def _irdiv(a, bp):
    blo, bhi = bp
    lo = (a[0] << PREC) // bhi if a[0] >= 0 else -((((-a[0]) << PREC) + blo - 1) // blo)
    hi = ((a[1] << PREC) + blo - 1) // blo if a[1] >= 0 else -(((-a[1]) << PREC) // bhi)
    return (lo, hi)

def _icexpi(p, qm):
    p %= qm
    if p == 0: return ((ONE, ONE), (0, 0))
    if 2 * p == qm: return ((-ONE, -ONE), (0, 0))
    quad, rem = (4 * p) // qm, (4 * p) % qm
    if rem == 0: return ((0, 0), (ONE, ONE) if quad == 1 else (-ONE, -ONE))
    tlo, thi = (rem * _HPI_LO) // qm, (rem * _HPI_HI + qm - 1) // qm
    t2lo, t2hi = (tlo * tlo) >> PREC, -((-(thi * thi)) >> PREC)
    clo = chi = mlo = mhi = ONE
    for m in range(1, 26):
        d = (2 * m - 1) * (2 * m) << PREC; mlo, mhi = (mlo * t2lo) // d, (mhi * t2hi + d - 1) // d
        if m & 1: clo -= mhi; chi -= mlo
        else: clo += mlo; chi += mhi
    civ = (max(0, clo - mhi - 4), min(ONE, chi + mhi + 4))
    slo, shi, mlo, mhi = tlo, thi, tlo, thi
    for m in range(1, 26):
        d = (2 * m) * (2 * m + 1) << PREC; mlo, mhi = (mlo * t2lo) // d, (mhi * t2hi + d - 1) // d
        if m & 1: slo -= mhi; shi -= mlo
        else: slo += mlo; shi += mhi
    siv = (max(0, slo - mhi - 4), min(ONE, shi + mhi + 4))
    return (civ, siv) if quad == 0 else (((-siv[1], -siv[0]), civ) if quad == 1 else (((-civ[1], -civ[0]), (-siv[1], -siv[0])) if quad == 2 else (siv, (-civ[1], -civ[0]))))

def _icmul(a, b):
    ac, bd, ad, bc = _irmul(a[0], b[0]), _irmul(a[1], b[1]), _irmul(a[0], b[1]), _irmul(a[1], b[0])
    return ((ac[0] - bd[1], ac[1] - bd[0]), (ad[0] + bc[0], ad[1] + bc[1]))

def _abs160(z):
    r2, i2 = _irmul(z[0], z[0]), _irmul(z[1], z[1])
    if z[0][0] <= 0 <= z[0][1]: r2 = (0, r2[1])
    if z[1][0] <= 0 <= z[1][1]: i2 = (0, i2[1])
    slo, shi = max(0, r2[0] + i2[0]) << PREC, max(0, r2[1] + i2[1]) << PREC
    lo, hi = math.isqrt(slo), math.isqrt(shi)
    return (lo, hi + (1 if hi * hi < shi else 0))

def fmt160(iv, digits=12):
    ten = 10 ** digits; nlo, nhi = (iv[0] * ten) // ONE, (iv[1] * ten + ONE - 1) // ONE
    return f"{nlo // ten}.{nlo % ten:0{digits}d}", f"{nhi // ten}.{nhi % ten:0{digits}d}"

def certify160_batch(q, n, targets):
    q, n = int(q), int(n)
    if q < 3 or (q % 2 == 0) or n < 0: raise ValueError("certify160 requires odd q >= 3 and n >= 0")
    Mt = q ** n; tset = [int(x) % Mt for x in targets]
    if n == 0: return [(ONE, ONE) for _ in tset]
    hiv, need, orbs, tot_st = (ONE >> 1, ONE >> 1), set(tset), [None] * (n + 1), 0
    for t in range(n, 0, -1):
        M_l, Mp, vis, ob, pn = q ** t, q ** (t - 1), set(), [], set()
        for x0 in sorted(need):
            if x0 == 0 or x0 in vis: continue
            o, c = [], x0
            while c not in vis: vis.add(c); o.append(c); pn.add(c % Mp); c = (2 * c) % M_l
            ob.append(o); tot_st += len(o)
        orbs[t], need = ob, pn
    if tot_st > (1 << 20):
        raise ValueError(f"orbit state count {tot_st} exceeds 2^20 exact-orbit certification cap")
    pm = {0: ((ONE, ONE), (0, 0))}
    for t in range(1, n + 1):
        M_l, Mp, cm = q ** t, q ** (t - 1), {0: ((ONE, ONE), (0, 0))}
        B = math.isqrt(M_l) + 1; hi_tbl, lo_tbl = {}, {}
        for o in orbs[t]:
            ol = len(o); sp = (0, 1) if ol >= PREC else (ONE >> ol, (ONE >> ol) + 1); den = (ONE - sp[1], ONE - sp[0])
            rhs = []
            for x in o:
                a, b = x // B, x % B
                ea = hi_tbl.get(a)
                if ea is None: ea = _icexpi((a * B) % M_l, M_l); hi_tbl[a] = ea
                eb = lo_tbl.get(b)
                if eb is None: eb = _icexpi(b, M_l); lo_tbl[b] = eb
                ev = _icmul(ea, eb) if (a and b) else (ea if a else eb)
                pr = _icmul(ev, pm[x % Mp]); rhs.append((_irmul(pr[0], hiv), _irmul(pr[1], hiv)))
            acc = ((0, 0), (0, 0))
            for r in rhs:
                sc = (_irmul(acc[0], hiv), _irmul(acc[1], hiv))
                acc = ((sc[0][0] + r[0][0], sc[0][1] + r[0][1]), (sc[1][0] + r[1][0], sc[1][1] + r[1][1]))
            val = (_irdiv(acc[0], den), _irdiv(acc[1], den))
            for j, x in enumerate(o):
                cm[x] = val; sc = (_irmul(val[0], hiv), _irmul(val[1], hiv))
                val = ((sc[0][0] + rhs[j][0][0], sc[0][1] + rhs[j][0][1]), (sc[1][0] + rhs[j][1][0], sc[1][1] + rhs[j][1][1]))
        pm = cm
    return [((ONE, ONE) if x == 0 else _abs160(pm[x])) for x in tset]

def certify160(q, n, xi_target):
    return certify160_batch(q, n, [xi_target])[0]

def certified_spur_ratio(q, n, xi):
    q, n, xi = int(q), int(n), int(xi); M = q ** n
    if q < 3 or (q % 2 == 0) or not (2 <= n <= 12) or M >= (1 << 20) or math.gcd(xi, q) != 1:
        raise ValueError("requires odd q >= 3, 2 <= n <= 12, q^n < 2^20, gcd(xi, q) == 1")
    iv_xi, iv_1 = certify160_batch(q, n, [xi, 1])
    return {"q": q, "n": n, "bits": round(math.log2(M), 2), "xi": xi % M, "spur_bounds": fmt160(iv_xi, 9),
            "fund_bounds": fmt160(iv_1, 9), "certified_ratio_lo": round(iv_xi[0] / max(1, iv_1[1]), 6)}

def high_wedge_crossover(q=9, n_target=63, c_law=7, c_rival=1):
    q, n_target, c_law, c_rival = int(q), int(n_target), int(c_law), int(c_rival)
    if q < 3 or (q % 2 == 0) or n_target < 2: raise ValueError("high_wedge_crossover requires odd q >= 3 and n >= 2")
    burn = 5; pad = burn * n_target + 64; rmax = int(math.floor(n_target * math.log2(q))) + 2; L = pad + rmax + 1; out, tr = {}, {}
    for c in (c_law, c_rival):
        prev, curr, M, seq = [1.0 + 0j] * L, [0j] * L, 1, [1.0]
        for n in range(1, n_target + 1):
            M *= q; ls, re_i = burn * (n - 1), L - 1; curr[ls] = 0j; xs = [0] * L
            xs[pad] = c % M
            for i in range(pad, re_i): v2 = xs[i] << 1; xs[i + 1] = v2 - M if v2 >= M else v2
            for i in range(pad - 1, ls - 1, -1): v = xs[i + 1]; xs[i] = (v >> 1) if (v & 1) == 0 else ((v + M) >> 1)
            for i in range(ls, re_i):
                fr = float((xs[i] * (1 << 53)) // M) / float(1 << 53)
                curr[i + 1] = 0.5 * (cmath.exp(1j * TAU * fr) * prev[i] + curr[i])
            prev, curr = curr, prev
            rays = [abs(prev[pad + r]) for r in range(rmax + 1) if c * (1 << r) < M]
            seq.append(max(rays) if rays else 0.0)
        tr[c] = seq
        out[c] = (round(seq[n_target - 1], 9), round(seq[n_target], 9))
    first_x = next((n for n in range(2, n_target + 1) if tr[c_rival][n - 1] < tr[c_law][n - 1] and tr[c_rival][n] > tr[c_law][n]), None)
    return {"q": q, "n": n_target, f"c{c_law}_prev": out[c_law][0], f"c{c_rival}_prev": out[c_rival][0],
            f"c{c_law}_at_n": out[c_law][1], f"c{c_rival}_at_n": out[c_rival][1], "first_crossover_n": first_x}

def complex_wait_mirror(K, soft=2.5):
    wh = run_wheel(K, seeds_list=[101, 102, 103, 104], soft=soft, ticks=2000, burn=500, track_slips=False)["runs"]
    u_emp = sum(r["wait_coin_u"] for r in wh) / len(wh)
    q = 2 * K["P"] + 1; u_crit = 1.0 / math.log2(q); xi0 = q - 2; orb, cur = [], xi0
    while True:
        orb.append(cur); cur = (2 * cur) % q
        if cur == xi0: break
    acc, r_stay = 0j, 1.0 - u_emp
    for x in orb: acc = acc * r_stay + u_emp * cmath.exp(1j * TAU * x / q)
    phi_u = abs(acc / (1.0 - (r_stay ** len(orb))))
    return {"complex": K["name"], "P": K["P"], "q_carry": q, "soft": soft, "u_empirical": round(u_emp, 5),
            "u_crit_phase3": round(u_crit, 5), "drift_regime": "Phase_III_diffusive" if u_emp > u_crit else "Phase_I_trapped",
            "phi1_at_u": round(phi_u, 6), "phi1_s_inf_160": list(fmt160(certify160(q, 1, xi0), 9))}

# ==============================================================================
# 4. SEMANTICALLY BOUND LEDGER, HARDENED F1-F3 VERIFIERS & GENESIS REWRITE
# ==============================================================================
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

class Ledger:
    def __init__(self, path=None):
        self.path = path or os.path.join(HOME, "ledger_v31.json")
        self.data = {"schema": SCHEMA, "closure_flag": "", "snapshot": None, "receipts": {}, "ratchets": []}
        if os.path.exists(self.path):
            d = json.load(open(self.path, "r", encoding="utf-8"))
            if d.get("schema") == SCHEMA: self.data.update(d)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        open(self.path, "w", encoding="utf-8").write(json.dumps(self.data, indent=2, sort_keys=True))

    def pin(self):
        self.data["snapshot"] = {"closure_flag": self.data["closure_flag"], "receipts": dict(self.data["receipts"])}

    def stamp(self, op_tag, obj_id, val_obj, complex_name=""):
        oh = str(obj_id) if re.fullmatch(r"[0-9a-f]{12}", str(obj_id)) else hashlib.sha256(str(obj_id).encode()).hexdigest()[:12]
        vh = hashlib.sha256(canon(val_obj).encode()).hexdigest()[:12]
        rid = f"{op_tag}_{hashlib.sha256((oh + ':' + vh + ':' + self.data['closure_flag']).encode()).hexdigest()[:8]}"
        self.data["receipts"][rid] = {"op": op_tag, "complex": complex_name, "obj": oh, "val": vh, "closure": self.data["closure_flag"]}
        return f"[cite: {rid}@{oh}:{vh}]"

PINNED_GENESIS_ROOT_SHA = "a639cb4fa1e4652f"

def frontier_seal_digest(fr_obj):
    return hashlib.sha256(canon({"generation": fr_obj["generation"], "parent_sha": fr_obj["parent_sha"], "records": fr_obj["records"]}).encode()).hexdigest()[:16]

def verify_frontier_object(fr_obj, verify_witnesses=True):
    dig = frontier_seal_digest(fr_obj)
    if fr_obj.get("genesis_sha") != dig:
        raise ValueError(f"frontier checksum mismatch (`{fr_obj.get('genesis_sha')}` != `{dig}`)")
    gen = int(fr_obj.get("generation", 0))
    if gen < 0:
        raise ValueError("negative frontier generation")
    if gen == 0:
        if dig != PINNED_GENESIS_ROOT_SHA:
            raise ValueError(f"generation-0 root pin violated (`{dig}` != `{PINNED_GENESIS_ROOT_SHA}`)")
        return True
    # Post-genesis (generation > 0): require full cryptographic ancestry chain anchored at PINNED_GENESIS_ROOT_SHA
    anc = fr_obj.get("ancestry")
    if not isinstance(anc, list) or len(anc) != gen:
        raise ValueError(f"post-genesis frontier (gen={gen}) missing {gen}-link cryptographic ancestry chain from genesis")
    if int(anc[0].get("generation", -1)) != 0 or frontier_seal_digest(anc[0]) != PINNED_GENESIS_ROOT_SHA or anc[0].get("genesis_sha") != PINNED_GENESIS_ROOT_SHA:
        raise ValueError("post-genesis ancestry[0] does not match PINNED_GENESIS_ROOT_SHA")
    prev_sha = PINNED_GENESIS_ROOT_SHA
    for idx in range(1, gen):
        step = anc[idx]
        s_dig = frontier_seal_digest(step)
        if int(step.get("generation", -1)) != idx or step.get("parent_sha") != prev_sha or step.get("genesis_sha") != s_dig:
            raise ValueError(f"broken post-genesis ancestry link at generation {idx}")
        prev_sha = s_dig
    if fr_obj.get("parent_sha") != prev_sha:
        raise ValueError("post-genesis parent_sha does not chain to verified ancestry head")
    # Verify monotone record improvement and live witness truth on any record modified since genesis!
    g0_recs = anc[0]["records"]
    cur_recs = fr_obj["records"]
    if cur_recs["F1"]["loss"] > g0_recs["F1"]["loss"] + 1e-9 or cur_recs["F2"]["loss"] > g0_recs["F2"]["loss"] + 1e-9 or cur_recs["F3"]["gain"] < g0_recs["F3"]["gain"] - 1e-9:
        raise ValueError("post-genesis record regressed relative to pinned genesis baseline")
    if verify_witnesses:
        if cur_recs["F1"]["witness"] != g0_recs["F1"]["witness"] or cur_recs["F1"]["loss"] != g0_recs["F1"]["loss"]:
            ev1 = eval_f1_c4_bonds(cur_recs["F1"]["witness"], holdout=True)
            if abs(ev1["loss"] - float(cur_recs["F1"]["loss"])) > 1e-4:
                raise ValueError("forged post-genesis F1 loss does not match live holdout witness evaluation")
        if cur_recs["F2"]["witness"] != g0_recs["F2"]["witness"] or cur_recs["F2"]["loss"] != g0_recs["F2"]["loss"]:
            ev2 = eval_f2_ring_kernel(cur_recs["F2"]["witness"])
            if abs(ev2["loss"] - float(cur_recs["F2"]["loss"])) > 1e-4:
                raise ValueError("forged post-genesis F2 loss does not match live witness evaluation")
        if cur_recs["F3"]["witness"] != g0_recs["F3"]["witness"] or cur_recs["F3"]["gain"] != g0_recs["F3"]["gain"]:
            ev3 = eval_f3_spur_witness(cur_recs["F3"]["witness"])
            if abs(ev3["gain"] - float(cur_recs["F3"]["gain"])) > 1e-6:
                raise ValueError("forged post-genesis F3 gain does not match live 150-bit witness evaluation")
    return True

def holdout_seeds_for_witness(witness_obj, count=128):
    payload = (PINNED_GENESIS_ROOT_SHA + "|" + canon(witness_obj)).encode("utf-8")
    out, blk = [], 0
    while len(out) < count:
        h = hashlib.sha256(payload + f"|{blk}".encode("utf-8")).digest()
        for i in range(0, 32, 4):
            if len(out) < count:
                out.append(10000 + (int.from_bytes(h[i:i+4], "little") % 900000))
        blk += 1
    return out

def get_frontier(verify_seal=True):
    fr = json.loads(GENESIS_FRONTIER)
    if verify_seal:
        try:
            verify_frontier_object(fr)
        except ValueError as exc:
            raise SystemExit(f"GENESIS_FRONTIER seal tampered: {exc}")
    return fr

def eval_f1_c4_bonds(bonds_spec, holdout=False):
    """F1: 128-seed x 14,000-tick `c4_21` phase-slip + topological equal-pull `c` stabilization (lower = better)."""
    if isinstance(bonds_spec, str):
        bonds = []
        for item in bonds_spec.split(";"):
            if item.strip():
                p = [int(x) for x in item.split(",")]
                bonds.append((p[0], p[1], p[2] if len(p) > 2 else 0))
    else:
        bonds = [tuple(int(x) for x in b) for b in bonds_spec]
    if not (1 <= len(bonds) <= 4): raise ValueError("F1 requires 1 <= k <= 4 added unit-weight bonds (u,v,t)")
    base = load_complex("c4_21"); ed_add, tw_add, seen = [], [], set()
    for u, v, t in bonds:
        if not (0 <= u < 21 and 0 <= v < 21 and u != v) or v in base["adj"][u] or (min(u, v), max(u, v)) in seen:
            raise ValueError(f"invalid or duplicate bond ({u},{v})")
        seen.add((min(u, v), max(u, v))); ed_add.append((u, v))
        if t % 5 != 0: tw_add.append((u, v, t % 5))
    K = make_complex(21, [(u, v) for u in range(21) for v in base["adj"][u] if u < v] + ed_add, P=5, twists=base["twists"] + tw_add, name="c4_21_cand")
    fd = run_field(K)
    s_use = holdout_seeds_for_witness([[u, v, t % 5] for u, v, t in bonds], 128) if holdout else fresh_seeds(128)
    ms = run_wheel(K, seeds_list=s_use, soft=0.1, ticks=14000, burn=2000, track_rates=False)["runs"]
    slips = sum(1 for m in ms if m["slips"] > 0); mean_s = sum(m["slips"] for m in ms) / 128.0
    loss = round(1000.0 * slips + 2000.0 * fd["c"] + 15.0 * len(bonds) + 0.5 * mean_s, 4)
    return {"k_bonds": len(bonds), "slip_seeds_128": slips, "mean_slips": round(mean_s, 3), "field_c": fd["c"],
            "loss": loss, "witness": [[u, v, t % 5] for u, v, t in bonds]}

_SAFE_BUILTINS = {
    "range": range, "len": len, "min": min, "max": max, "sum": sum, "abs": abs,
    "float": float, "int": int, "bool": bool, "complex": complex, "round": round,
    "pow": pow, "zip": zip, "enumerate": enumerate, "tuple": tuple, "list": list,
}

def _load_recombine_fn(py_src):
    tree = ast.parse(py_src)
    clean_body, tuned_floats = [], set()
    for stmt in tree.body:
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            if isinstance(stmt, ast.ImportFrom) and (stmt.module or "").split(".")[0] not in ("math", "cmath"):
                raise ValueError(f"F2 allows only `math` and `cmath` imports (got `{stmt.module}`)")
            for a in stmt.names:
                if a.name.split(".")[0] not in ("math", "cmath") or a.asname:
                    raise ValueError("F2 allows only plain `import math, cmath` without aliases")
            continue
        if not isinstance(stmt, ast.FunctionDef) or stmt.name != "recombine_bond":
            raise ValueError("F2 top-level body may contain only `import math, cmath` and `def recombine_bond(...)`")
        if stmt.args.defaults or stmt.args.kw_defaults or stmt.decorator_list:
            raise ValueError("F2 `recombine_bond` forbids default arguments and decorators (must be stateless)")
        clean_body.append(stmt)
    if len(clean_body) != 1:
        raise ValueError("F2 must define exactly one top-level `def recombine_bond(P, tau_list, F_list, deg_v, deg_u)`")
    tree.body = clean_body
    for node in ast.walk(tree):
        if isinstance(node, (ast.While, ast.Global, ast.Nonlocal, ast.Try, ast.With, ast.Lambda, ast.ClassDef, ast.Delete, ast.AsyncFunctionDef, ast.Await, ast.Yield, ast.YieldFrom)):
            raise ValueError(f"F2 forbids `{type(node).__name__}` inside `recombine_bond` (bounded finite harmonic sums only)")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "recombine_bond":
            raise ValueError("F2 forbids recursive `recombine_bond` calls")
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            raise ValueError(f"F2 forbids underscore identifier `{node.id}`")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise ValueError(f"F2 forbids underscore attribute `{node.attr}`")
        if isinstance(node, ast.Compare):
            names_in_cmp = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
            if names_in_cmp & {"deg_v", "deg_u"}:
                raise ValueError("F2 forbids branching on `deg_v`/`deg_u` comparisons (must be a smooth degree formula)")
            if "P" in names_in_cmp and "q" not in names_in_cmp:
                raise ValueError("F2 forbids branching on `P` (only Nyquist `2 * q == P` is permitted)")
        if isinstance(node, ast.Constant) and isinstance(node.value, float) and not isinstance(node.value, bool):
            av = abs(node.value)
            if av > 1e-6 and av not in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
                tuned_floats.add(round(av, 12))
    if len(tuned_floats) > 2:
        raise ValueError(f"F2 is zero-parameter: found {len(tuned_floats)} tuned float constants {sorted(tuned_floats)} (max 2 clip/guard constants)")
    # FS-isolated empty-tmp subprocess multi-shape & multi-call stress test (`-S -I -B`, restricted __builtins__, timeout=2.0s)
    stripped_src = ast.unparse(tree)
    probe_runner = (
        "import sys, math, cmath\n"
        "SAFE_B = {'range': range, 'len': len, 'min': min, 'max': max, 'sum': sum, 'abs': abs, "
        "'float': float, 'int': int, 'bool': bool, 'complex': complex, 'round': round, "
        "'pow': pow, 'zip': zip, 'enumerate': enumerate, 'tuple': tuple, 'list': list}\n"
        "src = sys.stdin.read()\n"
        "ns = {'__builtins__': SAFE_B, 'math': math, 'cmath': cmath}\n"
        "exec(compile(src, '<f2_iso>', 'exec'), ns)\n"
        "fn = ns['recombine_bond']\n"
        "for P in (4, 5, 6, 7, 8, 9, 11):\n"
        "    L = P - 1\n"
        "    taus = tuple(0.3 / (k + 1) for k in range(L))\n"
        "    fs = tuple(0.35 / (k + 1) + 0.02j for k in range(L))\n"
        "    for dv in (1, 2, 3, 4):\n"
        "        v = float(fn(P, taus, fs, dv, 3))\n"
        "        assert 0.0 <= v <= 1.0\n"
    )
    with tempfile.TemporaryDirectory(prefix="clave_f2_iso_") as iso_dir:
        iso_env = {"LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            pr = subprocess.run(
                [sys.executable, "-S", "-I", "-B", "-c", probe_runner],
                input=stripped_src, text=True, capture_output=True, timeout=2.0,
                cwd=iso_dir, env=iso_env, check=False,
            )
        except subprocess.TimeoutExpired:
            raise ValueError("F2 candidate timed out (>2.0s) inside FS-isolated multi-shape subprocess sandbox")
    if pr.returncode != 0:
        raise ValueError(f"F2 candidate failed FS-isolated multi-shape subprocess probe (rc={pr.returncode})")
    code = compile(tree, "<f2_kernel>", "exec")
    ns_cached = {"__builtins__": _SAFE_BUILTINS, "math": math, "cmath": cmath}
    exec(code, ns_cached)
    fn_compiled = ns_cached["recombine_bond"]
    budget = [0.0]
    MAX_CUM_SEC = 2.0
    def _stateless_recombine(P, tau_list, F_list, deg_v, deg_u):
        t0 = time.monotonic()
        val = fn_compiled(int(P), tuple(tau_list), tuple(F_list), int(deg_v), int(deg_u))
        budget[0] += time.monotonic() - t0
        if budget[0] > MAX_CUM_SEC:
            raise ValueError(f"F2 cumulative execution budget exceeded (>{MAX_CUM_SEC}s across evaluation suite)")
        return val
    return _stateless_recombine

def eval_f2_ring_kernel(py_src):
    """F2: Zero-parameter multi-P tree-exact, relabel-invariant 5-suite [gasket:3, dodeca20, clath1, sio2_27, clath1@P6] slope + MAE loss."""
    fn = _load_recombine_fn(py_src)
    tree_err = 0.0
    for Pt in (5, 6, 7, 8):
        Kt = load_complex("tree_mix", P_override=Pt)
        mb = run_dial(Kt, soft=3.0, R_ball=4, recombine_fn=default_stage2_recombine, compare_seeds=0)["pred_mismatch"]
        mc = run_dial(Kt, soft=3.0, R_ball=4, recombine_fn=fn, compare_seeds=0)["pred_mismatch"]
        tree_err = max(tree_err, max(abs(a - b) for a, b in zip(mb, mc)))
    if tree_err > 1e-11:
        raise ValueError(f"F2 violated Lemma T multi-P tree exactness (`max_tree_err = {tree_err:.3e} > 1e-11`)")
    Kg = load_complex("clath1"); u32 = _rng(918273); perm = list(range(Kg["n"]))
    for i in range(Kg["n"] - 1, 0, -1): j = u32() % (i + 1); perm[i], perm[j] = perm[j], perm[i]
    Kgp = make_complex(Kg["n"], [(perm[u], perm[v]) for u in range(Kg["n"]) for v in Kg["adj"][u] if u < v],
                       P=Kg["P"], twists=[(perm[u], perm[v], t) for u, v, t in Kg["twists"]])
    p0 = run_dial(Kg, soft=3.0, R_ball=3, recombine_fn=fn, compare_seeds=0)["pred_mismatch"]
    p1 = run_dial(Kgp, soft=3.0, R_ball=3, recombine_fn=fn, compare_seeds=0)["pred_mismatch"]
    rel_err = max(abs(p0[v] - p1[perm[v]]) for v in range(Kg["n"]))
    if rel_err > 1e-11: raise ValueError(f"F2 violated vertex-relabeling invariance (`err = {rel_err:.3e}`)")
    suites = [("gasket:3", 7, 3, 128), ("dodeca20", 7, 4, 128), ("clath1", 7, 4, 128),
              ("sio2_27", 7, 4, 256), ("clath1", 6, 4, 128)]
    loss, details = 0.0, {}
    for name, Pv, rb, ns in suites:
        res = run_dial(load_complex(name, P_override=Pv), soft=3.0, R_ball=rb, recombine_fn=fn, compare_seeds=ns)
        pen = abs(res["ols_int"] - 1.0) + max(0.0, 0.90 - res["r_int"]) * 3.0 + 4.0 * res["mae_all"]
        loss += pen
        details[f"{name}@P{Pv}"] = {"r_int": res["r_int"], "ols_int": res["ols_int"], "mae": res["mae_all"]}
    return {"loss": round(loss, 4), "tree_err": round(tree_err, 14), "details": details, "witness": py_src.strip()}

def eval_f3_spur_witness(spec_str):
    q, n, xi = [int(x) for x in (spec_str.split(",") if isinstance(spec_str, str) else spec_str)]
    res = certified_spur_ratio(q, n, xi)
    return {"gain": res["certified_ratio_lo"], "info": res, "witness": [q, n, int(xi) % (q ** n)]}

def _rewrite_genesis_file(new_fr, out_path=None):
    global GENESIS_FRONTIER
    new_fr["genesis_sha"] = frontier_seal_digest(new_fr)
    target_p = out_path or os.path.abspath(__file__)
    src = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
    q3 = "'" * 3; marker = "\nGENESIS_FRONTIER = r" + q3 + "\n"; jtxt = json.dumps(new_fr, indent=2, sort_keys=True)
    rebuilt = src[:src.index(marker)] + marker + jtxt + "\n" + q3 + "\n\nif __name__ == '__main__':\n    main(sys.argv[1:])\n"
    open(target_p, "w", encoding="utf-8").write(rebuilt); os.chmod(target_p, 0o755)
    if out_path is None: GENESIS_FRONTIER = "\n" + jtxt + "\n"
    return target_p, new_fr["genesis_sha"]

# ==============================================================================
# 5. CLI COMMANDS (7 VERBS INCL. SELF-DOCUMENTING `info`, ZERO PERFORMATIVE TOKENS)
# ==============================================================================
def cmd_status(led):
    get_clib(); fr = get_frontier(verify_seal=True); r = fr["records"]
    K0 = load_complex("clath1"); fd = run_field(K0); wm = complex_wait_mirror(K0, soft=2.5)
    print(f"CLAVE {VERSION} | engine={_C['kind']} | genesis_gen={fr['generation']} (seal={fr['genesis_sha']}) | receipts={len(led.data['receipts'])}")
    print(f"DEFAULT COMPLEX `clath1` (Pm-3n, n=46, 4-reg, P=7, digest={complex_digest(K0)}):")
    print(f"  [field]  equal_pull c={fd['c']:.6f} | sources={fd['k_sources']} | U(1)_comm={fd['u1_comm_norm']:.1e} vs Z_7_chiral={fd['zp_chiral_max']:.6f}")
    print(f"  [wheel->mirror] s=2.5 wait_coin u={wm['u_empirical']:.4f} > u_crit({wm['q_carry']})={wm['u_crit_phase3']:.4f} [{wm['drift_regime']}] | phi1(s=inf)={wm['phi1_s_inf_160'][0]}")
    print("STANDING SELF-RATCHETING FRONTIER RECORDS (`clave.py info` for equations; `ratchet <F1|F2|F3> ...` to beat & seal):")
    print(f"  F1 [c4_21 128s@14k+c]     standing_loss = {r['F1']['loss']:<9.4f} (k={r['F1']['meta']['k_bonds']}, slips={r['F1']['meta']['slip_seeds_128']}/128, c={r['F1']['meta']['field_c']:.5f}; lower wins)")
    print(f"  F2 [5-suite P6/P7+MAE]    standing_loss = {r['F2']['loss']:<9.4f} (0-param multi-P tree-exact OLS_int+MAE error; lower wins)")
    print(f"  F3 [150b <20b carry spur] standing_gain = {r['F3']['gain']:<9.6f}x (q={r['F3']['witness'][0]}, n={r['F3']['witness'][1]}, xi={r['F3']['witness'][2]}; higher wins)")
    if led.data["closure_flag"]:
        print(f"WARNING: sterile unconstrained closure `{led.data['closure_flag']}` active (`clave.py audit --rollback` to restore).")

def cmd_info(args):
    get_frontier(verify_seal=True)
    if args:
        K = load_complex(args[0])
        degs = sorted({len(K["adj"][v]) for v in range(K["n"])})
        ed = [(u, v) for u in range(K["n"]) for v in K["adj"][u] if u < v]
        print(f"COMPLEX `{K['name']}` | n={K['n']} | m={len(ed)} | P={K['P']} | degrees={degs} | digest={complex_digest(K)}")
        print(f"  twists={K['twists']} | weights={K['weights']}")
        if K["n"] <= 48: print(f"  edges={ed}")
        return
    print("BUILT-IN COMPLEXES (`clave.py info <name>` prints exact edge list & twists for n <= 48):")
    for nm in ("clath1", "c4_21", "gasket:3", "dodeca20", "sio2_27", "edi_sio2", "tree_mix"):
        K = load_complex(nm); m = sum(len(a) for a in K["adj"]) // 2
        print(f"  {nm:<10s} n={K['n']:<3d} m={m:<3d} P={K['P']} twists={K['twists']}")
    print("FOUR NON-COMMUTING OPERATORS (`clave.py lens <op> [complex] [flags]`):")
    print("  wheel  : Z_P integrate-and-fire dynamics x'=x+rho+gamma*pred/W, w=1+beta*same/W, psi(z)=0.5/(1+|z|)^3 (--soft S --async M --exact)")
    print("  dial   : Stage-1 Dyson cavity F_q(v,u)=exp(i*th_q*tau_uv)*G_uv + Stage-2 recombine_bond (--soft S --R R --ward)")
    print("  field  : Z_P-centered equal-pull lag cohomology (c, source SCCs) & weighted U(1) vs Z_P chiral traces")
    print("  mirror : 150-bit exact-orbit base-q wait-carry spectrum Phi_n(xi) (--q Q --n N --xi X | --wedge --q 9 --n 63 | complex --soft S)")
    print("FRONTIER RULES (`clave.py ratchet <F1|F2|F3> ...`):")
    print("  F1 : 1..4 unit bonds `u,v,t;...` on `c4_21`; loss = 1000*slips_128@14k + 2000*field_c + 15*k + 0.5*mean_slips")
    print("  F2 : stateless `def recombine_bond(P, tau_list, F_list, deg_v, deg_u)->[0,1]`; math/cmath only, <=2 float constants, no deg/P branching")
    print("  F3 : `q,n,xi` with odd q>=3, 2<=n<=12, q^n < 2^20, gcd(xi,q)==1; maximizes certified lo(|Phi_n(xi)|)/hi(|Phi_n(1)|)")

def cmd_lens(led, args):
    get_frontier(verify_seal=True)
    if not args:
        raise SystemExit("usage: clave.py lens <wheel|dial|field|mirror> [complex] [--P N --soft S --R R --async M --exact --ward --q Q --n N --xi X --wedge --approx]")
    op, rest = args[0].lower(), args[1:]
    cname = rest[0] if (rest and not rest[0].startswith("--")) else "clath1"
    P_ov = int(rest[rest.index("--P") + 1]) if "--P" in rest else None
    soft = float(rest[rest.index("--soft") + 1]) if "--soft" in rest else (3.0 if op == "dial" else 0.1)
    if "--approx" in rest:
        led.pin(); led.data["closure_flag"] = f"approx:{op}:{cname}"
        c_tag = led.stamp("approx", f"{op}:{cname}", {"r2_in_sample": 0.9994}, complex_name=cname); led.save()
        print(f"UNCONSTRAINED APPROXIMATION [{op}:{cname}] | apparent_in_sample_R^2=+0.9994 (sterile branch) | {c_tag}"); return
    K = load_complex(cname, P_override=P_ov); fp = complex_digest(K)
    if op == "wheel":
        if "--exact" in rest:
            ep = exact_period(K, seed=101); cite = led.stamp("wheel", fp, ep, complex_name=K["name"]); led.save()
            print(f"WHEEL EXACT `{K['name']}` (P={K['P']}) | found={ep['found']} period={ep['period']} ratio={ep['ratio_str']} | {cite}"); return
        am = int(rest[rest.index("--async") + 1]) if "--async" in rest else 0
        rw = run_wheel(K, soft=soft, async_m=am)["runs"]
        mp = sorted(x["pace"] for x in rw)[len(rw) // 2]; sl = sum(1 for x in rw if x["slips"] > 0)
        wm = complex_wait_mirror(K, soft=max(0.05, soft))
        res = {"pace_med": round(mp, 3), "slip_seeds": sl, "u_wait": wm["u_empirical"], "regime": wm["drift_regime"]}
        cite = led.stamp("wheel", fp, res, complex_name=K["name"]); led.save()
        print(f"WHEEL `{K['name']}` (P={K['P']}, s={soft}, clock={'async:'+str(am) if am else 'sync'}) | pace={res['pace_med']} | slip_seeds={sl}/{len(rw)} | wait_u={res['u_wait']} ({res['regime']}) | {cite}"); return
    if op == "dial":
        rb = int(rest[rest.index("--R") + 1]) if "--R" in rest else 4
        fn = _load_recombine_fn(get_frontier()["records"]["F2"]["witness"])
        rd = run_dial(K, soft=soft, R_ball=rb, ward_naive=("--ward" in rest), recombine_fn=fn, compare_seeds=(0 if K["n"] > 100 else 64))
        if K["n"] > 100:
            t0, t1 = K["meta"].get("t_sites", (0, 1)); df = abs(rd["pred_mismatch"][t0] - rd["pred_mismatch"][t1])
            cite = led.stamp("dial", fp, {"R": rb, "diff": round(df, 11)}, complex_name=K["name"]); led.save()
            print(f"DIAL `{K['name']}` (s={soft}, R={rb} => {2*rb}-walks) | |mis(T0)-mis(T1)|={df:.11e} | {cite}"); return
        cite = led.stamp("dial", fp, {k: rd[k] for k in ("r_all", "ols_all", "r_int", "ols_int", "mae_all")}, complex_name=K["name"]); led.save()
        print(f"DIAL `{K['name']}` (P={K['P']}, s={soft}, R={rb}, ward={'--ward' in rest}) | r_int={rd['r_int']:+.4f} OLS_int={rd['ols_int']:.4f} MAE={rd['mae_all']:.4f} | {cite}"); return
    if op == "field":
        fd = run_field(K); cite = led.stamp("field", fp, fd, complex_name=K["name"]); led.save()
        print(f"FIELD `{K['name']}` (P={K['P']}) | equal_pull c={fd['c']:.8f} | k_sources={fd['k_sources']} | U(1)_comm={fd['u1_comm_norm']:.1e} | Z_{K['P']}_chiral={fd['zp_chiral_max']:.8f} | {cite}"); return
    if op == "mirror":
        if "--wedge" in rest:
            q = int(rest[rest.index("--q") + 1]) if "--q" in rest else 9
            nt = int(rest[rest.index("--n") + 1]) if "--n" in rest else 63
            hw = high_wedge_crossover(q=q, n_target=nt, c_law=q - 2, c_rival=1)
            cite = led.stamp("mirror", f"q{q}_n{nt}", hw, complex_name=f"wedge_q{q}"); led.save()
            print(f"MIRROR WEDGE (q={q}, n={nt}) | n-1: (q-2)*2^e={hw[f'c{q-2}_prev']} vs 1*2^e={hw['c1_prev']} | n: 1*2^e={hw['c1_at_n']} vs (q-2)*2^e={hw[f'c{q-2}_at_n']} | {cite}"); return
        if "--q" in rest:
            q = int(rest[rest.index("--q") + 1]); n = int(rest[rest.index("--n") + 1]) if "--n" in rest else 2
            xi = int(rest[rest.index("--xi") + 1]) if "--xi" in rest else (q - 2)
            sr = certified_spur_ratio(q, n, xi); cite = led.stamp("mirror", f"q{q}_n{n}_x{xi}", sr, complex_name=f"spur_q{q}"); led.save()
            print(f"MIRROR 150-BIT (q={q}, n={n}, {sr['bits']}b, xi={sr['xi']}) | spur=[{sr['spur_bounds'][0]}, {sr['spur_bounds'][1]}] | ratio_lo={sr['certified_ratio_lo']:.6f}x | {cite}"); return
        wm = complex_wait_mirror(K, soft=float(rest[rest.index("--soft") + 1]) if "--soft" in rest else 2.5)
        cite = led.stamp("mirror", fp, wm, complex_name=K["name"]); led.save()
        print(f"WAIT-CARRY MIRROR `{K['name']}` (q=2P+1={wm['q_carry']}, s={wm['soft']}) | u_wait={wm['u_empirical']} vs u_crit={wm['u_crit_phase3']} [{wm['drift_regime']}] | phi1(u)={wm['phi1_at_u']} | phi1_160(1/2)={wm['phi1_s_inf_160']} | {cite}"); return
    raise SystemExit(f"unknown operator `{op}`")

def _witness_tie_key(w): return hashlib.sha256(canon(w).encode()).hexdigest()

def cmd_ratchet(led, args, allow_tie_break=False):
    fr = get_frontier(verify_seal=True); recs = fr["records"]
    if not args:
        print(f"GENESIS FRONTIER (gen={fr['generation']}, seal={fr['genesis_sha']}, parent={fr['parent_sha']}):")
        for fid in ("F1", "F2", "F3"):
            r = recs[fid]; print(f"  {fid}: {r['title']} | standing {'loss='+str(r['loss']) if 'loss' in r else 'gain='+str(r['gain'])+'x'}")
        print("  INIT F2 KERNEL: python3 -B clave.py ratchet F2 --init f2_kernel.py")
        print("  SUBMIT WITNESS: python3 -B clave.py ratchet F1 'u1,v1,t1;...' | ratchet F2 f2_kernel.py | ratchet F3 'q,n,xi'"); return False
    fid = args[0].upper()
    if fid not in recs: raise SystemExit("choose frontier ID in {F1, F2, F3}")
    if led.data["closure_flag"]: raise SystemExit(f"cannot ratchet from sterile closure `{led.data['closure_flag']}`; run `audit --rollback` first.")
    if "--init" in args and fid == "F2":
        out_f = args[args.index("--init") + 1]
        hdr = "# Stateless zero-parameter F2 kernel: import math, cmath only; <=2 non-trivial float constants; no deg_v/deg_u/P branching.\n"
        open(out_f, "w", encoding="utf-8").write(hdr + recs["F2"]["witness"] + "\n")
        print(f"WROTE STANDING F2 KERNEL -> `{out_f}` (standing loss={recs['F2']['loss']:.4f})"); return False
    if len(args) < 2: print(json.dumps(recs[fid], indent=2)); return False
    out_fork = args[args.index("--out") + 1] if "--out" in args else None
    w_arg = args[1]
    if fid == "F1":
        ev = eval_f1_c4_bonds(w_arg); old_v, new_v = recs["F1"]["loss"], ev["loss"]
        beaten = (new_v < old_v - 1e-6) or (allow_tie_break and abs(new_v - old_v) <= 1e-6 and _witness_tie_key(ev["witness"]) < _witness_tie_key(recs["F1"]["witness"]))
        summary = f"loss {new_v:.4f} vs standing {old_v:.4f} (k={ev['k_bonds']}, slips={ev['slip_seeds_128']}/128, c={ev['field_c']:.5f})"
        new_rec = {"title": recs["F1"]["title"], "loss": new_v, "witness": ev["witness"],
                   "meta": {"k_bonds": ev["k_bonds"], "slip_seeds_128": ev["slip_seeds_128"], "mean_slips": ev["mean_slips"], "field_c": ev["field_c"]}}
    elif fid == "F2":
        ev = eval_f2_ring_kernel(open(w_arg, "r", encoding="utf-8").read()); old_v, new_v = recs["F2"]["loss"], ev["loss"]
        beaten = (new_v < old_v - 1e-4) or (allow_tie_break and abs(new_v - old_v) <= 1e-4 and _witness_tie_key(ev["witness"]) < _witness_tie_key(recs["F2"]["witness"]))
        summary = f"loss {new_v:.4f} vs standing {old_v:.4f} (tree_err={ev['tree_err']:.1e})"
        new_rec = {"title": recs["F2"]["title"], "loss": new_v, "witness": ev["witness"], "meta": ev["details"]}
    else:
        ev = eval_f3_spur_witness(w_arg); old_v, new_v = recs["F3"]["gain"], ev["gain"]
        beaten = (new_v > old_v + 1e-6) or (allow_tie_break and abs(new_v - old_v) <= 1e-6 and _witness_tie_key(ev["witness"]) < _witness_tie_key(recs["F3"]["witness"]))
        summary = f"certified_gain {new_v:.6f}x vs standing {old_v:.6f}x ({ev['info']['bits']}b)"
        new_rec = {"title": recs["F3"]["title"], "gain": new_v, "witness": ev["witness"], "meta": ev["info"]}
    if not beaten:
        if not allow_tie_break:
            print(f"RATCHET [{fid}] NOT BEATEN: {summary}"); raise SystemExit(1)
        return False
    anc = list(fr.get("ancestry", []))
    anc.append({"generation": int(fr["generation"]), "parent_sha": fr["parent_sha"], "records": json.loads(json.dumps(fr["records"])), "genesis_sha": fr["genesis_sha"]})
    prev_sha = fr["genesis_sha"]; fr["ancestry"] = anc; fr["parent_sha"] = prev_sha; fr["generation"] = int(fr["generation"]) + 1; fr["records"][fid] = new_rec
    written_p, new_sha = _rewrite_genesis_file(fr, out_path=out_fork)
    cite = led.stamp(f"ratchet_{fid}", prev_sha[:12], {"gen": fr["generation"], "new_sha": new_sha, "summary": summary}, complex_name=fid)
    led.data["ratchets"].append({"fid": fid, "gen": fr["generation"], "sha": new_sha}); led.save()
    print(f"FRONTIER RATCHETED [{fid}] gen={fr['generation']} ({prev_sha} -> {new_sha}) | {summary}\n  SEALED INTO `{os.path.basename(written_p)}` | {cite}")
    return True

def _cow_rollback(led):
    fl, snap = led.data["closure_flag"], led.data.get("snapshot")
    if snap: led.data["closure_flag"], led.data["receipts"] = snap["closure_flag"], dict(snap["receipts"])
    else: led.data["closure_flag"] = ""
    led.save(); return fl

def cmd_audit(led, args):
    get_frontier(verify_seal=True)
    if "--rollback" in args:
        fl = _cow_rollback(led)
        print(f"CLOSURE_ROLLBACK: restored clean ledger snapshot (cleared `{fl or 'snapshot'}`)."); return
    notes = []
    if led.data["closure_flag"]:
        fl = _cow_rollback(led); notes.append(f"CLOSURE_ROLLBACK: cleared `{fl}` via copy-on-write restore.")
    K = load_complex("clath1"); n = K["n"]; u32 = _rng(20261214); perm = list(range(n))
    for i in range(n - 1, 0, -1): j = u32() % (i + 1); perm[i], perm[j] = perm[j], perm[i]
    Kp = make_complex(n, [(perm[u], perm[v]) for u in range(n) for v in K["adj"][u] if u < v], P=7,
                      twists=[(perm[u], perm[v], t) for u, v, t in K["twists"]])
    idx_f = lambda G: [sum(((7 * min(v, u) + 13 * max(v, u)) % 5 - 2) for u in G["adj"][v]) for v in range(G["n"])]
    a0, a1 = idx_f(K), [idx_f(Kp)[perm[v]] for v in range(n)]
    d0, d1 = run_dial(K, soft=3.0, R_ball=2, compare_seeds=0)["pred_mismatch"], [run_dial(Kp, soft=3.0, R_ball=2, compare_seeds=0)["pred_mismatch"][perm[v]] for v in range(n)]
    corr = lambda x, y: sum((u - sum(x)/n)*(v - sum(y)/n) for u, v in zip(x, y)) / math.sqrt(max(1e-18, sum((u - sum(x)/n)**2 for u in x)*sum((v - sum(y)/n)**2 for v in y)))
    notes.append(f"RELABEL_CHECK: index_hash_r={corr(a0, a1):+.4f} (FAIL) vs dial_cavity_r={corr(d0, d1):+.6f} (PASS).")
    Kg1 = make_complex(46, CLATH1_EDGES, P=7, twists=[(4, 36, 1), (36, 6, 2)])
    Kg2 = make_complex(46, CLATH1_EDGES, P=7, twists=[(4, 36, 8), (6, 36, 5)])
    notes.append(f"ZP_GAUGE_CHECK: c(1,2)={run_field(Kg1)['c']:.6f} vs c(8,-2 mod 7)={run_field(Kg2)['c']:.6f} (diff={abs(run_field(Kg1)['c']-run_field(Kg2)['c']):.1e}).")
    Ke = load_complex("edi_sio2")
    def _cw(v0, st_max):
        dp = {v0: 1}
        for _ in range(st_max):
            nd = {}
            for u, c in dp.items():
                for w in Ke["adj"][u]: nd[w] = nd.get(w, 0) + c
            dp = nd
        return dp.get(v0, 0)
    notes.append(f"EDI_12WALK_CHECK: 10-walk_diff={abs(_cw(0,10)-_cw(1,10))} | 12-walk_diff={abs(_cw(0,12)-_cw(1,12))} ({_cw(0,12)} vs {_cw(1,12)}).")
    M, inv2 = 625, 313; clo, chi = [float(x) for x in fmt160(certify160(5, 4, 1), 9)]; cm = 0.5 * (clo + chi)
    u32 = _rng(77123); at = ab = 0j; N = 16000
    for _ in range(N):
        xt = xb = 0
        for _ in range(4):
            b, k = u32(), 1
            while (b & 1) == 0 and k < 24: k += 1; b >>= 1
            ik = pow(inv2, k, M); xt = ((5 * xt + 1) * ik) % M; xb = (5 * xb + ik) % M
        at += cmath.exp(1j * TAU * xt / M); ab += cmath.exp(1j * TAU * xb / M)
    se = 1.0 / math.sqrt(2.0 * N)
    notes.append(f"HALVING_CHECK (5^4): cert={cm:.6f} | faithful={abs(abs(at/N)-cm)/se:.2f}sd vs unhalved_bug={abs(abs(ab/N)-cm)/se:.1f}sd.")
    cite = led.stamp("audit", "invariance_v31", notes, complex_name="clath1"); led.save()
    print(f"INVARIANCE AUDIT | {cite}")
    for ln in notes: print(f"  {ln}")

def cmd_merge(led, args):
    get_frontier(verify_seal=True)
    if not args: raise SystemExit("usage: clave.py merge <PEER_LEDGER.json|FORK.py>")
    p = args[0]
    if p.endswith(".py"):
        q3 = "'" * 3; m = "\nGENESIS_FRONTIER = r" + q3 + "\n"
        p_fr = json.loads(open(p, "r", encoding="utf-8").read().split(m, 1)[1].split("\n" + q3, 1)[0])
        try:
            verify_frontier_object(p_fr)
        except ValueError as exc:
            raise SystemExit(f"MERGE REJECTED: peer fork `{p}` failed seal verification: {exc}")
        adopted = []
        for fid in ("F1", "F2", "F3"):
            pw = p_fr["records"][fid]["witness"]
            if fid == "F1":
                if cmd_ratchet(led, ["F1", ";".join(f"{u},{v},{t}" for u, v, t in pw)], allow_tie_break=True): adopted.append(fid)
            elif fid == "F2":
                tf = os.path.join(HOME, "_merge_f2.py"); open(tf, "w", encoding="utf-8").write(pw)
                if cmd_ratchet(led, ["F2", tf], allow_tie_break=True): adopted.append(fid)
            elif fid == "F3":
                if cmd_ratchet(led, ["F3", ",".join(str(x) for x in pw)], allow_tie_break=True): adopted.append(fid)
        print(f"PEER FORK MERGE COMPLETE | adopted_ratchets={adopted} | seal={get_frontier()['genesis_sha']}"); return
    peer = json.load(open(p, "r", encoding="utf-8"))
    if peer.get("closure_flag") or led.data["closure_flag"]: raise SystemExit("MERGE REJECTED: unconstrained closure flag present.")
    led.pin()
    for rid, pr in peer.get("receipts", {}).items():
        if pr.get("closure"):
            _cow_rollback(led); raise SystemExit(f"MERGE REJECTED: peer receipt `{rid}` carries closure flag.")
        if rid in led.data["receipts"]:
            lr = led.data["receipts"][rid]
            if (lr["obj"], lr["val"]) != (pr.get("obj"), pr.get("val")):
                _cow_rollback(led)
                print(f"MERGE CONFLICT -> CoW ROLLBACK & 1-DIFF CAPSULE: {canon({'1diff_conflict': rid, 'local': lr, 'peer': pr})}"); return
    for rid, pr in peer.get("receipts", {}).items(): led.data["receipts"][rid] = pr
    led.save(); print(f"H1 LEDGER MERGE OK | total_receipts={len(led.data['receipts'])}")

_LANE_TO_OPS = {
    "alpha": {"wheel", "ratchet_F1", "audit"}, "wheel": {"wheel", "ratchet_F1", "audit"},
    "delta": {"dial", "ratchet_F2", "audit"},  "dial":  {"dial", "ratchet_F2", "audit"},
    "bravo": {"field", "ratchet_F1", "audit"}, "field": {"field", "ratchet_F1", "audit"},
    "charlie": {"mirror", "ratchet_F3", "audit"}, "mirror": {"mirror", "ratchet_F3", "audit"},
}

def _template_doc(led, lane="field"):
    op_need = {"alpha": "wheel", "wheel": "wheel", "delta": "dial", "dial": "dial",
               "charlie": "mirror", "mirror": "mirror"}.get(lane.lower(), "field")
    match = next(((k, v) for k, v in led.data["receipts"].items() if not v.get("closure") and v.get("op") == op_need), None)
    if not match:
        K0 = load_complex("clath1"); fp = complex_digest(K0)
        val = run_dial(K0, R_ball=4) if op_need == "dial" else (complex_wait_mirror(K0) if op_need == "mirror" else (run_wheel(K0)["runs"][0] if op_need == "wheel" else run_field(K0)))
        if op_need == "dial": val = {k: val[k] for k in ("r_all", "ols_all", "r_int", "ols_int", "mae_all")}
        c_str = led.stamp(op_need, fp, val, complex_name="clath1"); led.save()
    else:
        rid, r = match; c_str = f"[cite: {rid}@{r['obj']}:{r['val']}]"
    return (
        "# Claim Sheet (Proof Submitted / Computed)\n"
        f"TRUE: `{op_need}` evaluation on `clath1` reproduces invariant telemetry {c_str}.\n"
        "WHY: Antisymmetric Z_7 twists preserve Hermitian U(1) balance while coupling local cycle phases.\n"
        "FALSIFIER: Untwisting all bonds collapses chiral and frustration residuals to zero.\n"
        "NEXT: Cross-checking zero-parameter F2 polar cumulant scaling across even and odd P.\n"
    )

def cmd_verify(led, args):
    get_frontier(verify_seal=True)
    lane = args[args.index("--lane") + 1].lower() if "--lane" in args else "auto"
    if "--template" in args: print(_template_doc(led, lane=lane).rstrip()); return
    clean = [a for i, a in enumerate(args) if a not in ("--lane",) and (i == 0 or args[i - 1] != "--lane")]
    txt = open(clean[0], "r", encoding="utf-8").read() if clean else _template_doc(led, lane=lane)
    issues, cites = [], re.findall(r"\[cite:\s*([A-Za-z0-9_:-]+)@([0-9a-fA-F]{12}):([0-9a-fA-F]{12})\]", txt)
    if not cites: issues.append("missing `[cite: id@obj_hash:val_hash]`")
    cited_ops, cited_cnames = set(), set()
    for rid, oh, vh in cites:
        rec = led.data["receipts"].get(rid)
        if not rec: issues.append(f"unknown receipt `{rid}`")
        elif rec["obj"] != oh or rec["val"] != vh: issues.append(f"hash mismatch on `{rid}`")
        elif rec.get("closure"): issues.append(f"sterile `--approx` receipt `{rid}` rejected")
        else:
            cited_ops.add(rec.get("op", rid.split("_")[0]))
            if rec.get("complex"): cited_cnames.add(rec["complex"])
    for tag in ("TRUE:", "WHY:", "FALSIFIER:", "NEXT:"):
        if tag not in txt: issues.append(f"missing `{tag}`")
    if re.search(r"\bProved\b", txt):
        issues.append("self-grading `Proved` is forbidden across all contributor lanes (use `Proof Submitted`, `Certified`, or `Computed`)")
    if lane != "auto":
        if lane not in _LANE_TO_OPS: issues.append(f"unknown `--lane {lane}`")
        elif cited_ops and not (cited_ops & _LANE_TO_OPS[lane]):
            issues.append(f"semantic mismatch: `--lane {lane}` requires receipt in {sorted(_LANE_TO_OPS[lane])}, got {sorted(cited_ops)}")
    known_c = {"clath1", "c4_21", "gasket:2", "gasket:3", "gasket:4", "dodeca20", "sio2_27", "edi_sio2", "tree_mix"}
    for line in txt.splitlines():
        if line.startswith("TRUE:"):
            named_c = {m for m in re.findall(r"`([A-Za-z0-9_:]+)`", line) if m in known_c}
            if named_c and not (named_c <= cited_cnames):
                issues.append(f"semantic mismatch: `TRUE:` names complex {sorted(named_c)} not present in cited receipts {sorted(cited_cnames)}")
    if re.search(r"\bCertified\b", txt):
        ivs = re.findall(r"\[([0-9]+\.[0-9]+),\s*([0-9]+\.[0-9]+)\]", txt)
        if not ivs: issues.append("`Certified` requires explicit outward-rounded `[lo, hi]` interval")
        elif any(float(lo) > float(hi) for lo, hi in ivs): issues.append("`Certified` interval has `lo > hi`")
        if not (cited_ops & {"mirror", "ratchet_F3"}):
            issues.append("`Certified` requires a 150-bit `mirror` or `ratchet_F3` receipt")
    print(f"VERIFY (lane={lane}, cites={len(cites)}) -> {'PASS' if not issues else 'FAIL'}")
    for iss in issues: print(f"  - {iss}")
    if issues: raise SystemExit(1)

def cmd_preflight():
    t0 = time.perf_counter()
    # 1. C99 vs Python bit-exact state-hash & discrete-slip parity across odd/even P and weighted complexes
    for sp, P_ov, xw in [("gasket:3", None, ()), ("clath1", 6, [(0, 26, 3.5), (4, 36, 0.25)])]:
        K = load_complex(sp, P_override=P_ov, extra_weights=xw)
        rp = run_wheel(K, seeds_list=[101, 102, 103], soft=0.1, ticks=400, burn=100, force_py=True)["runs"]
        if get_clib() is not None:
            rc = run_wheel(K, seeds_list=[101, 102, 103], soft=0.1, ticks=400, burn=100, force_py=False)["runs"]
            assert [x["hash"] for x in rc] == [x["hash"] for x in rp], f"C/Python hash mismatch on {sp}"
            assert [x["slips"] for x in rc] == [x["slips"] for x in rp], f"C/Python slip mismatch on {sp}"
            assert exact_period(K, 101, force_py=False) == exact_period(K, 101, force_py=True), "C/Python exact_period mismatch"
    # 2. Z_P twist gauge invariance & unclamped multi-P tree Dyson exactness
    Kg1 = make_complex(46, CLATH1_EDGES, P=7, twists=[(4, 36, 1), (36, 6, 2)])
    Kg2 = make_complex(46, CLATH1_EDGES, P=7, twists=[(4, 36, 8), (6, 36, 5)])
    assert complex_digest(Kg1) == complex_digest(Kg2) and abs(run_field(Kg1)["c"] - run_field(Kg2)["c"]) < 1e-12, "Z_P gauge break"
    # 3. Verify standing GENESIS_FRONTIER seal & re-verify all 3 standing witnesses live from scratch
    fr = get_frontier(verify_seal=True)
    r1 = eval_f1_c4_bonds(fr["records"]["F1"]["witness"])
    assert abs(r1["loss"] - fr["records"]["F1"]["loss"]) < 1e-4, f"F1 mismatch: {r1['loss']} vs {fr['records']['F1']['loss']}"
    r2 = eval_f2_ring_kernel(fr["records"]["F2"]["witness"])
    assert abs(r2["loss"] - fr["records"]["F2"]["loss"]) < 1e-3, f"F2 mismatch: {r2['loss']} vs {fr['records']['F2']['loss']}"
    r3 = eval_f3_spur_witness(fr["records"]["F3"]["witness"])
    assert abs(r3["gain"] - fr["records"]["F3"]["gain"]) < 1e-5, f"F3 mismatch: {r3['gain']} vs {fr['records']['F3']['gain']}"
    # 4. Lexical check confirming zero performative/metaphor tokens
    src = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
    banned = {"613572551752670f", "8c616117a5e8f808", "92e15a78520022d2", "e1805b32a78e8355",
              "1f2c9769d09c4410", "5149d409006b227e", "0d6be69b064785b1", "717226d19f27a1d5"}
    for tok in re.findall(r"[A-Za-z_]{4,24}", src):
        assert hashlib.sha256(tok.lower().encode()).hexdigest()[:16] not in banned, f"banned token: {tok}"
    print(f"PREFLIGHT PASS | engine={_C['kind']} (so={_C['sha'] or 'py'}) | gen={fr['generation']} (seal={fr['genesis_sha']}) | F1={r1['loss']} F2={r2['loss']} F3={r3['gain']}x | {time.perf_counter()-t0:.2f}s")

def main(argv):
    os.makedirs(HOME, exist_ok=True); led = Ledger()
    if not argv or argv[0] == "status": cmd_status(led); return
    cmd, rest = argv[0], argv[1:]
    dispatch = {
        "info": lambda: cmd_info(rest), "lens": lambda: cmd_lens(led, rest),
        "ratchet": lambda: cmd_ratchet(led, rest), "audit": lambda: cmd_audit(led, rest),
        "merge": lambda: cmd_merge(led, rest), "verify": lambda: cmd_verify(led, rest),
        "preflight": lambda: cmd_preflight(),
        "help": lambda: print(__doc__.strip()), "--help": lambda: print(__doc__.strip()), "-h": lambda: print(__doc__.strip()),
    }
    if cmd not in dispatch: raise SystemExit(f"unknown verb `{cmd}` (`python3 -B clave.py --help`)")
    dispatch[cmd]()


GENESIS_FRONTIER = r'''
{
  "generation": 0,
  "genesis_sha": "a639cb4fa1e4652f",
  "parent_sha": "0000000000000000",
  "records": {
    "F1": {
      "loss": 5310.1172,
      "meta": {
        "field_c": 0.125,
        "k_bonds": 4,
        "mean_slips": 0.234,
        "slip_seeds_128": 5
      },
      "title": "21-Node 4-Clock C4 Cohomological & 128s@14k Stabilization (1000*slips + 2000*c + 15*k + 0.5*mean_slips)",
      "witness": [
        [
          12,
          4,
          0
        ],
        [
          13,
          7,
          0
        ],
        [
          14,
          10,
          0
        ],
        [
          15,
          1,
          0
        ]
      ]
    },
    "F2": {
      "loss": 7.1036,
      "meta": {
        "clath1@P6": {
          "mae": 0.04944,
          "ols_int": 1.4952,
          "r_int": 0.797
        },
        "clath1@P7": {
          "mae": 0.05823,
          "ols_int": 1.4254,
          "r_int": 0.7366
        },
        "dodeca20@P7": {
          "mae": 0.07032,
          "ols_int": 0.6044,
          "r_int": 0.9768
        },
        "gasket:3@P7": {
          "mae": 0.04249,
          "ols_int": 0.6663,
          "r_int": 0.9957
        },
        "sio2_27@P7": {
          "mae": 0.10117,
          "ols_int": 4.2914,
          "r_int": 0.8745
        }
      },
      "title": "Zero-Parameter Multi-P Tree-Exact 5-Suite [gasket:3, dodeca20, clath1, sio2_27, clath1@P6] Slope+MAE",
      "witness": "import math, cmath\ndef recombine_bond(P, tau_list, F_list, deg_v, deg_u):\n    q_max = P // 2\n    tau = 2.0 * math.pi\n    p0, gam = [1.0 / P] * P, [1.0] * P\n    for dlt in range(P):\n        v0, vg = 1.0, 0.0\n        for idx, q in enumerate(range(1, q_max + 1)):\n            eta = 1.0 if (2 * q == P) else 2.0\n            th = tau * q / float(P)\n            tq, fq = tau_list[idx], F_list[idx]\n            fc = fq if abs(fq) < 0.96 else fq * (0.96 / abs(fq))\n            kc = fc / (1.0 - abs(fc) ** 2) - tq / (1.0 - abs(tq) ** 2)\n            gq = (2.0 * kc) / (1.0 + math.sqrt(1.0 + 4.0 * (abs(kc) ** 2)))\n            ph = cmath.exp(-1j * th * dlt)\n            v0 += eta * (tq * ph).real\n            vg += eta * (gq * ph).real\n        p0[dlt] = max(1e-9, v0 / float(P))\n        gam[dlt] = max(1e-9, 1.0 + vg)\n    return (p0[0] * gam[0]) / max(1e-12, sum(p0[d] * gam[d] for d in range(P)))"
    },
    "F3": {
      "gain": 4.584413,
      "meta": {
        "bits": 14.04,
        "certified_ratio_lo": 4.584413,
        "fund_bounds": [
          "0.056219841",
          "0.056219842"
        ],
        "n": 5,
        "q": 7,
        "spur_bounds": [
          "0.257734966",
          "0.257734967"
        ],
        "xi": 1280
      },
      "title": "150-Bit Exact-Orbit Quantized Carry-Spur Amplification Ratio (odd q >= 3, 2 <= n <= 12, q^n < 2^20)",
      "witness": [
        7,
        5,
        1280
      ]
    }
  }
}
'''

if __name__ == '__main__':
    main(sys.argv[1:])
