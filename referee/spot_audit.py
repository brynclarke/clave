#!/usr/bin/env python3
"""PCP O(1) Live-Execution Claim Spot-Auditor (`thimble-catches-forger` / `bailiff-unseals-blemish`)."""

import importlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from referee import clave_referee as R  # noqa: E402


def verify_live_frontier_ledger(sample_k: int = 2, seed: int = 1992) -> int:
    data = json.loads((ROOT / "referee/frontier_claims.json").read_text(encoding="utf-8"))
    claims = data["claims"]
    chosen = random.Random(seed).sample(claims, min(sample_k, len(claims)))
    for rec in chosen:
        errs = R.audit_claim_record(rec)
        assert errs == [], f"Claim {rec['claim_id']} failed referee gates: {errs}"
        mod_name, fn_name = rec["callable_ref"].split(":", 1)
        live_val = float(getattr(importlib.import_module(mod_name), fn_name)())
        assert abs(live_val - float(rec["headline_metric"])) <= 1e-12, f"Table drift on {rec['claim_id']}"
    print(f"PCP_LIVE_SPOT_AUDIT_OK ({len(chosen)}/{len(claims)} claims live-executed & Brady columns verified)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(verify_live_frontier_ledger())
    print("Usage: python3 referee/spot_audit.py --selftest")
