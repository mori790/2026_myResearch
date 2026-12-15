# Timeout experiment T=50 (2026-12-15)

Setting: n=10, Haiku, base rule (no tie rule), splits 4-3-3, 4-4-2, 5-5-0 (letters shuffled), 10 runs each, seeds 300-309, T=50.
All runs were run to the limit; no early stopping on "frozen" states.

| split | terminated | decide rounds |
|---|---|---|
| 4-3-3 | 10/10 | 2-4 (8 runs), **9**, 5 |
| 4-4-2 | 2/10 | 3, **27** |
| 5-5-0 | 0/10 | - (0 of 5000 robot decisions changed) |

Pooled with all earlier base runs (76 runs, timeout_stats.py):
- Kaplan-Meier: 59% not terminated at round 5, 58% at round 10, 55% at rounds 30 and 50.
- Runs still going after round 5: 45. Of these, 2 terminated later (rounds 9 and 27).
  - followed to round 10: 1/45 terminated (95% CI 0-12%)
  - followed to round 30: 2/23 (1-28%); followed to round 50: 2/20 (1-32%)
- Per-round termination rate after round 5: 2 events in 1021 run-rounds = 0.2% per round (Poisson one-sided 95% upper bound 0.6%).
  This assumes rounds are independent, which is optimistic.
- Both late terminations came from one robot switching after a long freeze (4-3-3: 6 frozen rounds; 4-4-2: 13 frozen rounds, then 12 more at 6-4).
  In the frozen 4-4-2 runs, 2 of 4000 decisions changed; in 5-5-0, 0 of 5000.

Reading:
- The claim "a run not terminated by round 5 never terminates" is FALSE: late terminations exist, but they are rare.
- Extending the timeout from 10 to 50 rounds raised the estimated termination from 42% to 45% (Kaplan-Meier), about 3 percentage points.
- 5-5-0 (exact tie between two options): 0/13 runs terminated at 30-50 rounds (95% upper bound 25%).
- Caveat: 4-3-3 here terminated 10/10, but 6/13 in earlier runs where A was always the majority (letters not shuffled in the first 10).
