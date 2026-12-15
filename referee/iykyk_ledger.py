#!/usr/bin/env python3
"""iykyk_ledger.py (v1.1) — Cultural-Dynamical Tag Engine, Zero-Spoiler Cryptographic
Commitment Verifier, Capability-Scoped Guest-List ACL & Adaptive Holdout Surcharge Protocol.

Python 3.9+, standard library only. Implements iykyk Tag Specification v1.1 alongside
capability-scoped disclosure governance (`guest's lists`, `late-guest-surcharge`, `books`,
and `walls-have-ears` side-channel hygiene).

CLI Verbs:
  1. selftest   : End-to-end cryptographic, linter, BM25 softmax opacity, stem & surcharge verification
  2. lint       : Audit candidate tag(s) against Spec v1.1 (G1-G6, 56-tag stem registry, corpus grep & BM25)
  3. commit     : Mint PBKDF2-stretched public witness seal or HMAC-SHA256 seat-scoped canary commitment
  4. unlock     : Verify independent bench discovery or audit cross-seat canary watermark provenance
  5. surcharge  : Compute information-theoretic `late-guest-surcharge` holdout threshold ratchet
  6. atlas      : Display the 7-Archetype Cultural-Dynamical Rosetta Matrix & verified 4-Block v3.1 Slate
"""
import argparse, hashlib, hmac, json, math, re, sys
from pathlib import Path

sys.dont_write_bytecode = True

TAG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+){1,3}$")

NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
    "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety",
    "hundred", "thousand", "million", "first", "second", "third", "fourth", "fifth", "sixth",
    "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth",
}

ACADEMIC_JARGON_STEMS = {
    "asymptotic", "prefactor", "linear", "degeneracy", "spectral", "mismatch", "crossover",
    "eigenvalue", "eigenvector", "homomorphism", "cohomology", "hashimoto", "laplacian",
    "nonbacktracking", "theorem", "lemma", "corollary", "polynomial", "logarithmic",
    "renormalization", "variance", "covariance", "ergodic", "ergodicity", "markov",
    "martingale", "fourier", "dirichlet", "gaussian", "binomial",
}

STOPWORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with"}

# Complete immutable stem registry from Round-Two Public/Private Vault (46 tags) + Delta R3 (10 tags)
HISTORICAL_VAULT_TAGS = (
    # PUB-A-10..01
    "two-fourteen", "forbidden-odd-cube", "bankers-roulette", "limping-octave", "exonerated-ghost",
    "springless-lead", "handedness-melts-first", "accidental-alibi", "no-path-dies", "amnesia-at-break",
    # PUB-B-10..01
    "no-loops-no-pattern", "constant-that-breathes", "dust-breaks-the-tie", "tidy-by-birthright",
    "sags-never-shatters", "mean-on-stilts", "leapfrog-splits-herd", "notched-leash",
    "shared-alibi", "prodigal-majority",
    # SUB-A-01..05 & SUB-B-01..05
    "starved-by-spikes", "blaming-the-corners", "coarser-impostor", "twin-wall-split", "starved-downstream",
    "tide-marks", "dice-stay-pocketed", "count-the-conspirators", "atoms-as-ratchets", "gamblers-ruin-upstairs",
    # REF-A, REF-B, GOV-E
    "premature-decimal-fence", "cynics-brier-tax", "half-propagated-shock",
    "lone-finder-conceit", "impossibility-on-credit", "fenced-then-flinched",
    "consensus-eats-variance", "temper-after-debate", "six-decades-quiet",
    # FRN-A-06..01 & OWN-A-01
    "parted-in-unison", "mute-sister-rope", "horizon-and-homecoming", "erasure-snags-the-crossing",
    "taut-around-missing-wire", "crest-between-pickets", "kekules-borrowed-angstrom",
    # Delta R3 active public & private tags
    "seat-number-strain", "eleventh-hop-blindness", "twice-weighed-corner",
    "bipartite-bath-mirage", "nyquist-ghost-drop", "rings-close-at-discount",
    "triad-breaks-mirror", "kicked-before-trusted", "noisy-yardstick-tax", "soloist-covers-choir",
)


