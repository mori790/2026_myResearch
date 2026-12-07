# Timeout experiment (T=30), 2026-12-07

Setting: n=10, Haiku, base rule (no tie-break), split given, letters shuffled per seed, seeds 100-102, post=2.

| split | runs | terminated | decision round | switches (agent-rounds) | tally |
|---|---|---|---|---|---|
| 5-5-0 | 3 | 0/3 | - | 0/900 | 5-5 in all 30 rounds of all runs |
| 4-3-3 | 3 | 3/3 | 2, 5, 5 | 18/180 | converges after 1-3 rounds of small drift |

Completion round over all n=10 base runs (46 runs, 21 terminated; last decision round):
round 2: 10, round 3: 8, round 4: 1, round 5: 2. Max = 5. Q1=2, Q3=3, upper fence Q3+1.5*IQR = 4.5.

Reading:
- Non-terminating 5-5-0 runs are a true deadlock, not a short timeout: no agent switched once in 30 rounds.
- Every terminated run ended by round 5. T=10 is 2x the observed max; T=30 added no terminations for 5-5-0.
- Program baselines from the same 5-5-0 start terminate 100% (3-Majority median 2, max 19; plurality+coin median 2, max 9; see baseline_sim.py). "No update" gives 0%, matching the LLM.
- Caveat: only 21 successful runs and 3 runs per condition here.
