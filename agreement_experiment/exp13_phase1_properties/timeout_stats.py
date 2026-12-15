"""Statistical summary of completion times with censoring (n=10, base rule, all existing runs).

- Kaplan-Meier: event = last robot decides; runs that never terminate are right-censored at their round limit.
- Clopper-Pearson 95% intervals for termination rates.
- Nonparametric bound: with n terminated runs and all of them <= max, the max is a 95% upper
  confidence bound for the p-quantile with p = 0.05**(1/n).
Usage: python3 timeout_stats.py
"""
import glob, json
from collections import defaultdict
from scipy.stats import beta

DIRS = ["results_v2_n10/*base*.json", "results_split_n10/*.json", "results_timeout_T30/*.json", "results_timeout_T50/*.json"]


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


runs = []
for pat in DIRS:
    for f in glob.glob(pat):
        tr = json.load(open(f))
        dr = tr["decided_round"]
        split = tr.get("split")
        if split:
            key = "-".join(map(str, split))
        else:  # early runs: facts gave a 4-3-3 start with A always the majority
            from collections import Counter
            key = "-".join(map(str, sorted(Counter(tr["initial"]).values(), reverse=True)))
        if all(dr):
            runs.append((key, max(dr), True))
        else:
            runs.append((key, len(tr["rounds"]), False))  # censored at the round limit

# Kaplan-Meier
times = sorted({t for _, t, e in runs if e})
at_risk = len(runs)
S = 1.0
print("Kaplan-Meier: P(not yet terminated after round t), all splits pooled, n =", len(runs))
km = []
for t in range(1, max(t for _, t, _ in runs) + 1):
    d = sum(1 for _, tt, e in runs if e and tt == t)
    c = sum(1 for _, tt, e in runs if not e and tt == t)
    if d:
        S *= 1 - d / at_risk
    km.append((t, S, at_risk))
    if d or c:
        print(f"  round {t:2d}: at risk {at_risk:2d}, terminated {d}, censored {c}, S = {S:.3f}")
    at_risk -= d + c

# termination by split with exact CIs
by = defaultdict(lambda: [0, 0, 0])
for k, t, e in runs:
    by[k][0] += e
    by[k][1] += 1
    by[k][2] = max(by[k][2], t if not e else 0)
print("\nTermination rate by split (95% Clopper-Pearson)")
for k, (s, n, lim) in sorted(by.items()):
    lo, hi = cp(s, n)
    print(f"  {k:12s} {s:2d}/{n:2d} = {s/n:4.0%}  [{lo:.0%}, {hi:.0%}]")

succ = [t for _, t, e in runs if e]
n = len(succ)
print(f"\nTerminated runs: {n}, max round {max(succ)}; 95% confidence that >= {0.05 ** (1 / n):.1%} of terminating runs end by round {max(succ)}")
# Runs still going after round R that were followed to at least L rounds: did any terminate later?
R = 5
for L in (10, 30, 50):
    alive = [(k, t, e) for k, t, e in runs if t > R and (e or t >= L)]
    late = sum(1 for _, t, e in alive if e and t <= L)
    if alive:
        lo, hi = cp(late, len(alive))
        print(f"Not terminated by round {R}, followed to round {L}: {late}/{len(alive)} terminated later; 95% CI [{lo:.0%}, {hi:.0%}]")

# Kaplan-Meier plot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
xs = [0] + [t for t, _, _ in km]
ys = [1.0] + [s for _, s, _ in km]
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
ax.step(xs, ys, where="post", color="#3b5ba5", lw=2)
for k, t, e in runs:
    if not e:
        ax.plot(t, ys[t], "|", color="#c0392b", ms=12, mew=2)
ax.axvspan(5.5, max(t for _, t, _ in runs), color="#f2f2f2", zorder=0)
n6 = sum(1 for _, t, e in runs if t > 5)
late = sum(1 for _, t, e in runs if e and t > 5)
ax.text((5.5 + max(t for _, t, _ in runs)) / 2, 0.8, f"after round 5: {late} of {n6} runs terminated", ha="center", fontsize=9)
ax.set_xlim(0, max(t for _, t, _ in runs) + 0.5); ax.set_ylim(0, 1.05)
ax.set_xlabel("round"); ax.set_ylabel("runs not yet terminated")
ax.set_xticks([0, 5, 10, 20, 30, 40, 50])
ax.plot([], [], "|", color="#c0392b", ms=10, mew=2, label="round limit reached (censored)")
ax.legend(loc="lower left", fontsize=8, frameon=False)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig("timeout_km.png")