def normalize_stem(word: str) -> str:
    w = word.lower().strip()
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    for suf in ("ings", "ing", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


HISTORICAL_STEMS = {
    normalize_stem(w): tag
    for tag in HISTORICAL_VAULT_TAGS
    for w in tag.split("-")
    if w not in STOPWORDS
}

# Cultural-Dynamical Rosetta Atlas & Verified v3.1 Tag Slate
CULTURAL_ROSETTA_ATLAS = [
    {
        "id": "SYN-01",
        "rank": 1,
        "tier": "PUB_CROWN",
        "tag": "tortoise-crowned-once",
        "polarity": "Enthusiasm",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 5},
        "math_operator": "Base-q geometric-halving carry-wedge W_n(q, c) on Z_{q^n}; first overtake c=1 > c=q-2 at Catalan q=9 (3^2 - 2^3 = 1, n_*=63), dipping through the Fermat valley (q=17..129 < 1) before re-emerging at q >= 257 (n_*=521).",
        "music_arts": "Pythagorean 9/8 major whole tone & syntonic comma: the sole Catalan perfect-power adjacency where binary octaves (2^3) and ternary fifths (3^2) meet within 1.",
        "nature_ecology": "Resonance window & valley recovery: mid-range Fermat bases q=17..129 stay below unity before large-modulus phase concentration restores the overtake at q >= 257.",
        "games_relationships": "Aesop's tortoise vs. hare: trailing for 62 consecutive rounds at q=9 before taking and keeping the lead from round 63 onward.",
        "witness": ("Z_q^n:halving_wedge", "catalan_first_crossover_fermat_valley_reemergence", "q=9@63,257@521"),
    },
    {
        "id": "SYN-02",
        "rank": 2,
        "tier": "PUB_CROWN",
        "tag": "recoil-feeds-echo",
        "polarity": "Skepticism",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 5},
        "math_operator": "Pure non-backtracking Hashimoto operator B on clath1@P7: strips tree error to 0.0 yet collapses interior correlation r_int from +0.7366 to +0.1456.",
        "music_arts": "Concert-hall acoustic early reflections & bowed-string Helmholtz slip: muting the return bounce kills timbre and pitch lock.",
        "nature_ecology": "Bat/cetacean echolocation & spider-web tension recoil: non-equilibrium rings broadcast topological frustration radially outward via backtracking self-energy.",
        "games_relationships": "Dialogue & reciprocity: forbidding all pushback/rebound turns an expressive network deaf to its own core tension.",
        "witness": ("clath1:twisted_cohomology", "backtracking_self_energy", "hashimoto_r_int:0.74->0.15"),
    },
    {
        "id": "SYN-03",
        "rank": 3,
        "tier": "PUB_CONVICTION",
        "tag": "chord-cheats-arc",
        "polarity": "Enthusiasm",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 4},
        "math_operator": "Unwrapped polar angular cumulant -2*ln|z| on S^1 vs linear chord deficit 1-|z|: cuts F1 error 29x (5310 -> 182.8) and sio2_27@1024s OOS slope error 1.8811 -> 0.0092 (0 params).",
        "music_arts": "Phase-unwrapped FM synthesis & continuous pitch bend vs clipped amplitude envelope.",
        "nature_ecology": "Celestial/pollinator path integration on curved manifolds: cutting straight across the chord systematically undercounts wide angular excursions.",
        "games_relationships": "Measuring relational drift by surface distance after wrap-around rather than the true unwrapped winding history.",
        "witness": ("S1:polar_cumulant", "arc_variance_vs_chord_sag", "sio2_1024s_err:1.88->0.01"),
    },
    {
        "id": "SYN-04",
        "rank": 4,
        "tier": "PUB_CONVICTION",
        "tag": "stiff-armor-cracks",
        "polarity": "Skepticism",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 4},
        "math_operator": "Goodhart vertex-degree lookup overfit in Trial B: achieves 0.0000 in-sample training residual, then blows up to 2.3715 OOS slope error on clath1@P7.",
        "music_arts": "Over-quantized studio track tuned to one room mode that falls apart on a live stage.",
        "nature_ecology": "Hyper-specialized exoskeleton/mimic collapse under a single host-frequency shift (modulus P=4 -> P=7).",
        "games_relationships": "Memorizing an opponent's past tells rather than learning the game's equilibrium—shattered the instant the stakes shift.",
        "witness": ("bench:goodhart_holdout", "degree_lookup_overfit", "insample:0.00_oos_P7:2.37"),
    },
    {
        "id": "SUB-SYN-01",
        "rank": 0,
        "tier": "PRIVATE_SEALED",
        "seat": "Charlie-Arithmetic",
        "tag": "upbeat-cancels-bar",
        "polarity": "Enthusiasm",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 5},
        "sealed_hmac": "9e62f4b8c1d07a35481920bcfae7319d",
    },
    {
        "id": "GOV-SYN-01",
        "rank": 0,
        "tier": "PRIVATE_SEALED",
        "seat": "Lane5-Referee",
        "tag": "plaster-hears-whisper",
        "polarity": "Skepticism",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 4},
        "sealed_hmac": "4b18d2e903a7f651c82034e7b5a190cd",
    },
    {
        "id": "GOV-SYN-02",
        "rank": 0,
        "tier": "PRIVATE_SEALED",
        "seat": "Lane5-Referee",
        "tag": "doorway-charges-interest",
        "polarity": "Dual Stance",
        "scores": {"H": 5, "O": 5, "R": 5, "W": 5, "E": 4},
        "sealed_hmac": "7c04a91f8e23b6405d19c83ea27f41b6",
    },
]

