#!/usr/bin/env python3
"""Predict a carry-wedge eclipse from 120 shallow levels; let the referee judge it.

W_n(q, c) is the largest |v_n(c * 2^r)| along the doubling ray. Our forecast
replaces the recursion after level 120 with the phase-free smoother
next(s+1) = (u(s) + next(s)) / 2, convolution with one Geometric(1/2)
carry. Audio uses the referee's complex disks, not the forecast.

In this model, W_n ~ |sum_s u_120(s)| / sqrt(4 pi n) for a fixed seed.
The q=3001 deferent c=2999 and its third harmonic 8997 differ by 0.34%
in mass. The predicted eclipse is at n=1543.

  python3 -I -B examples/carry_eclipse.py                  # predict, ~5 s
  python3 -I -B examples/carry_eclipse.py --mint /tmp/e.cert.json   # + referee, ~2 min
  python3 -I -B examples/carry_eclipse.py --wav /tmp/eclipse        # blind A/B listening test
"""

import argparse
import base64
import cmath
import hashlib
import json
import math
from pathlib import Path
import secrets
import struct
import sys
import wave

ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = ROOT / "docs" / "carry_eclipse"
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(LAB_DIR))
from referee import verify_white as VW  # noqa: E402

N0 = 120
TOP = 2 * N0 + 700


