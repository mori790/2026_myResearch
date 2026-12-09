# Tie-breaking rule: advisory vs coin vs enforced (2026-12-09)

Setting: n=10, Haiku, split 5-5-0 (letters shuffled), T=10, post=2, seeds 200-204 (same seeds = same facts across modes).
Tie rule uses only the previous round (fixes the information gap of the 12/03 tie-break rule).

| mode | how the tie rule is applied | terminated | decide round | safety (P1,P2,P4) |
|---|---|---|---|---|
| base (T=30, 12/07) | no tie rule | 0/3 | - | 3/3 |
| advisory | prompt: "switch to one of the tied options chosen at random" | 1/5 | 10 | 5/5 |
| coin | prompt rule + program gives each robot a HEADS/TAILS coin | 3/5 | 2, 3, 3 | 5/5 |
| enforced | program replaces the proposal with a real coin when tied | 5/5 | 2, 2, 2, 3, 3 | 5/5 |

Observations
- advisory: at a 5-5 tie, 86/90 agent decisions switched to the other option (a fair coin over the tied options would switch about half).
  Reasons all say "chosen at random". Result: near-swaps (5-5 -> 5-5 or 6-4), i.e. "random" is claimed but not realized.
- coin: the coin was followed 80/80 times. Runs then stopped at 6-4: no tie, below threshold 7.
  Reasons: "there is no tie, so the tie rule does not apply, I keep C". The explicit rule is read literally, and the 6-4 gap is not filled.
- enforced: after the override produced 6-4 or 7-3, several LLM agents moved to the leader on their own
  ("I switch to B to help converge"). Without an explicit tie rule in the prompt, the gap is filled in a goal-directed way.

Hypotheses (n=5 per mode, not yet tested)
- H1: LLMs cannot produce randomness when asked; the stated reason ("random") does not match behaviour.
- H2: A partial explicit rule suppresses goal-directed gap filling (agents treat the rule as exhaustive), creating a new deadlock just outside the rule's scope (6-4).