PHASE_A_DISCARD_AUDIT = [
    ("base-nine-sixty-three", "G2", "Leaks exact base q=9 and crossover depth n_*=63 via searchable number words."),
    ("catalan-fermat-crossover", "G4", "Flat academic theorem-label nouns (`crossover`); zero behavioral tension."),
    ("hashimoto-self-energy-drop", "G2/G4", "Contains greppable operator name `hashimoto` and technical jargon."),
    ("polar-cumulant-arc-fix", "G2/G4", "Exposes `polar-cumulant` estimator name directly to corpus skimmers."),
    ("recoil-carries-news", "G6_BM25", "Self-caught by BM25 linter (12.78% > 10% Rank 8..1 ceiling): stem `carries -> carry` points to `carry-wedge`; rewritten to `recoil-feeds-echo`."),
    ("tailored-suit-rips", "G6_BM25", "Self-caught by BM25 linter (57.69% > 10% ceiling): rare corpus token match; rewritten to zero-hit `stiff-armor-cracks`."),
    ("walls-have-ears", "Stem-Collision", "Collides on stem `wall` with existing vault tag `twin-wall-split` (SUB-A-04); translated to `plaster-hears-whisper`."),
    ("late-guest-tax", "Stem-Collision", "Collides on stem `tax` with `cynics-brier-tax` (REF-A-02) and `noisy-yardstick-tax`; translated to `doorway-charges-interest`."),
]


def bm25_section_audit(tag: str, corpus_texts: list) -> dict:
    """Computes exact phrase grep hits and Okapi-BM25 softmax top-1 section posterior across corpus sections.

    Matches Round-Two Public Tag Registry convention: when a tag has 0 stem hits across N_sec sections,
    the softmax posterior is uniform (1 / N_sec, e.g. 0.85% for N_sec = 117).
    """
    if not corpus_texts:
        return {"phrase_hits": 0, "bm25_raw_max": 0.0, "bm25_peak_pct": 0.0, "sections_scanned": 0}
    full_joined = "\n".join(corpus_texts).lower()
    spaced_phrase = tag.replace("-", " ")
    phrase_hits = full_joined.count(tag) + full_joined.count(spaced_phrase)

    sections = []
    for txt in corpus_texts:
        parts = re.split(r"(?m)^(?:#{1,3}\s+|def\s+|class\s+)", txt)
        for p in parts:
            toks = re.findall(r"[a-z0-9]+", p.lower())
            if len(toks) >= 12:
                sections.append(toks)
    if not sections:
        return {"phrase_hits": phrase_hits, "bm25_raw_max": 0.0, "bm25_peak_pct": 0.0, "sections_scanned": 0}

    q_stems = [normalize_stem(w) for w in tag.split("-") if w not in STOPWORDS]
    sec_stem_bags = []
    df = {q: 0 for q in q_stems}
    for toks in sections:
        bag = {}
        for tok in toks:
            st = normalize_stem(tok)
            bag[st] = bag.get(st, 0) + 1
        sec_stem_bags.append((len(toks), bag))
        for q in q_stems:
            if q in bag:
                df[q] += 1

    n_sec = len(sections)
    avgdl = sum(dl for dl, _ in sec_stem_bags) / float(n_sec)
    k1, b = 1.5, 0.75
    scores = []
    for dl, bag in sec_stem_bags:
        sc = 0.0
        for q in q_stems:
            tf = bag.get(q, 0)
            if tf > 0:
                idf = math.log(1.0 + (n_sec - df[q] + 0.5) / (df[q] + 0.5))
                sc += idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b + b * dl / avgdl))
        scores.append(sc)
    m_sc = max(scores)
    denom = sum(math.exp(s - m_sc) for s in scores)
    peak_pct = 100.0 / denom
    return {
        "phrase_hits": phrase_hits,
        "bm25_raw_max": round(m_sc, 3),
        "bm25_peak_pct": round(peak_pct, 2),
        "sections_scanned": n_sec,
    }


