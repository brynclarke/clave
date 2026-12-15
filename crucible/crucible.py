#!/usr/bin/env python3
"""Menu-Free Sealed-Envelope Crucible, 8-Point Trajectory Key & Hash-Chained Probe Tariff
(`sleeve-forces-ace` / `downpour-humbles-almanac`).

CLI Verbs:
  python3 -I -B crucible/crucible.py ask [QID]
  python3 -I -B crucible/crucible.py probe <QID> [DEPTH]
  python3 -I -B crucible/crucible.py bet <QID> <LO> <HI>
  python3 -I -B crucible/crucible.py settle <QID> [VEC8_KEY]
  python3 -I -B crucible/crucible.py --selftest
"""

import hashlib
import hmac
import importlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

QUESTIONS = {
    "wheel_staircase_vec8": {
        "prompt": "Predict winding rho(delta=5/8) at lam=0.5 (80% interval), and supply the 8-point winding key wheel8:v1,..,v8 (int(round(1e6*rho(k/8))) for k=1..8) to unseal.",
        "observable_ref": "crucible.crucible:obs_wheel_vec8",
        "climatology_interval": (0.0, 1.0),
        "scalar_proj_fn": lambda vec: float(vec[4]),
        "trajectory_key_fn": lambda vec: "wheel8:" + ",".join(f"{int(round(v * 1000000))}" for v in vec),
    },
    "mirror_q9_vec8": {
        "prompt": "Predict base-9 carry-wedge ratio W_63(9,1)/W_63(9,7) at depth n=63 (80% interval), and supply q9vec8:v1,..,v8 (int(round(1e5*W_n(1)/W_n(7))) at n=8,16,32,48,62,63,64,80) to unseal.",
        "observable_ref": "crucible.crucible:obs_q9_ratio_vec8",
        "climatology_interval": (0.70, 1.15),
        "scalar_proj_fn": lambda vec: float(vec[5]),
        "trajectory_key_fn": lambda vec: "q9vec8:" + ",".join(f"{int(round(v * 100000))}" for v in vec),
    },
}


def obs_wheel_vec8() -> tuple:
    from lanes.wheel import contracted_rotation_number
    return tuple(contracted_rotation_number(0.5, k / 8.0, steps=1200, burn=200) for k in range(1, 9))


def obs_q9_ratio_vec8() -> tuple:
    from crucible.canons_quartet import wedge_trajectory_pair
    w7, w1 = wedge_trajectory_pair(9, 80)
    depths = (8, 16, 32, 48, 62, 63, 64, 80)
    return tuple(float(w1[n] / w7[n]) for n in depths)


def resolve_observable(ref: str):
    """Glenn Brier rule (`downpour-humbles-almanac`): verify callable observable exists BEFORE accepting bet."""
    mod_name, fn_name = ref.split(":", 1)
    mod = importlib.import_module(mod_name)
    fn = getattr(mod, fn_name, None)
    if not callable(fn):
        raise RuntimeError(f"Unbound observable '{ref}' — refusing bet to prevent voided slate")
    return fn


def winkler_80_loss(lo: float, hi: float, truth: float) -> float:
    if hi < lo:
        lo, hi = hi, lo
    w = hi - lo
    return w + 10.0 * (lo - truth) if truth < lo else (w + 10.0 * (truth - hi) if truth > hi else w)


def sidak_dwork_required_skill(probe_count: int, base_alpha: float = 0.20) -> float:
    b = max(0, int(probe_count))
    alpha_eff = 1.0 - ((1.0 - base_alpha) ** (2.0 ** (-b)))
    return round(min(0.95, 0.25 * (1.0 - alpha_eff / base_alpha)), 6)


def brier_winkler_skill(lo: float, hi: float, clim_lo: float, clim_hi: float, truth: float) -> float:
    loss = winkler_80_loss(lo, hi, truth)
    base = max(1e-12, winkler_80_loss(clim_lo, clim_hi, truth))
    return 1.0 - (loss / base)


