#!/usr/bin/env python3
"""Turn two transcribed rhythms into periodic timetables. No audio files required.

Track x lives modulo 3001. A soft beat sends x to w*x and a loud one to
1-w*x, where w^2+w+1=0. In order, the two bars compose to translations
by 2-2*w and 0. One is a generator, the other the identity. Glue the end
of the bar back with a turn x -> w*x instead and BOTH maps become
order-three permutations with one fixed point (1-w is invertible).
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import verify_white as VW  # noqa: E402

WORDS = ("abbabaaabaaa", "aaabbaababaa")
T = 3001
OMEGA = 934  # omega^2 + omega + 1 = 0 mod T
PAD = 1089
STRIDE = PAD + 1


def window_deck(hits, period, width):
    """A binary window is specified exactly by the offsets of its loud clicks."""
    return Counter(tuple(sorted(d for i in hits if (d := (i - start) % period) < width))
                   for start in range(period))


def check_listening_horizon():
    period = len(WORDS[0]) * STRIDE
    hits = [[i * STRIDE for i, beat in enumerate(word) if beat == "b"] for word in WORDS]
    pairs = [Counter((i - j) % period for i in h for j in h) for h in hits]
    width = 3 * STRIDE
    # Shorter decks follow by truncating every window in the longest equal deck.
    left, right = [window_deck(h, period, width) for h in hits]
    if pairs[0] != pairs[1] or left != right:
        raise ValueError("The two rhythms are distinguishable too early")
    witness = (0, STRIDE, 3 * STRIDE)  # bbab sampled on the original clock
    if [window_deck(h, period, width + 1)[witness] for h in hits] != [1, 0]:
        raise ValueError("Missing first distinguishing window")
    print(f"Same accent pairs at every lag. First different window: {width + 1:,} ticks.")


def route(word, track):
    for beat in word:
        track = (OMEGA * track if beat == "a" else 1 - OMEGA * track) % T
    return track


def timetable(word, twist):
    # Each beat is followed by PAD soft clicks. Their switch product is identity.
    # Contract three blocks per arc: each tick takes 1 or 2, so every integer
    # duration in [lower, 2*lower] is attainable without changing connectivity.
    lower = 3 * STRIDE
    arcs = []
    for i in range(0, len(word), 3):
        next_layer = ((i + 3) % len(word)) // 3
        for track in range(T):
            u = len(arcs)
            dest = route(word[i:i + 3], track)
            if twist and next_layer == 0:
                dest = OMEGA * dest % T
            v = next_layer * T + dest
            arcs.append([u, u, v, lower, 2 * lower, 1])

    times = [None] * len(arcs)
    durations = {}
    cuts = []
    lengths = Counter()
    slack = 0
    for start in range(len(arcs)):
        if times[start] is not None:
            continue
        cycle = []
        u = start
        while times[u] is None:
            times[u] = len(cycle) * lower % T
            durations[str(u)] = lower
            cycle.append(u)
            u = arcs[u][2]
        if u != start:
            raise ValueError("Switches must be permutations")
        ticks = len(cycle) * lower
        lengths[ticks] += 1
        wait = -ticks % T
        if wait:
            # The last arc absorbs the wait. A unit-weight cycle cut proves
            # that no timetable can pay less on this component.
            durations[str(cycle[-1])] += wait
            slack += wait
            cuts.append({"signed_arcs": [[a, 1] for a in cycle], "multiplier": f"1/{T - wait}"})
    return lengths, {
        "kind": "pesp_farkas_dual", "period_T": T, "n_events": len(arcs), "arcs": arcs,
        "primal_potentials": times, "primal_durations": durations,
        "cycle_cuts": cuts, "claimed_lower_bound": slack,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, help="Keep all four JSON proofs in this directory")
    args = parser.parse_args()
    if (OMEGA**2 + OMEGA + 1) % T or pow(OMEGA, PAD, T) != 1:
        raise ValueError("The padding must leave the switch unchanged")
    check_listening_horizon()
    with TemporaryDirectory() as tmp:
        folder = args.out_dir or Path(tmp)
        folder.mkdir(parents=True, exist_ok=True)
        for seam in ("straight", "twisted"):
            print(f"{seam.capitalize()} seam:")
            for number, word in enumerate(WORDS, 1):
                lengths, cert = timetable(word, twist=seam == "twisted")
                path = folder / f"rhythm_{number}_{seam}.cert.json"
                path.write_text(json.dumps(cert, separators=(",", ":")) + "\n", encoding="utf-8")
                result = VW.verify_file(path)["result"]
                if not result["optimal_closed"]:
                    raise ValueError(f"Unclosed timetable bound for {word}")
                circuits = " + ".join(f"{n:,} x {ticks:,}" for ticks, n in sorted(lengths.items()))
                print(f"  {word}  circuits: {circuits}  certified minimum wait: {result['primal_slack']:,}")


if __name__ == "__main__":
    main()
