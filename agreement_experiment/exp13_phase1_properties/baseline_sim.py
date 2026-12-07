"""Program baselines for the same initial splits (no LLM, no cost).
Rounds until some option has >= 7 of 10 proposals (the decide threshold), capped at T."""
import random, statistics, sys
from collections import Counter
N, TH, T, REPS = 10, 7, 30, 10000
def three_majority(s, rng):
    out = []
    for _ in s:
        a, b, c = (rng.choice(s) for _ in range(3))
        out.append(a if a in (b, c) else b if b == c else rng.choice([a, b, c]))
    return out
def plurality_random_tie(s, rng):  # everyone sees all (like our broadcast); ties broken by coin
    cnt = Counter(s); m = max(cnt.values()); top = [k for k, v in cnt.items() if v == m]
    return [rng.choice(top) for _ in s]
def stay(s, rng): return list(s)  # no update rule: deterministic node keeps its proposal
def run(rule, split, rng):
    s = [x for x, k in zip("ABC", split) for _ in range(k)]
    for t in range(0, T + 1):
        if max(Counter(s).values()) >= TH: return t
        s = rule(s, rng)
    return None
rng = random.Random(0)
for split in [(6,2,2),(4,3,3),(4,4,2),(5,5,0)]:
    row = [f"{split[0]}-{split[1]}-{split[2]}"]
    for name, rule in [("3-Majority", three_majority), ("plurality+coin", plurality_random_tie), ("no update", stay)]:
        r = [run(rule, split, rng) for _ in range(REPS)]
        ok = [x for x in r if x is not None]
        row.append(f"{name}: term {100*len(ok)/REPS:.0f}%, median {statistics.median(ok) if ok else '-'}, max {max(ok) if ok else '-'}")
    print(" | ".join(row))
