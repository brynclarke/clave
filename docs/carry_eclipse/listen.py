"""Blind two-alternative test. Measure only the PCM, or score a previously recorded answer."""
import argparse
import cmath
import hashlib
import json
import math
from pathlib import Path
import struct
import wave


def cues(path):
    """Compare octave phase increments and centroids after dividing out the twelfth."""
    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        if (wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (1, 2, rate):
            raise ValueError(f"Expected one second of mono PCM16: {path}")
        samples = struct.unpack(f"<{rate}h", wav.readframes(rate))
    # The middle 800 ms contains an integer number of periods of every partial.
    def coefficient(f):
        step = cmath.exp(-2j * math.pi * f / rate)
        z = 0j
        for s in samples[rate//10:-rate//10]:
            z = z * step + s
        return z * step

    def profile(f):
        z = [coefficient(f << j) for j in range(6)]
        phase = [cmath.phase(b * a.conjugate()) for a, b in zip(z, z[1:])]
        power = [abs(v)**2 for v in z]
        centroid = sum((55 << j) * p for j, p in enumerate(power)) / sum(power)
        return phase, centroid

    low, a = profile(55)
    high, b = profile(165)
    return math.sqrt(sum(math.remainder(x-y, math.tau)**2 for x, y in zip(low, high)) / len(low)), abs(a-b)


def measure(trials):
    phase, tilt = "", ""
    for i in range(1, 13):
        x, y = (cues(trials / f"{i:02}_{label}.wav") for label in "XY")
        print(f"{i:02}  phase RMS (rad) {x[0]:.7g} {y[0]:.7g}  tilt (Hz) {x[1]:.7g} {y[1]:.7g}")
        phase += "X" if x[0] > y[0] else "Y"
        tilt += "X" if x[1] > y[1] else "Y"
    print("Phase choices:", phase)
    print("Tilt choices: ", tilt)


def score(path, answers, digest):
    if len(answers) != 12 or set(answers) - set("XY"):
        raise ValueError("Record exactly twelve X/Y choices before unblinding")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Key differs from the commitment printed at render time")
    key = json.loads(data)
    correct = sum(a == b for a, b in zip(answers, key["trials"]))
    tail = sum(math.comb(12, i) for i in range(correct, 13)) / 2**12
    print(f"{correct}/12 correct; fair-guess upper tail {tail:.6g}. Full-track eclipse: {key['full']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure", action="store_true", help="read only the shuffled WAV clips in PATH")
    mode.add_argument("--score", nargs=2, metavar=("CHOICES", "KEY_SHA256"), help="unblind with PATH/key")
    args = parser.parse_args()
    if args.measure:
        measure(args.path)
    else:
        score(args.path / "eclipse_KEY.json", *args.score)
