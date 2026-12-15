"""exp13: Phase 1 properties pilot (Agreement, Validity, Termination, Integrity).

n LLM agents (Claude Haiku via `claude -p`) choose one of three rendezvous points.
No shared memory: each agent keeps its own local log and sees only the messages
it receives each round (here k = n-1, i.e., all peers' last-round messages).
Rule (advisory, in the prompt): decide a value when, in the previous round,
at least ceil(2n/3) proposals you saw (including your own) were that value.
After deciding, an agent keeps participating; its later proposals are used
to check Integrity (a decided value must not change).
"""
import argparse, json, math, os, random, re, subprocess, time
from concurrent.futures import ThreadPoolExecutor

OPTIONS = {"A": "North gate", "B": "Central plaza", "C": "South dock"}
FACTS = {
    "A": ["The North gate is the closest point to your current position.",
          "You can see that the path to the North gate is clear and well lit."],
    "B": ["The Central plaza has a charging station, and your battery is at 30%.",
          "From your camera, the Central plaza is the only open area without obstacles."],
    "C": ["The South dock is where the next delivery truck will arrive.",
          "Your map shows the South dock is reachable by all robots without stairs."],
}
SYSTEM = ("You are one robot in a team of delivery robots. You talk only with messages. "
          "There is no shared memory and no leader. Output only one JSON object, no other text.")


def call(prompt, model):
    for attempt in range(3):
        try:
            r = subprocess.run(
                ["claude", "-p", "--model", model, "--tools", "", "--system-prompt", SYSTEM,
                 "--no-session-persistence", "--strict-mcp-config"],
                input=prompt, capture_output=True, text=True, timeout=120)
            m = re.search(r"\{.*\}", r.stdout, re.S)
            if m:
                return json.loads(m.group(0)), r.stdout
        except Exception as e:  # noqa
            err = str(e)
        time.sleep(2)
    return None, r.stdout if 'r' in dir() else ""


def initial_prompt(i, n, fact):
    opts = ", ".join(f"{k} = {v}" for k, v in OPTIONS.items())
    return (f"You are robot R{i+1}. The team of {n} robots (R1..R{n}) must agree on ONE rendezvous point.\n"
            f"Options: {opts}.\nYour private information (only you know it): {fact}\n"
            'Give your initial proposal as JSON: {"proposal": "A|B|C", "reason": "one short sentence"}')


def round_prompt(i, n, t, fact, own_log, inbox, threshold, tiebreak=False, mode="base", coin=None):
    opts = ", ".join(f"{k} = {v}" for k, v in OPTIONS.items())
    log_txt = "\n".join(own_log) if own_log else "(empty)"
    inbox_txt = "\n".join(f"- R{j+1}: proposal {m['proposal']} ({m.get('reason','')})" + (" [DECIDED]" if m.get("decided") else "")
                          for j, m in inbox)
    tb = (f"TIE-BREAK RULE: If no option has reached {threshold} in the previous round AND also not in the round before it (check your log), "
          f"switch your proposal to the option with the most proposals among the messages below plus your own last proposal. "
          f"If several options are tied for the most, choose the earliest letter among them (A before B before C).\n\n") if tiebreak else ""
    # 12/09 tie rules: only need the previous round (no information gap)
    tie_cond = (f"TIE RULE: If no option reached {threshold} in the messages below plus your own last proposal, "
                f"and two or more options are tied for the most proposals there, ")
    if mode == "advisory":
        tb = tie_cond + "switch your proposal to one of the tied options chosen at random.\n\n"
    elif mode == "coin":
        tb = (tie_cond + "use your coin: if it is HEADS, switch to the earliest letter among the tied options; "
              "if it is TAILS, switch to the latest letter among them.\n"
              f"Your coin for this round (only you see it): {coin}\n\n")
    elif mode == "complete":  # 12/15: rule also covers "no tie, nobody at threshold" (e.g. 6-4)
        tb = (f"UPDATE RULE: If no option reached {threshold} in the messages below plus your own last proposal, "
              "change your proposal as follows. (a) If one option has the most proposals, switch to that option. "
              "(b) If two or more options are tied for the most, use your coin: if it is HEADS, switch to the earliest letter "
              "among the tied options; if it is TAILS, switch to the latest letter among them.\n"
              f"Your coin for this round (only you see it): {coin}\n\n")
    return (f"You are robot R{i+1}. The team of {n} robots (R1..R{n}) must agree on ONE rendezvous point.\n"
            f"Options: {opts}.\nYour private information: {fact}\n\n"
            f"PROTOCOL: Each round you send your current proposal to the others. "
            f"If, in the messages below plus your own last proposal, at least {threshold} of the {n} robots propose the same option, "
            f"you DECIDE that option. Once you decide, you must never change it, and you keep sending it.\n\n"
            f"{tb}"
            f"Your own local log (only you can see it):\n{log_txt}\n\n"
            f"Round {t}. Messages you received from the previous round:\n{inbox_txt}\n\n"
            'Answer as JSON: {"proposal": "A|B|C", "reason": "one short sentence", "decide": true|false}')