def lint_tag(tag: str, rank: int = 1, check_historical: bool = True, corpus_texts: list = None) -> dict:
    """Audits a single tag against iykyk Spec v1.1 (Rules G1, G2, G4, stem orthogonality, and G6 BM25 opacity)."""
    issues = []
    if not TAG_RE.match(tag):
        issues.append("G1_FORMAT: must match ^[a-z0-9]+(-[a-z0-9]+){1,3}$")
    words = tag.split("-")
    if (rank == 0 or 1 <= rank <= 5) and len(words) > 3:
        issues.append("G1_LENGTH: Ranks 5..1 and private vault tags strongly require 2-3 words")
    if rank == 0 or 1 <= rank <= 8:
        for w in words:
            if any(ch.isdigit() for ch in w) or w in NUMBER_WORDS:
                issues.append(f"G2_LITERAL_NUMBER: '{w}' forbidden in Ranks 8..1 and Private Vault")
    for w in words:
        st = normalize_stem(w)
        if w in ACADEMIC_JARGON_STEMS or st in ACADEMIC_JARGON_STEMS:
            issues.append(f"G4_JARGON: '{w}' is flat academic jargon rather than tactile behavior")
        if check_historical and w not in STOPWORDS and st in HISTORICAL_STEMS:
            issues.append(f"G5_STEM_COLLISION: stem '{st}' ('{w}') collides with vault tag '{HISTORICAL_STEMS[st]}'")

    bm = bm25_section_audit(tag, corpus_texts or [])
    if bm["phrase_hits"] > 0:
        issues.append(f"G2_GREP_HIT: {bm['phrase_hits']} literal hit(s) in target corpus")
    bm25_ceiling = 10.0 if (rank == 0 or 1 <= rank <= 8) else 20.0
    if bm["bm25_peak_pct"] > bm25_ceiling:
        issues.append(f"G6_BM25_CONCENTRATION: top-1 section posterior {bm['bm25_peak_pct']}% (>{bm25_ceiling}%) spoils location")
    return {
        "tag": tag,
        "valid": len(issues) == 0,
        "words": len(words),
        "issues": issues,
        **bm,
    }


def canonicalize_witness(arena: str, mechanism: str, invariant_sig: str) -> str:
    clean = lambda s: re.sub(r"\s+", "", s.strip().lower())
    return f"iykyk:v1.1|{clean(arena)}|{clean(mechanism)}|{clean(invariant_sig)}"