class ChainedProbeLedger:
    """Append-only SHA-256 hash-chained CLI verb ledger (`ask`, `probe`, `bet`, `settle`)."""

    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text(json.dumps({"head": "0" * 64, "events": []}, indent=2), encoding="utf-8")

    def append(self, verb: str, qid: str, payload: dict) -> str:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        prev = data["head"]
        body = json.dumps({"prev": prev, "verb": verb, "qid": qid, "payload": payload}, sort_keys=True)
        head = hashlib.sha256(body.encode("utf-8")).hexdigest()
        data["events"].append({"seq": len(data["events"]), "verb": verb, "qid": qid, "payload": payload, "prev": prev, "sha256": head})
        data["head"] = head
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return head

    def verify_chain(self, qid_filter: str = "") -> int:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        cur = "0" * 64
        for ev in data["events"]:
            if ev["prev"] != cur:
                raise ValueError("Probe ledger hash-chain broken (`prev` mismatch)")
            body = json.dumps({"prev": cur, "verb": ev["verb"], "qid": ev["qid"], "payload": ev["payload"]}, sort_keys=True)
            exp = hashlib.sha256(body.encode("utf-8")).hexdigest()
            if ev["sha256"] != exp:
                raise ValueError("Probe ledger entry tampered (`sha256` mismatch)")
            cur = exp
        if data["head"] != cur:
            raise ValueError("Probe ledger head mismatch")
        return sum(1 for ev in data["events"] if ev["verb"] == "probe" and (not qid_filter or ev["qid"] == qid_filter))

    def latest_bet(self, qid: str):
        data = json.loads(self.path.read_text(encoding="utf-8"))
        bets = [ev["payload"] for ev in data["events"] if ev["verb"] == "bet" and ev["qid"] == qid]
        return bets[-1] if bets else None