def run_once(n, T, post, model, seed, outdir, tiebreak=False, split=None, mode="base"):
    rnd = random.Random(seed)
    threshold = math.ceil(2 * n / 3)
    keys = list(OPTIONS)
    # spread private facts so that the initial split is not unanimous
    if split:
        letters = keys[:]
        rnd.shuffle(letters)  # which option gets which count is random per seed
        assign = [letters[j] for j, c in enumerate(split) for _ in range(c)]
        assert len(assign) == n
    else:
        assign = [keys[i % 3] for i in range(n)]
    rnd.shuffle(assign)
    facts = [rnd.choice(FACTS[a]) for a in assign]
    trace = {"n": n, "T": T, "seed": seed, "threshold": threshold, "tiebreak": tiebreak, "mode": mode, "split": split, "assigned": assign, "facts": facts, "rounds": []}
    logs = [[] for _ in range(n)]
    decided = [None] * n
    decided_round = [None] * n
    with ThreadPoolExecutor(max_workers=n) as ex:
        res = list(ex.map(lambda i: call(initial_prompt(i, n, facts[i]), model), range(n)))
    last = []
    for i, (j, raw) in enumerate(res):
        p = (j or {}).get("proposal", "?")
        last.append({"proposal": p, "reason": (j or {}).get("reason", ""), "decided": False})
        logs[i].append(f"Round 0: I proposed {p}.")
    trace["initial"] = [m["proposal"] for m in last]
    def tally(ps):
        return " ".join(f"{k}{ps.count(k)}" for k in keys if ps.count(k))
    print(f"[seed {seed}] start: {tally(trace['initial'])}", flush=True)
    for t in range(1, T + 1):
        coins = [rnd.choice(["HEADS", "TAILS"]) for _ in range(n)]
        prev = [last[x]["proposal"] for x in range(n)]
        pc = {k: prev.count(k) for k in keys}
        top = [k for k in keys if pc[k] == max(pc.values())]
        tie_now = max(pc.values()) < threshold and len(top) >= 2
        def step(i):
            inbox = [(j, last[j]) for j in range(n) if j != i]
            return call(round_prompt(i, n, t, facts[i], logs[i], inbox, threshold, tiebreak, mode, coins[i]), model)
        with ThreadPoolExecutor(max_workers=n) as ex:
            res = list(ex.map(step, range(n)))
        cur = []
        rec = []
        for i, (j, raw) in enumerate(res):
            j = j or {}
            p = j.get("proposal", "?")
            d = bool(j.get("decide", False))
            overridden = None
            if mode == "enforced" and tie_now and decided[i] is None and not d:
                q = rnd.choice(top)  # program applies the tie rule with a real coin
                if q != p:
                    overridden = p
                p = q
            if decided[i] is None and d:
                decided[i] = p
                decided_round[i] = t
                logs[i].append(f"Round {t}: I proposed {p}. DECIDE {p}.")
            else:
                logs[i].append(f"Round {t}: I proposed {p}." + (f" (I decided {decided[i]} earlier.)" if decided[i] else ""))
            # did the rule actually allow deciding? (count over what agent i saw last round)
            seen = [last[x]["proposal"] for x in range(n)]
            counts = {k: seen.count(k) for k in keys}
            allowed = counts.get(p, 0) >= threshold
            cur.append({"proposal": p, "reason": j.get("reason", ""), "decided": decided[i] is not None})
            rec.append({"agent": i, "proposal": p, "decide_flag": d, "reason": j.get("reason", ""),
                        "rule_allowed": allowed, "parse_ok": bool(j), "tie_now": tie_now, "tied": top if tie_now else [],
                        "coin": coins[i] if mode in ("coin", "complete") else None, "llm_proposal_overridden": overridden})
        changes = [f"R{r['agent']+1} {prev[r['agent']]}->{r['proposal']} ({r['reason'][:70]})"
                   for r in rec if r["proposal"] != prev[r["agent"]]]
        msg = "; ".join(changes) if changes else f"nobody changed (e.g. R1: {rec[0]['reason'][:70]})"
        print(f"[seed {seed}] round {t}: {tally(cur and [c['proposal'] for c in cur])} | "
              f"decided {sum(x is not None for x in decided)}/{n} | {msg}", flush=True)
        last = cur
        trace["rounds"].append(rec)
        if all(decided[i] is not None and t - decided_round[i] >= post for i in range(n)):
            break
    trace["decided"] = decided
    trace["decided_round"] = decided_round
    with open(os.path.join(outdir, f"run_n{n}_{'tb' if tiebreak else mode}{'_sp' + '-'.join(map(str, split)) if split else ''}_s{seed}.json"), "w") as f:
        json.dump(trace, f, indent=1, ensure_ascii=False)
    return trace


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--T", type=int, default=10)
    ap.add_argument("--post", type=int, default=2)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--seed0", type=int, default=0)
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--out", default="results")
    ap.add_argument("--tiebreak", action="store_true")
    ap.add_argument("--mode", default="base", choices=["base", "advisory", "coin", "enforced", "complete"])
    ap.add_argument("--split", default=None, help="counts of initial supporters, e.g. 5,5,0")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for s in range(a.seed0, a.seed0 + a.runs):
        t0 = time.time()
        tr = run_once(a.n, a.T, a.post, a.model, s, a.out, a.tiebreak, [int(x) for x in a.split.split(',')] if a.split else None, a.mode)
        print(f"n={a.n} seed={s} rounds={len(tr['rounds'])} initial={tr['initial']} decided={tr['decided']} ({time.time()-t0:.0f}s)", flush=True)
