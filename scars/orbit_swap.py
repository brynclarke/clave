#!/usr/bin/env python3
"""Janus/Epimetheus Co-Orbital Swap on Copy-on-Write Claims Registry (`skaters-swap-grooves`)."""

import copy
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleusis_prober as E  # noqa: E402


def apply_orbital_swap(registry: dict, claim_id: str, counter_patch: dict) -> dict:
    updated = copy.deepcopy(registry)
    target = next(c for c in updated["frontier"] if c["id"] == claim_id)
    diff_keys = [k for k, v in counter_patch.items() if target["sample_domain"].get(k) != v]
    if len(diff_keys) != 1:
        raise ValueError("1-diff violation")
    key = diff_keys[0]
    bad_val = counter_patch[key]
    updated["demoted_scars"].append(
        {"from_claim": claim_id, "refuted_by_1diff": counter_patch, "reason": "Eleusis counter-card refutation"}
    )
    target["scope_restriction"] = f"excludes {key} >= {bad_val} (demoted universal form)"
    target["orbit_generation"] = target.get("orbit_generation", 0) + 1
    return updated


def selftest() -> int:
    card = E.discover_first_level2_counter_card(60)
    reg = {
        "frontier": [{"id": "CLM-LEVEL2-RAY", "sample_domain": {"n": 2, "q": 9}, "orbit_generation": 1}],
        "demoted_scars": [],
    }
    swapped = apply_orbital_swap(reg, "CLM-LEVEL2-RAY", {"q": card["counter_q"]})
    assert len(swapped["demoted_scars"]) == 1 and swapped["frontier"][0]["orbit_generation"] == 2
    receipt = hashlib.sha256(json.dumps(swapped, sort_keys=True).encode()).hexdigest()[:16]
    print(f"CLAIM_SCOPE_UPDATE_OK (q={card['counter_q']} promoted to boundary spec; scar archived; receipt={receipt})")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print("Usage: python3 scars/orbit_swap.py --selftest")