def shallow(q, c):
    """Float64 replica of the referee recursion for levels 1..N0 (phases from exact integers)."""
    s_lo = -(2 * N0 + 380)
    width = TOP - s_lo + 1
    prev = [1 + 0j] * width
    peaks = {}
    qt = 1
    for t in range(1, N0 + 1):
        qt *= q
        x = c * pow((qt + 1) >> 1, -s_lo, qt) % qt
        curr = [0j] * width
        acc = 0j
        for i in range(width - 1):
            acc = (acc + cmath.exp(2j * math.pi * ((x << 60) // qt) / (1 << 60)) * prev[i]) * 0.5
            curr[i + 1] = acc
            x <<= 1
            if x >= qt:
                x -= qt
        prev = curr
        peaks[t] = max((abs(prev[-s_lo + s]) for s in range(TOP + 1) if c << s < qt), default=0.0)
    return prev[-s_lo:], peaks


def transfer(profile, n_max):
    """Phase-free smoother from N0 to n_max; returns heights and winning rays."""
    size = 2 * n_max + 900
    u = profile + [0j] * (size - len(profile))
    peaks, rays = {}, {}
    for t in range(N0 + 1, n_max + 1):
        nxt = [0j] * size
        acc = 0j
        for s in range(size - 1):
            acc = (acc + u[s]) * 0.5
            nxt[s + 1] = acc
        u = nxt
        r = max(range(2 * t - 60, 2 * t + 160), key=lambda s: abs(u[s]))
        peaks[t], rays[t] = abs(u[r]), r
    return peaks, rays


def heights(q, c, n_max):
    profile, peaks = shallow(q, c)
    deep, rays = transfer(profile, n_max)
    peaks.update(deep)
    return peaks, profile, rays


def crest(profile, n, ray):
    """Local off-grid interpolation of the predicted peak, not a certified frequency."""
    m = n - N0
    normalizer = math.lgamma(m)
    terms = [(s, v) for s, v in enumerate(profile) if abs(v) > 1e-40]

    def height(r):
        total = 0j
        for s, v in terms:
            y = r - s
            if y < m:
                break
            log_p = math.lgamma(y) - normalizer - math.lgamma(y - m + 1) - y * math.log(2)
            total += math.exp(log_p) * v
        return abs(total)

    left, right = ray - 1, ray + 1
    for _ in range(30):
        a, b = (2 * left + right) / 3, (left + 2 * right) / 3
        if height(a) < height(b):
            left = a
        else:
            right = b
    x = (left + right) / 2
    return x, height(x)


def bracket(value):
    scale = 10 ** 12
    return [f"{math.floor((value - 2e-12) * scale)}/{scale}", f"{math.ceil((value + 2e-12) * scale)}/{scale}"]


def mint(path, q, rival, n_star, w_rival, w_law):
    item = {"q": q, "n_star": n_star, "c_rival": rival,
            "prev_seed_rival": bracket(w_rival[n_star - 1]), "prev_seed_top": bracket(w_law[n_star - 1]),
            "curr_seed_rival": bracket(w_rival[n_star]), "curr_seed_top": bracket(w_law[n_star])}
    cert = {"kind": "syracuse_wedge_rational", "q3_n1_cyclotomic": {"a": -1, "b": 1, "den": 3},
            "q3_n1_M1_squared": "1/3", "certified_crossovers": [item]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cert, indent=2) + "\n", encoding="utf-8")
    print(f"Referee recomputes levels {n_star - 1} and {n_star} from scratch ...", flush=True)
    print("  ", VW.verify_file(path)["result"])


OCTAVES = 6
RATE = 22050
SECONDS = 12


def disk_stacks(q, c, levels, origins=None):
    """Fold both voices by the same octaves, preserving relative phase and the 3:1 ratio."""
    from eclipse_lab import LAB

    starts, rows = [], []

    def capture(n, burn, px, py, pr, qt):
        stop = ((qt - 1) // c).bit_length()
        if origins is None:
            peak = max(range(stop), key=lambda r: px[burn + r] ** 2 + py[burn + r] ** 2)
            start = max(0, peak - OCTAVES // 2)
        else:
            start = origins[n - 1]
        starts.append(start)
        row = []
        for r in range(start, start + OCTAVES):
            if r >= stop:
                row.append(0j)
                continue
            i = burn + r
            if pr[i] * 32768 >= VW.ONE_128:
                raise ArithmeticError(f"Disk too wide for PCM at n={n}, c={c}, r={r}")
            row.append(complex(px[i], py[i]) / VW.ONE_128)
        rows.append(row)

    LAB(q, levels, c, hook=capture)
    return starts, rows


def voices(low, high):
    """The control copies the lower stack at fixed attenuation. Match total power per level."""
    ratio = max(map(abs, high[1])) / max(map(abs, low[1]))
    if not 0 < ratio < 1:
        raise ValueError("Need a subordinate third harmonic at level 2 for this control")
    bell = [math.sin(math.pi * (j + 0.5) / OCTAVES) ** 2 for j in range(OCTAVES)]
    real, control = [], []
    for lo, hi in zip(low, high):
        locked = [ratio * a if b else 0j for a, b in zip(lo, hi)]
        a = [v * w for v, w in zip(lo + hi, bell * 2)]
        b = [v * w for v, w in zip(lo + locked, bell * 2)]
        gain = math.sqrt(sum(abs(v) ** 2 for v in a) / sum(abs(v) ** 2 for v in b))
        real.append(a)
        control.append([v * gain for v in b])
    return real, control


def synthesize(rows):
    # Integer-Hz carriers repeat every second. Interpolate complex weights, not wrapped angles.
    freqs = [f << j for f in (55, 165) for j in range(OCTAVES)]
    carriers = [[cmath.exp(2j * math.pi * f * i / RATE) for f in freqs] for i in range(RATE)]
    total = SECONDS * RATE
    samples = []
    for i in range(total):
        j, rem = divmod(i * (len(rows) - 1), total - 1)
        frac = rem / (total - 1)
        a, b = rows[j], rows[min(j + 1, len(rows) - 1)]
        s = sum(((x + frac * (y - x)) * z).imag for x, y, z in zip(a, b, carriers[i % RATE]))
        samples.append(s)
    return samples


def render(folder, q, levels):
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.glob("eclipse_*")) or (folder / "listen.html").exists():
        raise FileExistsError("Use a new listening directory to preserve the blinded trial")
    starts, low = disk_stacks(q, q - 2, levels)
    _, high = disk_stacks(q, 3 * (q - 2), levels, starts)
    tracks = [synthesize(rows) for rows in voices(low, high)]
    gain = 0.9 * 32767 / max(abs(s) for track in tracks for s in track)
    trials = folder / "eclipse_trials"
    trials.mkdir()

    def pair(directory, name, start, end):
        real = secrets.choice("XY")
        for label in "XY":
            # Fade each cut separately so a click cannot give away the condition.
            samples = tracks[int(label != real)][start:end]
            fade = RATE // 200
            for i in range(fade):
                samples[i] *= i / fade
                samples[-1 - i] *= i / fade
            with wave.open(str(directory / f"{name}_{label}.wav"), "wb") as out:
                out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                out.writeframes(struct.pack(f"<{len(samples)}h", *(round(gain * s) for s in samples)))
        return real

    key = {"full": pair(folder, "eclipse", 0, SECONDS * RATE),
           "trials": "".join(pair(trials, f"{i+1:02}", i * RATE, (i + 1) * RATE) for i in range(SECONDS)),
           "salt": secrets.token_hex(16)}
    data = (json.dumps(key) + "\n").encode()
    (folder / "eclipse_KEY.json").write_bytes(data)
    clips = [base64.b64encode(path.read_bytes()).decode("ascii") for path in sorted(trials.glob("*.wav"))]
    player = (LAB_DIR / "player.html").read_text(encoding="utf-8")
    player = player.replace("/*clips*/[]", json.dumps(clips)).replace("/*answers*/''", json.dumps(key["trials"]))
    (folder / "listen.html").write_text(player, encoding="utf-8")
    print(f"Blind pair and {SECONDS} independently shuffled one-second pairs in {folder}.")
    print("Open listen.html offline. Choose the changing twelfth in each pair before reading the key.")
    print(f"Key SHA-256: {hashlib.sha256(data).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--q", type=int, default=3001)
    parser.add_argument("--k", type=int, default=3, help="Odd harmonic of the q-2 deferent")
    parser.add_argument("--n-max", type=int, default=1600)
    parser.add_argument("--envelope", action="store_true", help="Compare off-grid crests around the deep overtake")
    parser.add_argument("--mint", type=Path, help="Write the predicted crossing as a certificate and verify it")
    parser.add_argument("--wav", type=Path, help="Render a blind A/B pair through --listen-to levels")
    parser.add_argument("--listen-to", type=int, default=1200)
    args = parser.parse_args()
    q, law = args.q, args.q - 2
    rival = args.k * law
    if q < 7 or q % 2 == 0 or args.k < 3 or args.k % 2 == 0 or math.gcd(rival, q) != 1 or args.n_max <= N0:
        raise ValueError("Need odd q >= 7, odd k >= 3 with gcd(k, q) = 1, and n_max > 120")
    if args.wav and (args.k != 3 or not 2 <= args.listen_to <= min(args.n_max, 1600)):
        parser.error("Audio requires k=3 and 2 <= listen-to <= min(n-max, 1600)")
    w_law, low, r_low = heights(q, law, args.n_max)
    w_rival, high, r_high = heights(q, rival, args.n_max)
    print(f"q={q}: model mass |Lambda({law})| = {abs(sum(low)):.6f}, |Lambda({rival})| = {abs(sum(high)):.6f}")
    ups = [n for n in range(3, args.n_max + 1) if w_rival[n - 1] < w_law[n - 1] and w_rival[n] > w_law[n]]
    downs = [n for n in range(3, args.n_max + 1) if w_rival[n - 1] > w_law[n - 1] and w_rival[n] < w_law[n]]
    print(f"  predicted overtakes by {rival}: {ups or 'none'}; retakes by {law}: {downs or 'none'}")
    for n in ups[:1]:
        print(f"  n={n - 1}: {w_rival[n - 1]:.12f} < {w_law[n - 1]:.12f}")
        print(f"  n={n}: {w_rival[n]:.12f} > {w_law[n]:.12f}")
    if args.envelope:
        target = next((n for n in ups if n > N0), None)
        if target is None:
            parser.error("No predicted post-120 overtake to interpolate")
        for n in range(max(N0 + 1, target - 8), min(args.n_max, target + 8) + 1):
            x, a = crest(low, n, r_low[n])
            y, b = crest(high, n, r_high[n])
            print(f"  n={n}  r={x:.4f},{y:.4f}  grid gap={w_rival[n]-w_law[n]:+.6g}  off-grid gap={b-a:+.6g}")
    if args.mint:
        if not ups or rival >= 4 * q or ups[0] > VW.MAX_WEDGE_N_STAR:
            raise ValueError("No overtake the crossover schema can certify")
        mint(args.mint, q, rival, ups[0], w_rival, w_law)
    if args.wav:
        render(args.wav, q, args.listen_to)


if __name__ == "__main__":
    main()