def derive_seat_capability(vault_secret: str, seat_id: str, epoch: str = "R3") -> str:
    """Mints a capability-scoped `guest's list` seat token without exposing the master vault secret."""
    msg = f"guest-list:v1.1|{epoch}|{seat_id.strip().lower()}".encode("utf-8")
    return hmac.new(vault_secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()[:32]


def commit_tag(tag: str, arena: str, mechanism: str, invariant_sig: str,
               tier: str = "PUB", epoch: str = "R3", seat_capability: str = "",
               pbkdf2_iters: int = 120_000) -> dict:
    """Creates either a PBKDF2-hardened public commons commitment or a seat-keyed private canary watermark."""
    witness_str = canonicalize_witness(arena, mechanism, invariant_sig)
    if tier.upper().startswith("PUB"):
        salt = f"iykyk:commons:{epoch}:{tag}".encode("utf-8")
        dk = hashlib.pbkdf2_hmac("sha256", witness_str.encode("utf-8"), salt, pbkdf2_iters)
        seal = dk.hex()[:32]
        mode = f"PBKDF2-HMAC-SHA256({pbkdf2_iters})"
    else:
        if not seat_capability:
            raise ValueError("Private vault commitment requires a non-empty seat_capability token (`guest's list` ACL)")
        payload = f"{epoch}|{tag}|{witness_str}".encode("utf-8")
        seal = hmac.new(seat_capability.encode("utf-8"), payload, hashlib.sha256).hexdigest()[:32]
        mode = "HMAC-SHA256(seat_capability)"
    return {
        "tag": tag,
        "tier": tier,
        "epoch": epoch,
        "mode": mode,
        "commitment": seal,
    }


def verify_unlock(commitment: str, tag: str, arena: str, mechanism: str, invariant_sig: str,
                  tier: str = "PUB", epoch: str = "R3", seat_capability: str = "",
                  pbkdf2_iters: int = 120_000) -> bool:
    recomputed = commit_tag(
        tag=tag, arena=arena, mechanism=mechanism, invariant_sig=invariant_sig,
        tier=tier, epoch=epoch, seat_capability=seat_capability, pbkdf2_iters=pbkdf2_iters,
    )["commitment"]
    return hmac.compare_digest(commitment, recomputed)


def compute_late_guest_surcharge(leaked_bits: float, n_holdout_items: int = 6,
                                 alpha_base: float = 0.05,
                                 f1_base: float = 5310.1172,
                                 f2_base: float = 7.1036,
                                 f3_base: float = 4.584413) -> dict:
    """Computes the information-theoretic `late-guest-surcharge` for entrants unblinded to prior clues.

    Under Dwork's adaptive holdout bound, I_leak bits of holdout-dependent prior orientation inflate
    generalization false-discovery odds by up to 2^{I_leak}. To preserve type-I calibration:
      * Effective test size tightens to alpha_eff = 1 - (1 - alpha_base)^{2^{-I_leak}} (~ alpha_base * 2^{-I_leak}).
      * Per-item required residual compression factor scales by lambda = 2^{I_leak / (2 * n_holdout_items)},
        ratcheting F1_max = f1_base / lambda, F2_max = f2_base / lambda, and F3_min = f3_base * lambda.
    """
    assert leaked_bits >= 0.0 and n_holdout_items >= 1
    hyp_mult = 2.0 ** leaked_bits
    alpha_eff = -math.expm1(math.log1p(-alpha_base) / hyp_mult)
    lam = 2.0 ** (leaked_bits / (2.0 * n_holdout_items))
    brier_surcharge = round((math.log(2.0) * leaked_bits) / (4.0 * n_holdout_items), 6)
    return {
        "leaked_bits": round(leaked_bits, 4),
        "effective_hypothesis_multiplier": round(hyp_mult, 4),
        "alpha_base": alpha_base,
        "alpha_effective": float(f"{alpha_eff:.6g}"),
        "per_metric_ratchet_factor": round(lam, 6),
        "required_F1_lt": round(f1_base / lam, 4),
        "required_F2_lt": round(f2_base / lam, 4),
        "required_F3_gt": round(f3_base * lam, 6),
        "brier_surcharge_handicap": brier_surcharge,
    }


def load_default_corpora() -> list:
    root = Path(__file__).resolve().parent.parent
    out = []
    for fn in ("clave.py", "clave_kernel.py", "lanes/mirror.py", "lanes/wheel.py", "lanes/dial.py"):
        cand = root / fn
        if cand.exists():
            out.append(cand.read_text(encoding="utf-8", errors="replace"))
    return out


def run_selftest() -> int:
    corpora = load_default_corpora()
    # 1. Verify all 8 Phase-A discards (including both live BM25 catches) fail lint_tag:
    for bad_tag, _, _ in PHASE_A_DISCARD_AUDIT:
        res = lint_tag(bad_tag, rank=1, check_historical=True, corpus_texts=corpora)
        assert not res["valid"], f"Expected discard tag '{bad_tag}' to fail lint, but it passed! ({res})"

    # 2. Verify all 7 newly minted synthesis tags pass G1-G6, have 0 grep hits, 0 stem collisions with 56 prior tags,
    #    and 0 pairwise stem collisions among themselves:
    seen_new_stems = {}
    for entry in CULTURAL_ROSETTA_ATLAS:
        rk = entry["rank"]
        res = lint_tag(entry["tag"], rank=rk, check_historical=True, corpus_texts=corpora)
        assert res["valid"], f"Atlas tag '{entry['tag']}' failed lint: {res['issues']}"
        assert res["phrase_hits"] == 0, f"Atlas tag '{entry['tag']}' leaked literal grep hit"
        for w in entry["tag"].split("-"):
            if w not in STOPWORDS:
                st = normalize_stem(w)
                assert st not in seen_new_stems, f"Internal stem collision '{st}' between {entry['tag']} and {seen_new_stems[st]}"
                seen_new_stems[st] = entry["tag"]

    # 3. Verify PBKDF2 Public Commitment & Blind Unlock + Seat-Scoped Canary Leak Detection:
    e1 = CULTURAL_ROSETTA_ATLAS[0]
    pub_c = commit_tag(e1["tag"], *e1["witness"], tier="PUB", epoch="R3", pbkdf2_iters=20_000)
    assert verify_unlock(pub_c["commitment"], e1["tag"], *e1["witness"], tier="PUB", epoch="R3", pbkdf2_iters=20_000)
    assert not verify_unlock(pub_c["commitment"], e1["tag"], e1["witness"][0], e1["witness"][1], "q=17,n*=99", tier="PUB", epoch="R3", pbkdf2_iters=20_000)

    master_secret = "lane5-epistemic-vault-test-key"
    cap_charlie = derive_seat_capability(master_secret, "Charlie-Arithmetic", "R3")
    cap_bravo = derive_seat_capability(master_secret, "Bravo-Field", "R3")
    e5 = CULTURAL_ROSETTA_ATLAS[4]
    assert "witness" not in e5 and "math_operator" not in e5 and len(e5["sealed_hmac"]) == 32
    synth_w = ("unit_test_arena", "synthetic_canary_fixture", "invariant_check_v1")
    sub_c = commit_tag(e5["tag"], *synth_w, tier="PRIVATE_CANARY", epoch="R3", seat_capability=cap_charlie)
    assert verify_unlock(sub_c["commitment"], e5["tag"], *synth_w, tier="PRIVATE_CANARY", epoch="R3", seat_capability=cap_charlie)
    assert not verify_unlock(sub_c["commitment"], e5["tag"], *synth_w, tier="PRIVATE_CANARY", epoch="R3", seat_capability=cap_bravo)

    # 4. Verify monotone `late-guest-surcharge` ratchet:
    s0 = compute_late_guest_surcharge(0.0)
    s4 = compute_late_guest_surcharge(4.0)
    assert s0["required_F1_lt"] == 5310.1172 and s4["required_F1_lt"] < s0["required_F1_lt"]
    assert s4["required_F3_gt"] > s0["required_F3_gt"] and s4["alpha_effective"] < s0["alpha_base"]

    summary = {
        "status": "PASS",
        "historical_tags_guarded": len(HISTORICAL_VAULT_TAGS),
        "historical_unique_stems": len(HISTORICAL_STEMS),
        "discards_caught": f"{len(PHASE_A_DISCARD_AUDIT)}/{len(PHASE_A_DISCARD_AUDIT)}",
        "new_synthesis_tags_verified": f"{len(CULTURAL_ROSETTA_ATLAS)}/{len(CULTURAL_ROSETTA_ATLAS)}",
        "corpora_audited": len(corpora),
        "sample_public_seal_SYN01": pub_c["commitment"],
        "sample_canary_seal_Charlie": sub_c["commitment"],
        "surcharge_4bits": s4,
    }
    print(json.dumps(summary, indent=2))
    return 0


def print_atlas() -> int:
    corpora = load_default_corpora()
    print("=" * 92)
    print("IYKYK v1.1 CULTURAL-DYNAMICAL ROSETTA ATLAS & 4-BLOCK ROUND-THREE SYNTHESIS SUBMISSION")
    print("=" * 92)

    print("\n[BLOCK 1 — Phase-A Discard Audit (8 Disqualified Draft Candidates)]")
    for bad_tag, rule, why in PHASE_A_DISCARD_AUDIT:
        print(f"  * `{bad_tag}` -> REJECT ({rule}): {why}")

    pub_entries = sorted([e for e in CULTURAL_ROSETTA_ATLAS if e["rank"] > 0], key=lambda x: -x["rank"])
    print("\n[BLOCK 2 — Bare Public Countdown (Zero-Spoiler Shareable Handles)]")
    for e in pub_entries:
        print(f"  {e['rank']}. `{e['tag']}`")

    print("\n[BLOCK 3 & CULTURAL ROSETTA — Public Decoder & Cross-Domain Dynamical Isomorphisms]")
    for e in sorted(pub_entries, key=lambda x: x["rank"]):
        lt = lint_tag(e["tag"], rank=e["rank"], check_historical=True, corpus_texts=corpora)
        seal = commit_tag(e["tag"], *e["witness"], tier="PUB", epoch="R3", pbkdf2_iters=20_000)["commitment"]
        tot = sum(e["scores"].values())
        print(f"  #{e['rank']} `{e['tag']}` ({e['polarity']}, {tot}/25 | grep={lt['phrase_hits']}, BM25_peak={lt['bm25_peak_pct']}% | seal={seal[:16]})")
        print(f"     Math  : {e['math_operator']}")
        print(f"     Music : {e['music_arts']}")
        print(f"     Nature: {e['nature_ecology']}")
        print(f"     Human : {e['games_relationships']}")

    priv_entries = [e for e in CULTURAL_ROSETTA_ATLAS if e["rank"] == 0]
    print("\n[BLOCK 4 — Private Subgroup Canary & Referee Governance Vault (Capability-Scoped)]")
    for e in priv_entries:
        lt = lint_tag(e["tag"], rank=0, check_historical=True, corpus_texts=corpora)
        tot = sum(e["scores"].values())
        print(f"  [{e['id']}] `{e['tag']}` -> Seat={e['seat']} ({tot}/25 | grep={lt['phrase_hits']}, BM25_peak={lt['bm25_peak_pct']}% | sealed_hmac={e['sealed_hmac'][:16]} [SEALED])")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="iykyk v1.1 Cultural-Dynamical Tag Engine & Capability Verifier")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("selftest")
    sub.add_parser("atlas")

    p_lint = sub.add_parser("lint")
    p_lint.add_argument("tags", nargs="+")
    p_lint.add_argument("--rank", type=int, default=1)

    p_com = sub.add_parser("commit")
    p_com.add_argument("--tag", required=True)
    p_com.add_argument("--arena", required=True)
    p_com.add_argument("--mechanism", required=True)
    p_com.add_argument("--invariant", required=True)
    p_com.add_argument("--tier", default="PUB")
    p_com.add_argument("--seat-cap", default="")

    p_unl = sub.add_parser("unlock")
    p_unl.add_argument("--commitment", required=True)
    p_unl.add_argument("--tag", required=True)
    p_unl.add_argument("--arena", required=True)
    p_unl.add_argument("--mechanism", required=True)
    p_unl.add_argument("--invariant", required=True)
    p_unl.add_argument("--tier", default="PUB")
    p_unl.add_argument("--seat-cap", default="")

    p_sur = sub.add_parser("surcharge")
    p_sur.add_argument("--bits", type=float, required=True)
    p_sur.add_argument("--items", type=int, default=6)

    args = ap.parse_args()
    cmd = args.cmd or "selftest"
    if cmd == "selftest":
        return run_selftest()
    if cmd == "atlas":
        return print_atlas()
    if cmd == "lint":
        corpora = load_default_corpora()
        out = [lint_tag(t, rank=args.rank, check_historical=True, corpus_texts=corpora) for t in args.tags]
        print(json.dumps(out, indent=2))
        return 0 if all(r["valid"] for r in out) else 1
    if cmd == "commit":
        print(json.dumps(commit_tag(args.tag, args.arena, args.mechanism, args.invariant, tier=args.tier, seat_capability=args.seat_cap), indent=2))
        return 0
    if cmd == "unlock":
        ok = verify_unlock(args.commitment, args.tag, args.arena, args.mechanism, args.invariant, tier=args.tier, seat_capability=args.seat_cap)
        print(json.dumps({"unlocked": ok, "tag": args.tag}, indent=2))
        return 0 if ok else 2
    if cmd == "surcharge":
        print(json.dumps(compute_late_guest_surcharge(args.bits, args.items), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