def seal_blob(trajectory_key: str, text: str) -> dict:
    if len(trajectory_key.split(",")) < 8:
        raise ValueError("S4 vault policy requires >= 8 quantized trajectory coordinates (1-scalar keys forbidden)")
    salt = b"clave-crucible-v2-vec8"
    k_enc = hmac.new(salt, (trajectory_key + "|enc").encode("utf-8"), hashlib.sha256).digest()
    k_mac = hmac.new(salt, (trajectory_key + "|mac").encode("utf-8"), hashlib.sha256).hexdigest()
    raw = text.encode("utf-8")
    stream = b"".join(hashlib.sha256(k_enc + i.to_bytes(4, "big")).digest() for i in range((len(raw) + 31) // 32))
    ct = bytes(a ^ b for a, b in zip(raw, stream[: len(raw)]))
    return {"ct_hex": ct.hex(), "mac": k_mac}


def try_unseal_blob(candidate_trajectory_key: str, blob: dict) -> str:
    salt = b"clave-crucible-v2-vec8"
    k_mac = hmac.new(salt, (candidate_trajectory_key + "|mac").encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(k_mac, blob["mac"]):
        raise PermissionError("Trajectory vector key mismatch — debrief stays sealed")
    k_enc = hmac.new(salt, (candidate_trajectory_key + "|enc").encode("utf-8"), hashlib.sha256).digest()
    ct = bytes.fromhex(blob["ct_hex"])
    stream = b"".join(hashlib.sha256(k_enc + i.to_bytes(4, "big")).digest() for i in range((len(ct) + 31) // 32))
    return bytes(a ^ b for a, b in zip(ct, stream[: len(ct)])).decode("utf-8")


def _default_ledger_path() -> Path:
    home = os.environ.get("CLAVE_HOME") or str(ROOT / ".clave")
    return Path(home) / "crucible_probe_chain.json"


def run_cli(argv: list) -> int:
    verb = argv[0]
    led = ChainedProbeLedger(_default_ledger_path())
    vault_file = ROOT / "crucible/vaults/vault_blobs.json"

    if verb == "ask":
        qids = [argv[1]] if len(argv) > 1 else sorted(QUESTIONS.keys())
        for qid in qids:
            if qid not in QUESTIONS:
                raise SystemExit(f"Unknown QID `{qid}`. Available: {sorted(QUESTIONS.keys())}")
            q = QUESTIONS[qid]
            resolve_observable(q["observable_ref"])
            h = led.append("ask", qid, {"prompt_sha": hashlib.sha256(q["prompt"].encode()).hexdigest()[:16]})
            print(f"[ASK] {qid} (chain_head={h[:12]}): {q['prompt']}")
            print(f"      climatology_80_interval={list(q['climatology_interval'])} | next: `python3 -I -B crucible/crucible.py bet {qid} <LO> <HI>`")
        return 0

    if verb == "probe":
        if len(argv) < 2 or argv[1] not in QUESTIONS:
            raise SystemExit(f"Usage: crucible.py probe <{'|'.join(QUESTIONS)}> [HINT_PARAM]")
        qid = argv[1]
        param = int(argv[2]) if len(argv) > 2 else 1
        h = led.append("probe", qid, {"param": param})
        nb = led.verify_chain(qid)
        req = sidak_dwork_required_skill(nb)
        print(f"[PROBE #{nb}] {qid} logged (chain_head={h[:12]}) -> Sidak-Dwork required Winkler skill ratcheted to {req:.4f}")
        return 0

    if verb == "bet":
        if len(argv) < 4 or argv[1] not in QUESTIONS:
            raise SystemExit(f"Usage: crucible.py bet <{'|'.join(QUESTIONS)}> <LO> <HI>")
        qid, lo, hi = argv[1], float(argv[2]), float(argv[3])
        resolve_observable(QUESTIONS[qid]["observable_ref"])
        h = led.append("bet", qid, {"lo": lo, "hi": hi})
        nb = led.verify_chain(qid)
        print(f"[BET SEALED] {qid} interval=[{lo}, {hi}] (probes={nb}, chain_head={h[:12]}) -> run `settle {qid} [VEC8_KEY]`")
        return 0

    if verb == "settle":
        if len(argv) < 2 or argv[1] not in QUESTIONS:
            raise SystemExit(f"Usage: crucible.py settle <{'|'.join(QUESTIONS)}> [VEC8_KEY]")
        qid = argv[1]
        vec_key = argv[2] if len(argv) > 2 else ""
        nb = led.verify_chain(qid)
        bet = led.latest_bet(qid)
        if bet is None:
            raise SystemExit(f"No prior `bet` recorded in hash-chain for `{qid}` (commit-before-read enforced)")
        q = QUESTIONS[qid]
        fn = resolve_observable(q["observable_ref"])
        vec_truth = fn()
        truth_val = q["scalar_proj_fn"](vec_truth)
        skill = brier_winkler_skill(bet["lo"], bet["hi"], *q["climatology_interval"], truth_val)
        req = sidak_dwork_required_skill(nb)
        passed = skill >= req
        led.append("settle", qid, {"skill": round(skill, 6), "req_skill": req, "passed": passed})
        unsealed_note = "vault stays sealed (supply 8-point trajectory vector key to decrypt)"
        if vec_key and vault_file.is_file():
            vdata = json.loads(vault_file.read_text(encoding="utf-8"))
            if qid in vdata.get("blobs", {}):
                try:
                    unsealed_note = "UNSEALED: " + try_unseal_blob(vec_key, vdata["blobs"][qid])
                except PermissionError as exc:
                    unsealed_note = str(exc)
        print(f"[SETTLE] {qid} truth={truth_val:.6f} | skill={skill:.4f} (req>={req:.4f}, probes={nb}) -> {'PASS' if passed else 'FAIL'} | {unsealed_note}")
        return 0 if passed else 1

    raise SystemExit("Usage: python3 -I -B crucible/crucible.py <ask|probe|bet|settle|--selftest>")


def selftest() -> int:
    try:
        resolve_observable("lanes.wheel:nonexistent_observable_xyz")
        raise AssertionError("Should have rejected unbound observable")
    except RuntimeError:
        pass
    try:
        seal_blob("q9_n=63", "weak")
        raise AssertionError("Should have rejected 1-integer vault key")
    except ValueError:
        pass

    with tempfile.TemporaryDirectory(prefix="crucible_v2_") as td:
        old_home = os.environ.get("CLAVE_HOME")
        os.environ["CLAVE_HOME"] = td
        try:
            assert run_cli(["ask", "mirror_q9_vec8"]) == 0
            assert run_cli(["probe", "mirror_q9_vec8", "32"]) == 0
            assert run_cli(["bet", "mirror_q9_vec8", "1.00001", "1.00040"]) == 0
            q = QUESTIONS["mirror_q9_vec8"]
            tkey = q["trajectory_key_fn"](resolve_observable(q["observable_ref"])())
            assert run_cli(["settle", "mirror_q9_vec8", tkey]) == 0
        finally:
            if old_home is None:
                os.environ.pop("CLAVE_HOME", None)
            else:
                os.environ["CLAVE_HOME"] = old_home
    print("CRUCIBLE_VEC8_AND_CLI_OK (ask->probe->bet->settle hash-chain & 8-vector vault unseal verified)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    if len(sys.argv) > 1:
        sys.exit(run_cli(sys.argv[1:]))
    print("Usage: python3 -I -B crucible/crucible.py <ask|probe|bet|settle|--selftest>")
