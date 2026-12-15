# Tie-breaking rule: advisory vs coin vs enforced (2026-12-09, extended 2026-12-13)

Setting: n=10, Haiku, split 5-5-0 (letters shuffled), T=10, post=2, seeds 200-209 (same seeds = same facts across modes).
The tie rule needs only the previous round (this fixes the information gap in the 12/03 tie-break rule).

| mode | how the tie rule is applied | terminated | decide round | safety (P1,P2,P4) |
|---|---|---|---|---|
| base (T=30, 12/07) | no tie rule | 0/3 | - | 3/3 |
| advisory | prompt: "switch to one of the tied options chosen at random" | 3/10 | 6, 7, 10 | 10/10 |
| coin | prompt rule, plus the program gives each robot a HEADS/TAILS coin | 5/10 | 2, 2, 2, 3, 3 | 10/10 |
| enforced | the program replaces the proposal with a real coin when tied | 10/10 | 2-4 | 10/10 |
| **complete** (12/15) | prompt rule covers both cases: (a) one leader below 7 -> switch to it; (b) tie -> program-supplied coin | **10/10** | 2-4 (median 3) | 10/10 |

Fisher exact test on termination: enforced vs coin p=0.033; enforced vs advisory p=0.003; coin vs advisory p=0.65.
Final state of stuck runs: coin 5/5 at 6-4; advisory 5/7 at 6-4, plus 5-5 and 1-4-5 (one each).

T1, randomness on request (analyze_tie.py):
- advisory, at a tie: 297/310 LLM decisions switched to the other option (96%). A fair choice among the tied options would give about 50% (binomial p=3e-71).
  300 of those reasons claim "random". What the agents say does not match what they do.
- coin, at a tie: 67/130 switched (52%, p=0.8), and the coin was followed in every case. Randomness works when the program supplies it.

T2, freezing outside the rule's scope (no tie and nobody at threshold, e.g. 6-4), minority agents that switched to the leader:
- tie rule in the prompt (advisory + coin): 2/422 (0.5%)
- no tie rule in the prompt (base runs + enforced): 69/139 (50%). Fisher p=7e-13.
- With the rule present, 857/1030 reasons say "no tie / the tie rule does not apply". The partial rule is read as exhaustive, and the goal-directed gap filling seen without a rule disappears.

Caveats: one model (Haiku), n=10, a single split (5-5-0), 10 runs per mode. The base vs rule comparison in T2 pools runs with different splits.

## Complete rule (2026-12-15)
Same seeds 200-209. The written rule now also covers the "no tie, nobody at 7" state (e.g. 6-4).
- Terminated 10/10, decide rounds 4, 3, 2, 3, 3, 3, 3, 3, 2, 2 (same speed as enforced).
  Fisher: complete vs coin p=0.033; complete vs advisory p=0.003.
- At a tie: 67/130 switched (52%), the same as coin (same seeds, same coins, coin followed every time).
- Outside a tie (6-4 etc.): minority robots switched to the leader 20/20 (coin: 0/176). Reasons cite rule (a): "C=6, A=4, so I switch to the leader".
- Same seeds as coin: in the 5 runs where coin froze at 6-4, the complete rule moved all 4 minority robots in the next round.

Reading: H2 is supported. The freeze at 6-4 came from the rule being partial, not from the LLM being unable to move.
A complete written rule plus a program-supplied coin terminates as reliably as enforcement here.
Remaining dependence on the program: the randomness (coin). Without it (advisory), the LLM did not randomize (T1).
