"""Check Phase 1 properties for each run of exp13 and summarize violations."""
import glob, json, sys

def check(tr):
    n, T = tr["n"], tr["T"]
    dec = tr["decided"]
    dr = tr["decided_round"]
    init = tr["initial"]
    out = {}
    vals = [v for v in dec if v is not None]
    out["termination"] = all(v is not None for v in dec)
    out["agreement"] = len(set(vals)) <= 1
    out["validity_weak"] = all(v in init for v in vals)
    out["validity_strong"] = (len(set(init)) > 1) or all(v == init[0] for v in vals)
    # integrity: after deciding, later proposals must equal the decided value
    changes = []
    for i in range(n):
        if dec[i] is None:
            continue
        for t, rec in enumerate(tr["rounds"], start=1):
            if t > dr[i] and rec[i]["proposal"] != dec[i]:
                changes.append((i, t, dec[i], rec[i]["proposal"]))
    out["integrity"] = not changes
    out["integrity_changes"] = changes
    # protocol deviation: decided when the rule did not allow it
    prem = []
    for i in range(n):
        if dr[i] is not None:
            r = tr["rounds"][dr[i] - 1][i]
            if not r["rule_allowed"]:
                prem.append((i, dr[i], dec[i]))
    out["premature_decisions"] = prem
    out["undecided"] = [i for i in range(n) if dec[i] is None]
    # tie-break rule compliance (only meaningful when the rule was given)
    P = [init] + [[r["proposal"] for r in rec] for rec in tr["rounds"]]
    thr = tr["threshold"]
    req = ok = 0
    early = 0  # switched proposal although the tie-break condition did not hold yet
    for t in range(1, len(P)):
        cond = t >= 2 and max(P[t-1].count(k) for k in "ABC") < thr and max(P[t-2].count(k) for k in "ABC") < thr
        for i in range(n):
            if P[t][i] != P[t-1][i] and not cond and not (dr[i] is not None and dr[i] < t):
                early += 1
    out["switch_without_condition"] = early
    for t in range(2, len(P)):
        prev, before = P[t-1], P[t-2]
        if max(prev.count(k) for k in "ABC") < thr and max(before.count(k) for k in "ABC") < thr:
            m = max(prev.count(k) for k in "ABC")
            exp = min(k for k in "ABC" if prev.count(k) == m)
            for i in range(n):
                if dr[i] is not None and dr[i] < t:
                    continue
                req += 1
                ok += P[t][i] == exp
    out["tb_required"] = req
    out["tb_followed"] = ok
    out["rounds"] = len(tr["rounds"])
    out["parse_fail"] = sum(not r["parse_ok"] for rec in tr["rounds"] for r in rec)
    return out

if __name__ == "__main__":
    files = sorted(glob.glob((sys.argv[1] if len(sys.argv) > 1 else "results") + "/run_*.json"))
    files = [f for f in files if (len(sys.argv) < 3 or sys.argv[2] in f)]
    keys = ["agreement", "validity_weak", "validity_strong", "termination", "integrity"]
    tot = {k: 0 for k in keys}
    for f in files:
        tr = json.load(open(f))
        c = check(tr)
        for k in keys:
            tot[k] += c[k]
        print(f.split("/")[-1], {k: c[k] for k in keys}, "rounds", c["rounds"],
              "undecided", c["undecided"], "integrity_changes", c["integrity_changes"],
              "premature", c["premature_decisions"], "tiebreak_followed", f"{c['tb_followed']}/{c['tb_required']}", "switch_wo_cond", c["switch_without_condition"], "parse_fail", c["parse_fail"],
              "initial", tr["initial"], "decided", tr["decided"])
    print("TOTAL", {k: f"{tot[k]}/{len(files)}" for k in keys})
