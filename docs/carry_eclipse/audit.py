"""Post-seal carry checks. Run from the repo root; no forecast is used."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(HERE))
from referee import verify_white as VW  # noqa: E402
from examples.mint_carry_crossover import bracket_1e12  # noqa: E402
from eclipse_lab import exact_trace  # noqa: E402


def pair_gaps(q, n):
    """Enclose W(3(q-2)) - W(q-2) at n-1 and n, including the maximum over all legal rays."""
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(VW._certify_wedge_int128_from_scratch, q, n, k * (q - 2)) for k in (1, 3)]
        law, third = (job.result() for job in jobs)
    return {m: (third[m][0] - law[m][1], third[m][1] - law[m][0]) for m in (n - 1, n)}


def check_pair(q, n, signs):
    for (m, (lo, hi)), expected in zip(pair_gaps(q, n).items(), signs):
        print(f"q={q} n={m}: 2^128 * (W3-W1) in [{lo * VW.ONE_128}, {hi * VW.ONE_128}]")
        if min(expected * lo, expected * hi) <= 0:
            raise ArithmeticError(f"Expected strict sign {expected} at q={q}, n={m}")


def square_probe(q, depth):
    seeds = [q - 2, q * q - 4]
    if q % 3:
        seeds.append(3 * (q - 2))
    rows = {c: exact_trace(q, c, depth, windows=set()) for c in seeds}
    law, square = rows[seeds[0]], rows[seeds[1]]
    third = rows[seeds[2]] if q % 3 else None
    best = max(square, key=lambda n: square[n]["hi"] / law[n]["lo"])
    ratio = square[best]["hi"] / law[best]["lo"]
    if ratio >= 1 or any(square[n]["hi"] / law[n]["lo"] >= square[best]["lo"] / law[best]["hi"]
                         for n in square if n != best):
        raise ArithmeticError(f"Cannot establish a unique closest approach below W1 for q={q}")

    # Anchor the closest approach and both sides of every swap with the third harmonic.
    levels = {best}
    above = []
    previous = None
    if third is not None:
        for n in range(2, depth + 1):
            ahead = square[n]["lo"] > third[n]["hi"]
            if not ahead and square[n]["hi"] >= third[n]["lo"]:
                raise ArithmeticError(f"Unresolved square vs third comparison: q={q}, n={n}")
            if ahead:
                above.append(n)
            if previous is not None and ahead != previous:
                levels.update((n - 1, n))
            previous = ahead
    print(f"q={q}, n=2..{depth}: max square/law at {best} (~{float(ratio):.9f}); "
          f"square above third: {above if third is not None else 'nonunit'}", flush=True)
    anchors = []
    for n in sorted(levels):
        if n > VW.MAX_CENTRAL_M:
            raise ValueError(f"Cannot anchor q={q}, n={n} in the central-value schema")
        for c in seeds:
            row = rows[c][n]
            anchors.append({"q": q, "m": n, "xi": c << row["r"],
                            "enclosure": bracket_1e12((row["lo"], row["hi"]))})
    return anchors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("retake", "head-start", "squares"))
    args = parser.parse_args()
    if args.check == "retake":
        print(VW.verify_file(ROOT / "certs/community/syracuse_q3023_n17.cert.json")["result"])
        check_pair(3023, 347, (1, -1))
    elif args.check == "head-start":
        check_pair(3001, 1546, (1, 1))
    else:
        anchors = []
        for q in range(9, 36, 2):
            anchors.extend(square_probe(q, 600))
        anchors.extend(square_probe(3001, 1600))
        path = HERE / "square_tier.cert.json"
        if json.loads(path.read_bytes())["central_value_enclosures"] != anchors:
            raise ValueError("Square-tier anchors differ from the exact scan")
        print(VW.verify_file(path)["result"])


if __name__ == "__main__":
    main()
