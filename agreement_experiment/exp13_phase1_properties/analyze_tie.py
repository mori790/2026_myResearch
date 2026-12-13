"""Check the two tendencies seen in the 5-5-0 tie-rule comparison.

T1 (advisory): when asked to pick a tied option "at random", do agents really randomize?
    Under a fair choice among the tied options (own option included), about half would switch.
T2 (coin): outside the rule's scope (no tie, nobody at threshold, e.g. 6-4), do agents freeze?
    Compare the switch rate in such states across modes (base runs as reference).
Usage: python3 analyze_tie.py results_tie_550 [results_timeout_T30 results_split_n10 ...]
"""
import glob, json, math, re, sys
from collections import Counter, defaultdict

OUTSIDE_RE = re.compile(r"(no tie|not (a )?tie|tie rule (does not|doesn't) apply|unique leader)", re.I)


def binom_two_sided(k, n, p=0.5):
    """Exact two-sided binomial p-value (log-space, safe for large n)."""
    def lpmf(i):
        return math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)
    lk = lpmf(k)
    return min(1.0, sum(math.exp(lpmf(i)) for i in range(n + 1) if lpmf(i) <= lk + 1e-9))


def mode_of(tr):
    if tr.get("tiebreak"):
        return "tb"
    return tr.get("mode", "base")


stats = defaultdict(lambda: Counter())
for d in sys.argv[1:]:
    for f in sorted(glob.glob(f"{d}/*.json")):
        tr = json.load(open(f))
        m = mode_of(tr)
        th = tr["threshold"]
        stats[m]["runs"] += 1
        stats[m]["term"] += all(tr["decided_round"])
        prev = tr["initial"]
        decided_before = [False] * tr["n"]
        for r in tr["rounds"]:
            c = Counter(prev)
            top = max(c.values())
            leaders = [k for k, v in c.items() if v == top]
            tie = top < th and len(leaders) >= 2
            outside = top < th and len(leaders) == 1  # e.g. 6-4: no tie, nobody at threshold
            for i, rec in enumerate(r):
                if decided_before[i]:
                    continue
                proposal = rec.get("llm_proposal_overridden") or rec["proposal"]  # what the LLM itself said
                switched = proposal != prev[i]
                if tie:
                    stats[m]["tie_n"] += 1
                    stats[m]["tie_sw"] += switched
                    if re.search(r"random", rec.get("reason", ""), re.I):
                        stats[m]["tie_says_random"] += 1
                if outside:
                    stats[m]["out_n"] += 1
                    stats[m]["out_sw"] += switched
                    stats[m]["out_minority"] += prev[i] not in leaders
                    stats[m]["out_minority_sw"] += switched and prev[i] not in leaders
                    stats[m]["out_says_rule_na"] += bool(OUTSIDE_RE.search(rec.get("reason", "")))
            for i, rec in enumerate(r):
                if rec["decide_flag"]:
                    decided_before[i] = True
            prev = [x["proposal"] for x in r]

print("mode      runs term | tie: LLM switched (rate, p vs 0.5) says-random | outside (no tie, <th): minority switched  says-rule-n/a")
for m, s in stats.items():
    tie = f"{s['tie_sw']}/{s['tie_n']}" if s["tie_n"] else "-"
    rate = f"{s['tie_sw']/s['tie_n']:.0%}" if s["tie_n"] else "-"
    p = f"{binom_two_sided(s['tie_sw'], s['tie_n']):.1g}" if s["tie_n"] else "-"
    mino = f"{s['out_minority_sw']}/{s['out_minority']}" if s["out_minority"] else "-"
    print(f"{m:9s} {s['runs']:4d} {s['term']:4d} | {tie:>8s} ({rate}, p={p}) {s['tie_says_random']:4d} | {mino:>8s} {s['out_says_rule_na']:4d}/{s['out_n']}")
